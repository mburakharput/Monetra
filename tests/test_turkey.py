from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from monetra.storage import Store, legal_status
from monetra.catalog import seed, summary
from monetra.turkey import document
from monetra.recognize import numbers_in


class HistoricNotes(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.store = Store(Path(temp.name) / "collection.sqlite3")
        seed(self.store)

    def test_counts_and_sources(self):
        data = document()
        self.assertEqual(len({x["id"] for x in data["variants"]}), 114)
        self.assertEqual(len({x["source_url"] for x in data["variants"]}), 114)
        for group, n in enumerate([7, 11, 7, 3, 32, 18, 36], 1):
            rows = self.store.variants(f"m-e{group}")
            self.assertEqual(len(rows), n)
            for r in rows:
                self.assertIn("tcmb.gov.tr/wps/", r["source_url"])
                self.assertEqual(r["source_url"].count("https://"), 1)
                self.assertLess(r["issue_date"], r["exchange_until"])
                self.assertIn("Çekilme", r["facts"])

    def test_printings_are_distinct(self):
        rows = self.store.variants("m-e4")
        for v in rows[:2]:
            self.store.save_item(
                dict(
                    country=v["country"],
                    currency=v["currency"],
                    kind=v["kind"],
                    variant_id=v["id"],
                    denomination=v["denomination"],
                )
            )
        stats = summary(self.store.variants("m-e4"))
        self.assertEqual(
            (stats["count"], stats["owned"], stats["variants_owned"]), (2, 1, 2)
        )

    def test_legal_end_is_not_recall(self):
        r = self.store.variants("m-e1")[0]
        self.assertEqual(legal_status(r, date(1941, 1, 1)), "Tedavülde")
        self.assertIn("değiştirilebilir", legal_status(r, date(1944, 4, 25)))
        self.assertEqual(legal_status(r, date(1950, 1, 1)), "Tedavülden kalkmış")
        self.assertIsNone(self.store.variants("m-e7")[-1]["legal_until"])

    def test_conflicting_dimensions(self):
        r = self.store.variants("m-e1")[3]
        self.assertIn("Kaynak farkı", r["facts"])
        self.assertIn("108x185", r["facts"])
        self.assertIn("98x185", r["facts"])
        self.assertNotIn("Boyut ·", r["facts"])

    def test_ocr_groups(self):
        for value in ["20.000.000", "20 000 000", "20,000,000"]:
            self.assertEqual(numbers_in(value + " TL"), {"20000000"})
        self.assertEqual(numbers_in("2,50 lira"), {"2.5"})
        self.assertEqual(numbers_in("50 kuruş"), {"0.5"})
        self.assertEqual(numbers_in("20 manat 2006"), {"20", "2006"})

    def test_v05_upgrade(self):
        with (
            patch("monetra.turkey.install"),
            patch("monetra.world.install"),
            patch("monetra.neighbors.install"),
            patch("monetra.eurasia.install"),
            patch("monetra.balkans.install"),
            patch("monetra.global_pack.install"),
            patch("monetra.global_pack2.install"),
            patch("monetra.coins_pack.install"),
            patch("monetra.coins_pack2.install"),
            patch("monetra.technical_pack.install"),
            patch("monetra.technical_pack2.install"),
        ):
            old = Store(self.store.path.parent / "old.sqlite3")
            seed(old)
        self.assertEqual(len(old.index()), 96)
        old.save_item(
            dict(
                country="Azerbaycan",
                currency="Manat",
                kind="banknote",
                variant_id="m-az-20",
                denomination="20",
            )
        )
        old.exclude("m-e9-5", True)
        snapshot = old.items()
        seed(old)
        seed(old)
        self.assertEqual(len(old.index()), 761)
        self.assertEqual(old.items(), snapshot)
        self.assertTrue(old.variants("m-e9")[0]["excluded"])
