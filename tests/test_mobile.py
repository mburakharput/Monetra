import base64
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from uuid import uuid4
from PIL import Image
from mobile.build import build
from monetra.catalog import seed
from monetra.mobile import import_mobile
from monetra.storage import Store


class MobileTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.store = Store(self.root / "collection.sqlite3")
        seed(self.store)
        image = BytesIO()
        Image.new("RGB", (500, 250), "green").save(image, "JPEG")
        self.row = dict(
            id=str(uuid4()),
            country="Azerbaycan",
            currency="Manat",
            kind="banknote",
            denomination="20",
            variant_id="m-az-20",
            front="data:image/jpeg;base64,"
            + base64.b64encode(image.getvalue()).decode(),
        )

    def send(self, *rows):
        path = self.root / "export.json"
        path.write_text(
            json.dumps(dict(format="monetra-cep-1", items=rows)), encoding="utf8"
        )
        return import_mobile(self.store, self.root / "photos", path)

    def test_repeat_preserves_original(self):
        self.send(self.row)
        self.send(dict(self.row, notes="changed"))
        (item,) = self.store.items()
        self.assertEqual(item["notes"], "")
        self.assertTrue((self.root / "photos" / item["front_path"]).is_file())

    def test_bad_batch_is_atomic(self):
        with self.assertRaises(ValueError):
            self.send(self.row, dict(self.row, id=str(uuid4()), denomination="10"))
        self.assertFalse(self.store.items())
        self.assertFalse((self.root / "photos").exists())

    def test_ignores_external_paths(self):
        self.send(dict(self.row, front="", front_path="../../x", back_path="C:/x"))
        (item,) = self.store.items()
        self.assertFalse(item["front_path"] or item["back_path"])

    def test_bad_image(self):
        with self.assertRaises(ValueError):
            self.send(dict(self.row, back="https://example.com/private"))
        self.assertFalse(self.store.items())

    def test_build(self):
        path = self.root / "Monetra-Cep.html"
        build(path)
        html = path.read_text(encoding="utf8")
        self.assertIn("m-az-20", html)
        self.assertNotIn("MONETRA_ATLAS_DATA", html)
        self.assertNotIn("@LOGO@", html)
