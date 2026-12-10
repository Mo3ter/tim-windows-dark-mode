import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import skinpatch


class SkinPatchTests(unittest.TestCase):
    def test_gif_and_animated_png_are_preserved_even_under_forced_recolor(self):
        with tempfile.TemporaryDirectory() as root:
            for extension in ("gif", "png"):
                with self.subTest(extension=extension):
                    path = Path(root, "loading." + extension)
                    frame = Image.new("RGB", (3, 3), "white")
                    second = Image.new("RGB", (3, 3), "black")
                    frame.save(path, save_all=True, append_images=[second],
                               duration=[90, 180], loop=0)
                    before = path.read_bytes()
                    with Image.open(path) as image:
                        self.assertEqual(image.n_frames, 2)
                    skinpatch.cmd_apply([root], force="night")
                    self.assertEqual(path.read_bytes(), before)
                    path.unlink()

    def test_static_png_remains_recolorable(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root, "panel.png")
            Image.new("RGBA", (2, 2), "white").save(path)
            skinpatch.cmd_apply([root], force="chrome")
            with Image.open(path) as image:
                self.assertEqual(image.getpixel((0, 0)), (24, 24, 24, 255))


if __name__ == "__main__":
    unittest.main()
