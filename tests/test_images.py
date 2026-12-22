from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from PIL import Image, UnidentifiedImageError
from monetra.images import import_photo


class ImageTests(unittest.TestCase):
    def test_original_and_preview_deduplication(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            file = root / "some name.png"
            Image.new("RGB", (1500, 800), "navy").save(file)
            target = root / "archive"
            original, preview = import_photo(file, target)
            self.assertEqual((target / original).read_bytes(), file.read_bytes())
            with Image.open(target / preview) as image:
                self.assertLessEqual(max(image.size), 1280)
            self.assertEqual(import_photo(file, target), (original, preview))

    def test_non_image_rejected(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            p = root / "not-photo.png"
            p.write_text("not a photo")
            with self.assertRaises(UnidentifiedImageError):
                import_photo(p, root / "archive")
            self.assertFalse((root / "archive").exists())
