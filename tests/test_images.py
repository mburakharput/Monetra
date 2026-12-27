from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from PIL import Image, UnidentifiedImageError
from monetra.images import import_photo, transform_photo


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

    def test_transform_photo_rotate_and_crop(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            src = root / "note.png"
            Image.new("RGB", (400, 200), "teal").save(src)
            orig_bytes = src.read_bytes()
            target = root / "archive"
            new_orig, new_prev = transform_photo(
                src, target, rotate=90, crop_box=(10, 20, 190, 380)
            )
            self.assertEqual(src.read_bytes(), orig_bytes)
            with Image.open(target / new_orig) as edited:
                self.assertEqual(edited.size, (180, 360))
            self.assertTrue((target / new_prev).is_file())
            with self.assertRaises(ValueError):
                transform_photo(src, target, rotate=45)
            with self.assertRaises(ValueError):
                transform_photo(src, target, crop_box=(0, 0, 999, 999))
