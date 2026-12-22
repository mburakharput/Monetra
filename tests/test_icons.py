from pathlib import Path
from unittest import TestCase
from PIL import Image

ASSETS = Path(__file__).resolve().parents[1] / "monetra" / "assets"


class IconTests(TestCase):
    def check_alpha(self, image):
        self.assertIn("A", image.getbands())
        self.assertEqual(image.width, image.height)
        self.assertGreater(
            image.getpixel((image.width // 2, image.height // 2))[3], 240
        )
        for x in (0, image.width - 1):
            for y in (0, image.height - 1):
                self.assertEqual(image.getpixel((x, y))[3], 0)

    def test_png(self):
        paths = list(ASSETS.glob("monetra-*.png"))
        self.assertGreaterEqual(len(paths), 36)
        for p in paths:
            with self.subTest(p=p), Image.open(p) as im:
                self.check_alpha(im)
                if p.stem != "monetra-logo":
                    self.assertEqual(im.width, int(p.stem.split("-")[1]))

    def test_ico(self):
        with Image.open(ASSETS / "Monetra.ico") as im:
            sizes = {(n, n) for n in (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)}
            self.assertEqual(im.ico.sizes(), sizes)
            for size in sizes:
                self.check_alpha(im.ico.getimage(size))
