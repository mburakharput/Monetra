import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from datetime import date
from monetra.storage import Store, decimal_text, legal_status


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.db = Store(self.root / "test.sqlite3")

    def tearDown(self):
        self.tmp.cleanup()

    def item(self, **kw):
        return dict(
            country="Test ülkesi",
            currency="Test birimi",
            denomination="20",
            kind="banknote",
            quantity=1,
            **kw,
        )

    def pack(self):
        return {
            "schema": 1,
            "countries": [{"id": "test-country", "name": "Test ülkesi"}],
            "currencies": [{"id": "test-currency", "name": "Test birimi"}],
            "series": [
                {
                    "id": "test-series",
                    "country_id": "test-country",
                    "currency_id": "test-currency",
                    "title": "Sentetik test serisi",
                    "kind": "banknote",
                    "source_url": "https://example.invalid/test",
                    "checked_on": "2024-01-01",
                    "coverage": "partial",
                    "start_year": 2000,
                }
            ],
            "variants": [
                {
                    "id": "variant-a",
                    "series_id": "test-series",
                    "denomination": "20",
                    "title": "A",
                    "source_url": "https://example.invalid/test",
                    "checked_on": "2024-01-01",
                    "legal_until": "2024-02-01",
                    "status_evidence": "withdrawn",
                },
                {
                    "id": "variant-b",
                    "series_id": "test-series",
                    "denomination": "50",
                    "title": "B",
                    "source_url": "https://example.invalid/test",
                    "checked_on": "2024-01-01",
                },
            ],
        }

    def import_pack(self, doc):
        path = self.root / "pack.json"
        path.write_text(json.dumps(doc), encoding="utf-8")
        return self.db.import_catalog(path)

    def test_empty(self):
        self.assertEqual(self.db.stats()["total"], 0)
        self.assertIsNone(self.db.stats()["value"])
        self.assertEqual(self.db.series(), [])

    def test_crud_persistence(self):
        key = self.db.save_item(self.item(notes="İlk kayıt"))
        self.db.save_item({**self.item(), "id": key, "quantity": 3})
        reopened = Store(self.db.path)
        self.assertEqual(reopened.items()[0]["quantity"], 3)
        self.assertEqual(reopened.stats()["banknotes"], 3)
        reopened.delete_item(key)
        self.assertEqual(reopened.items(), [])

    def test_filters(self):
        self.db.save_item(self.item())
        self.db.save_item(
            {
                "country": "Türkiye",
                "currency": "Lira",
                "denomination": "1",
                "kind": "coin",
                "quantity": 3,
            }
        )
        self.assertEqual(len(self.db.items("türkiye", kind="coin")), 1)
        self.assertEqual(len(self.db.items("test 20")), 1)
        self.assertEqual(self.db.stats()["coins"], 3)

    def test_invalid_value(self):
        for bad in ("0", "-1", "nan", "inf", "1e99", "1e-99", "text"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                decimal_text(bad)
        self.assertEqual(decimal_text("0,5"), "0.5")

    def test_valuation_is_not_nominal(self):
        key = self.db.save_item({**self.item(), "quantity": 2})
        self.assertIsNone(self.db.stats()["value"])
        self.db.add_valuation(key, "estimate", "4.25", "TRY", "Kullanıcının tahmini")
        self.assertEqual(self.db.stats()["value"], "8.50")
        self.db.add_valuation(key, "estimate", "2", "USD", "Kullanıcının tahmini")
        self.assertEqual(self.db.stats()["valued"], 0)
        self.assertIsNone(self.db.stats()["value"])

    def test_catalog_import_idempotent_and_link(self):
        self.assertEqual(self.import_pack(self.pack()), 2)
        self.assertEqual(self.import_pack(self.pack()), 2)
        self.db.save_item({**self.item(), "variant_id": "variant-a", "quantity": 5})
        variants = self.db.variants("test-series")
        self.assertEqual([v["owned"] for v in variants], [5, 0])
        self.assertEqual(sum(v["owned"] > 0 for v in variants), 1)
        self.assertEqual(self.db.series()[0]["coverage"], "partial")
        self.assertEqual(
            self.db.linked_series("variant-a")["selected_variant"]["owned"], 5
        )
        self.assertEqual(self.db.linked_series("nonexistent"), {})

    def test_catalog_invalid_atomic(self):
        pack = self.pack()
        pack["variants"][1]["source_url"] = "file:///private"
        with self.assertRaises(ValueError):
            self.import_pack(pack)
        self.assertEqual(self.db.series(), [])

    def test_collision_rejected(self):
        self.import_pack(self.pack())
        pack = self.pack()
        pack["series"][0]["title"] = "Different"
        with self.assertRaises(ValueError):
            self.import_pack(pack)
        self.assertEqual(self.db.series()[0]["title"], "Sentetik test serisi")

    def test_variant_mismatch(self):
        self.import_pack(self.pack())
        with self.assertRaises(ValueError):
            self.db.save_item({**self.item(), "variant_id": "variant-b"})
        self.assertEqual(self.db.stats()["total"], 0)

    def test_historical_status(self):
        note = dict(
            legal_from="2000-01-01",
            legal_until="2024-01-01",
            exchange_until="2025-01-01",
            checked_on="2024-01-01",
            status_evidence="current",
        )
        self.assertEqual(legal_status(note, date(1999, 1, 1)), "Henüz tedavülde değil")
        self.assertEqual(legal_status(note, date(2024, 1, 1)), "Tedavülde")
        self.assertIn("değiştirilebilir", legal_status(note, date(2024, 1, 2)))
        self.assertEqual(legal_status(note, date(2025, 1, 2)), "Tedavülden kalkmış")
        self.assertEqual(legal_status({"status_evidence": "unknown"}), "Doğrulanmadı")

    def test_theme_preference(self):
        self.assertEqual(self.db.get_setting("theme", "dark"), "dark")
        self.db.set_setting("theme", "light")
        self.assertEqual(Store(self.db.path).get_setting("theme", "dark"), "light")

    def test_schema_version_rejected(self):
        with self.db.connect() as conn:
            conn.execute("PRAGMA user_version=99")
        with self.assertRaises(RuntimeError):
            Store(self.db.path)
