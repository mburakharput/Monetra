import unittest, json, tempfile
from pathlib import Path
from unittest.mock import patch
from monetra.providers import search_types, ecb_rates, update_rates
from monetra.storage import Store

XML = b"""<gesmes:Envelope xmlns:gesmes="urn:test" xmlns="urn:ecb"><Cube><Cube time="2025-07-01"><Cube currency="USD" rate="1.25"/><Cube currency="TRY" rate="50"/></Cube></Cube></gesmes:Envelope>"""


class Providers(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Store(Path(tmp.name) / "collection.sqlite3")

    def test_conversion(self):
        day, values = ecb_rates(XML)
        self.assertEqual(day, "2025-07-01")
        self.assertEqual(values, {"EUR": "50.00000000", "USD": "40.00000000"})

    @patch("monetra.providers.fetch", return_value=XML)
    def test_manual_preserved(self, get):
        self.db.rate("USD", "38", "2025-07-01", "manual")
        update_rates(self.db)
        with self.db.connect() as db:
            self.assertEqual(
                db.execute("select amount from rate where code='USD'").fetchone()[0],
                "38",
            )

    @patch("monetra.providers.fetch", return_value=XML)
    def test_multi(self, get):
        update_rates(self.db)
        i = self.db.save_item(
            dict(
                country="X", currency="Y", denomination=20, kind="banknote", quantity=2
            )
        )
        self.db.add_valuation(i, "estimate", 10, "USD", "test")
        self.db.set_setting("base", "EUR")
        self.assertEqual(self.db.stats()["value"], "16.00")
        self.db.set_setting("base", "AZN")
        self.assertIsNone(self.db.stats()["value"])
        self.db.add_valuation(i, "estimate", 15, "AZN", "test")
        self.assertEqual(self.db.stats()["value"], "30.00")

    def test_invalid(self):
        for bad in (
            XML.replace(b"TRY", b"USD"),
            XML.replace(b'50"', b'0"'),
            XML.replace(b"TRY", b"ABC"),
            XML.replace(b"2025-", b"9999-"),
        ):
            with self.assertRaises(ValueError):
                ecb_rates(bad)

    @patch("monetra.providers.fetch", side_effect=ValueError("offline"))
    def test_offline(self, get):
        self.db.rate("USD", "32", "2025-07-01", "manual")
        with self.assertRaises(ValueError):
            update_rates(self.db)
        with self.db.connect() as db:
            self.assertEqual(db.execute("select amount from rate").fetchone()[0], "32")

    @patch.dict("os.environ", {"NUMISTA_API_KEY": ""})
    @patch("monetra.providers.fetch")
    def test_no_key(self, get):
        with self.assertRaises(ValueError):
            search_types("X", "banknote")
        get.assert_not_called()

    @patch.dict("os.environ", {"NUMISTA_API_KEY": "local-test"})
    @patch("monetra.providers.fetch")
    def test_results(self, get):
        get.return_value = json.dumps(
            {
                "count": 22,
                "types": [
                    {
                        "id": 3,
                        "title": "Test",
                        "issuer": {"name": "Example"},
                        "min_year": 1990,
                        "max_year": 1992,
                    }
                ],
            }
        )
        result = search_types("Example", "coin", 2)
        self.assertEqual(result["rows"][0]["years"], "1990 – 1992")
        self.assertNotIn("local-test", str(result))
        self.assertEqual(
            get.call_args.args[1],
            dict(q="Example", category="coin", page=2, count=20, lang="en"),
        )
