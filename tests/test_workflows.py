import os, zipfile, tempfile, unittest
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from monetra.storage import Store
from monetra.catalog import seed, summary
from monetra.archive import snapshot, restore, report
from monetra.images import import_photo
from monetra.phone import Pair
from fastapi.testclient import TestClient

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class Workflow(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.db = Store(self.root / "collection.sqlite3")
        seed(self.db)
        self.item = dict(
            country="Azerbaycan",
            currency="Manat",
            denomination="20",
            kind="banknote",
            variant_id="m-az-20",
        )
        self.p = self.root / "note.png"
        im = Image.new("RGB", (800, 350), "white")
        ImageDraw.Draw(im).text(
            (80, 70), "20 MANAT", fill="black", font=ImageFont.load_default(size=95)
        )
        im.save(self.p)

    def test_atlas_images(self):
        import base64, json

        path = self.root / "catalog.json"
        entry = dict(
            variant_id="m-az-20",
            fields={"Test": "Kaynaklı ayrıntı"},
            front=base64.b64encode(self.p.read_bytes()).decode(),
            source_url="https://example.invalid",
        )
        doc = dict(schema=1, details=[entry])
        path.write_text(json.dumps(doc))
        with self.assertRaises(ValueError):
            self.db.import_catalog(path)
        entry.update(credit="Test", license="Test izni")
        path.write_text(json.dumps(doc))
        self.db.import_catalog(path)
        snapshot(self.db, self.root / "photos.zip")
        restore(self.db, self.root / "photos.zip")
        row = self.db.variants("m-az")[3]
        self.assertTrue(row["front"].startswith("data:image/jpeg"))
        self.assertIn("Kaynaklı", row["facts"])
        self.assertFalse(self.db.items())

    def test_migration(self):
        import sqlite3
        from monetra.storage import SCHEMA

        f = self.root / "v1.db"
        with sqlite3.connect(f) as db:
            db.executescript(SCHEMA)
            db.execute(
                "INSERT INTO item(id,country,currency,denomination,kind,quantity,condition,notes,created_on) VALUES('old','TR','TL','1','coin',1,'UNC','','2025-01-01')"
            )
        db.close()
        self.assertEqual(Store(f).items()[0]["id"], "old")

    def test_series(self):
        self.db.wish("m-az-20", "200", "Normal", "")
        self.db.save_item(dict(self.item, quantity=4))
        self.assertFalse(self.db.wishes())
        r = summary(self.db.variants("m-az"), "m-az-20")
        self.assertEqual((r["position"], r["count"], r["owned"]), (4, 7, 1))
        self.assertEqual(len(self.db.variants("m-q")), 6)

    def test_serial(self):
        self.db.save_item(dict(self.item, serial="ABC"))
        with self.assertRaises(ValueError):
            self.db.save_item(dict(self.item, serial="ABC"))

    def test_rate(self):
        ident = self.db.save_item(self.item)
        self.db.add_valuation(ident, "purchase", "4.25", "XYZ", "test")
        self.db.rate("XYZ", "2", "2025-01-01", "test")
        self.assertEqual(self.db.stats()["purchase"], "8.50")

    def test_restore(self):
        f, t = import_photo(self.p, self.root / "photos")
        key = self.db.save_item(dict(self.item, front_path=f, front_preview=t))
        snapshot(self.db, self.root / "safe.zip")
        self.db.delete_item(key)
        (self.root / "photos" / f).unlink()
        restore(self.db, self.root / "safe.zip")
        self.assertEqual(self.db.items()[0]["id"], key)
        self.assertEqual((self.root / "photos" / f).read_bytes(), self.p.read_bytes())

    def test_corrupt(self):
        key = self.db.save_item(self.item)
        with zipfile.ZipFile(self.root / "bad.zip", "w") as z:
            z.writestr("checks.json", '{"../escape":"abc"}')
            z.writestr("../escape", "broken")
        with self.assertRaises(ValueError):
            restore(self.db, self.root / "bad.zip")
        self.assertEqual(self.db.items()[0]["id"], key)

    def test_reports(self):
        self.db.save_item(self.item)
        for ext in ["xlsx", "csv", "pdf"]:
            path = self.root / ("report." + ext)
            report([dict(self.db.items()[0], kind_label="Banknot")], path)
            self.assertGreater(path.stat().st_size, 50)

    def test_phone(self):
        received = []
        pair = Pair(self.root / "incoming", lambda *args: received.append(args))
        with TestClient(pair.app, client=("192.168.1.12", 1234)) as c:
            url = "/" + pair.key
            self.assertEqual(c.get("/other").status_code, 403)
            self.assertEqual(c.get(url).status_code, 200)
            files = {
                "front": ("a.jpg", self.p.read_bytes()),
                "back": ("b.jpg", self.p.read_bytes()),
            }
            self.assertEqual(c.post(url, files=files).status_code, 200)
            self.assertEqual(c.post(url, files=files).status_code, 403)
            self.assertEqual(len(received), 1)
            self.assertFalse(self.db.items())

    def test_expired(self):
        pair = Pair(self.root, print)
        pair.until = 0
        with TestClient(pair.app, client=("10.0.0.12", 1234)) as c:
            self.assertEqual(c.get("/" + pair.key).status_code, 403)

    def test_ocr(self):
        from monetra.recognize import analyze

        result = analyze([self.p], self.db, self.root / "photos")
        self.assertEqual(result["candidates"][0]["id"], "m-az-20", result)
        self.assertEqual(result["shape"], "banknote")
        self.assertEqual(self.db.items(), [])

    def test_desktop(self):
        from PySide6.QtGui import QGuiApplication
        from PySide6.QtQuick import QQuickWindow  # noqa: F401
        import shiboken6
        from PySide6.QtQml import QQmlApplicationEngine
        from monetra.controller import Controller

        app = QGuiApplication.instance() or QGuiApplication([])
        self.db.set_setting("setup", "yes")
        ident = self.db.save_item(self.item)
        self.db.add_valuation(ident, "estimate", "12", "TRY", "Test")
        ctrl = Controller(self.root)
        ctrl.run("link", dict(item=ident, variant=""))
        self.assertFalse(ctrl.selected["variant_id"])
        ctrl.run("link", dict(item=ident, variant="m-az-20"))
        self.assertEqual(ctrl.linkedSeries["position"], 4)
        ctrl.narrow({"country": "Türkiye"})
        self.assertFalse(ctrl.items)
        ctrl.narrow({})
        ctrl.filter("", "all", "value")
        engine = QQmlApplicationEngine()
        engine.rootContext().setContextProperty("backend", ctrl)
        warnings = []
        engine.warnings.connect(
            lambda errs: warnings.extend(e.toString() for e in errs)
        )
        engine.load(str(Path("monetra/qml/Main.qml").resolve()))
        self.assertTrue(engine.rootObjects(), warnings)
        win = engine.rootObjects()[0]
        for page in (
            "Genel Bakış",
            "Ülkeler",
            "Dünya Paraları Atlası",
            "Akıllı Tanıma",
            "İstek Listesi",
            "Değer Analizi",
            "İstatistikler",
            "Yedekleme ve Ayarlar",
        ):
            win.setProperty("currentPage", page)
            for _ in range(5):
                app.processEvents()
            if os.environ.get("MONETRA_SHOTS"):
                win.grabWindow().scaledToWidth(850).save("/tmp/" + page + ".png")
        ctrl.setDark(False)
        app.processEvents()
        win.close()
        shiboken6.delete(engine)
        self.assertFalse(warnings, warnings)
