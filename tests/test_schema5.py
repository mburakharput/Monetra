import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import date
from unittest.mock import patch
from monetra.catalog import seed, summary
from monetra.archive import snapshot, restore
from monetra.schema import grades, save_grades
from monetra.storage import Store, legal_status


class RevisionTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "collection.sqlite3"
        self.item = dict(
            country="Türkiye",
            currency="Türk lirası",
            denomination="20",
            kind="banknote",
            condition="XF",
        )

    def test_legacy_backup_and_migration(self):
        with patch("monetra.schema.migrate"):
            old = Store(self.path)
            ident = old.save_item(self.item)
            with old.connect() as db:
                db.execute(
                    "INSERT INTO valuation VALUES(1,?,'estimate','5','TRY','2025-01-01','test')",
                    (ident,),
                )
            snapshot(old, self.root / "v4.zip")
        db = Store(self.path)
        self.assertEqual(db.items()[0]["id"], ident)
        self.assertEqual(db.history()[0]["grade_at_date"], "")
        db.delete_item(ident)
        restore(db, self.root / "v4.zip")
        self.assertEqual(Store(self.path).items()[0]["id"], ident)
        self.assertEqual(db.stats()["value"], "5.00")

    def test_migration_rollback(self):
        with patch("monetra.schema.migrate"):
            old = Store(self.path)
            with old.connect() as db:
                db.execute("CREATE TABLE currency_period (example TEXT)")
        from sqlalchemy.exc import OperationalError

        with self.assertRaises(OperationalError):
            Store(self.path)
        with old.connect() as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 4)
            self.assertFalse(
                db.execute("SELECT 1 FROM sqlite_master WHERE name='grade'").fetchone()
            )

    def test_personal_grades(self):
        db = Store(self.path)
        db.save_item(self.item)
        new = dict(banknote=["Yeni", "Eski"], coin=["MS", "EF"])
        save_grades(db.engine, new)
        with self.assertRaises(ValueError):
            save_grades(db.engine, dict(new, coin=["MS", "ms"]))
        self.assertEqual(grades(Store(self.path).engine), new)
        self.assertEqual(db.items()[0]["condition"], "XF")

    def test_history(self):
        db = Store(self.path)
        ident = db.save_item(self.item)
        db.add_valuation(
            ident, "estimate", "10", "EUR", "Test", "2024-01-02", "Kenar izi"
        )
        db.rate("EUR", "5", "2024-01-03", "Test")
        self.assertIsNone(db.history()[0]["converted"])
        db.rate("EUR", "3", "2024-01-01", "Test")
        db.save_item(dict(self.item, id=ident, condition="G"))
        row = db.history()[0]
        self.assertEqual(
            (
                row["grade_note"],
                row["grade_at_date"],
                row["converted"],
                row["rate_day"],
            ),
            ("Kenar izi", "XF", "30.00", "2024-01-01"),
        )
        self.assertEqual(db.stats()["value"], "50.00")

    def test_exclusion(self):
        db = Store(self.path)
        seed(db)
        db.save_item(dict(self.item, variant_id="m-e9-20", quantity=4))
        db.exclude("m-e9-5", True)
        s = summary(db.variants("m-e9"), "m-e9-20")
        self.assertEqual(
            (s["percent"], s["missing"], s["goals"], s["position"]), (20, 4, 5, 3)
        )
        for v in db.variants("m-e9"):
            db.exclude(v["id"], True)
        self.assertIsNone(summary(db.variants("m-e9"))["percent"])
        self.assertEqual(db.stats()["total"], 4)

    def test_reform_periods(self):
        db = Store(self.path)
        seed(db)
        seed(db)
        self.assertEqual(len(db.periods()), 28)
        period = next(r for r in db.periods() if r["code"] == "AZM")
        self.assertEqual((period["factor"], period["successor_id"]), ("5000", "m-AZN"))
        doc = self.root / "test.json"
        doc.write_text(
            json.dumps(dict(schema=1, periods=[dict(period, end="1900-01-01")]))
        )
        with self.assertRaises(ValueError):
            db.import_catalog(doc)
        self.assertEqual(len(db.periods()), 28)

    def test_status_interval(self):
        self.assertEqual(legal_status({"collectible": 1}), "Sadece koleksiyonluk")
        self.assertEqual(
            legal_status(
                dict(legal_from="2005-01-01", legal_until="2009-12-31"),
                date(2007, 1, 2),
            ),
            "Tedavülde",
        )
