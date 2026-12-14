import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import tim_accessibility as compat


class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.dll = self.root / "Bin" / "GF.dll"
        self.dll.parent.mkdir()
        self.dll.write_bytes(b"dark")

    def test_unknown_build_untouched(self):
        with self.assertRaises(ValueError):
            compat.install(self.root, "apply")
        self.assertEqual(list(self.dll.parent.iterdir()), [self.dll])
        self.assertEqual(self.dll.read_bytes(), b"dark")

    def test_restore_and_corrupt_backup(self):
        with patch.multiple(compat, DARK=compat.digest(b"dark"),
                            FALLBACK=compat.digest(b"fallback")), \
                patch.object(compat, "build", return_value=b"fallback"):
            self.assertEqual(compat.install(self.root, "apply"), "fallback")
            self.assertEqual(compat.install(self.root, "restore"), "dark")
            self.assertEqual(self.dll.read_bytes(), b"dark")
            compat.install(self.root, "apply")
            self.dll.with_name("GF.dll.before-msaa-fallback").write_bytes(b"bad")
            with self.assertRaises(ValueError):
                compat.install(self.root, "restore")
            self.assertEqual(self.dll.read_bytes(), b"fallback")
