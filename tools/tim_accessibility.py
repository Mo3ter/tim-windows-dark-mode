"""Opt-in MSAA fallback for one verified dark TIM build. No resident process."""
import argparse
import hashlib
import os
from pathlib import Path
import tempfile

from patch_dll import parse_pe, rva_to_off

DARK = "ee779b049289792c27c604eab78d7c827a657bfd54b41b184432c1c44cea127e"
FALLBACK = "7faf2dd9070aefe7e54bc65da679d39d7e7619c80d48722cfc64b536d1faf24d"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build(data):
    if digest(data) != DARK:
        raise ValueError("Expected the verified TIM 3.5.1.22172 dark GF.dll")
    off = rva_to_off(parse_pe(data)[1], 0x19AE34)
    if off is None or data[off-3:off+6] != bytes.fromhex("83fffc0f85d8000000"):
        raise ValueError("Unexpected OBJID_CLIENT dispatch")
    # Follow GF's existing non-client dispatch. It handles the caret
    # and child IDs separately and returns unhandled for OBJID_CLIENT.
    result = data[:off] + bytes.fromhex("90e9") + data[off+2:]
    if digest(result) != FALLBACK:
        raise ValueError("Unexpected output")
    return result


def install(folder, action):
    dll = folder / "Bin" / "GF.dll"
    backup = dll.with_name("GF.dll.before-msaa-fallback")
    current = dll.read_bytes()
    state = {DARK: "dark", FALLBACK: "fallback"}.get(digest(current))
    if not state:
        raise ValueError("Unsupported GF.dll. No changes made.")
    if action == "status":
        return state
    if action == "apply" and state == "dark":
        result = build(current)
        if not backup.exists():
            with backup.open("xb") as stream:
                stream.write(current)
    elif action == "restore" and state == "fallback":
        result = backup.read_bytes()
    else:
        raise ValueError("Unexpected action for current state: " + state)
    if digest(backup.read_bytes()) != DARK or digest(result) != (
            FALLBACK if action == "apply" else DARK):
        raise ValueError("Recovery file or result failed verification")
    with tempfile.NamedTemporaryFile(dir=dll.parent, delete=False) as out:
        staged = Path(out.name)
    try:
        staged.write_bytes(result)
        if staged.read_bytes() != result or dll.read_bytes() != current:
            raise RuntimeError("Files changed during installation")
        os.replace(staged, dll)
    finally:
        staged.unlink(missing_ok=True)
    if dll.read_bytes() != result:
        raise RuntimeError("Installed DLL failed verification")
    return install(folder, "status")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tim-dir", type=Path, required=True)
    parser.add_argument("action", choices=("status", "apply", "restore"))
    args = parser.parse_args()
    print(install(args.tim_dir, args.action))
