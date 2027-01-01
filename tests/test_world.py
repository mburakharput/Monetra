from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from monetra.catalog import seed
from monetra.recognize import numbers_in
from monetra.storage import Store, legal_status


class WorldAtlas(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.store = Store(Path(temp.name) / "collection.sqlite3")
        with (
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
            seed(self.store)
        self.assertEqual(len(self.store.index()), 210)

    def test_upgrade_preserves_collection(self):
        self.store.save_item(
            dict(
                country="Azerbaycan",
                currency="Manat",
                kind="banknote",
                variant_id="m-az-20",
                denomination="20",
            )
        )
        self.store.exclude("m-e9-5", True)
        original = self.store.items()
        seed(self.store)
        seed(self.store)
        self.assertEqual(self.store.items(), original)
        self.assertTrue(self.store.variants("m-e9")[0]["excluded"])
        self.assertEqual(len(self.store.index()), 761)

    def test_sources_and_search(self):
        seed(self.store)
        for code, notes, coins in [("CAD", 54, 7), ("JPY", 25, 6), ("USD", 22, 6)]:
            rows = [
                v for s in self.store.series(code) for v in self.store.variants(s["id"])
            ]
            self.assertEqual(len(set(v["id"] for v in rows)), notes + coins)
            self.assertEqual(sum(v["kind"] == "coin" for v in rows), coins)
            self.assertTrue(
                all(
                    v["source_url"].startswith("https://") and v["checked_on"]
                    for v in rows
                )
            )

    def test_validity_and_last_issue(self):
        seed(self.store)
        ca = {v["denomination"]: v for v in self.store.variants("world-ca-1935")}
        self.assertEqual(legal_status(ca["500"], date(2020, 12, 31)), "Tedavülde")
        self.assertEqual(
            legal_status(ca["500"], date(2021, 1, 1)), "Tedavülden kalkmış"
        )
        self.assertEqual(legal_status(ca["5"], date(2026, 12, 22)), "Tedavülde")
        jp = self.store.variants("world-jp-1984")[0]
        self.assertIn("2007-04-02", jp["facts"])
        self.assertEqual(legal_status(jp, date(2026, 12, 22)), "Tedavülde")

    def test_coins_and_yen(self):
        seed(self.store)
        us = self.store.variants("world-us-coins")
        quarter = next(v for v in us if "Quarter" in v["title"])
        self.assertEqual(quarter["denomination"], "0.25")
        self.assertIn("5,67 g", quarter["facts"])
        self.assertEqual(numbers_in("1000円"), {"1000"})

    def test_neighbors_upgrade(self):
        with (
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
            seed(self.store)
        self.assertEqual(len(self.store.index()), 330)
        self.store.exclude("world-ca-1935-500", True)
        seed(self.store)
        seed(self.store)
        self.assertEqual(len(self.store.index()), 761)
        self.assertTrue(
            any(v["excluded"] for v in self.store.variants("world-ca-1935"))
        )
        self.assertEqual(len(self.store.series("BGN")), 3)
        self.assertEqual(len(self.store.variants("world-am-jubilee")), 6)
        self.assertEqual(
            len(
                [
                    v
                    for v in self.store.index()
                    if v["country"] == "Yunanistan" and v["denomination"] == "5000"
                ]
            ),
            2,
        )
        for region in ("İran", "Suriye"):
            self.assertTrue(
                all(
                    v["status_evidence"] == "unknown"
                    for v in self.store.index()
                    if v["country"] == region
                )
            )

    def test_eurasia_upgrade(self):
        with patch("monetra.eurasia.install"), patch("monetra.balkans.install"), patch("monetra.global_pack.install"), patch("monetra.global_pack2.install"), patch("monetra.coins_pack.install"), patch("monetra.coins_pack2.install"), patch("monetra.technical_pack.install"), patch("monetra.technical_pack2.install"):
            seed(self.store)
        self.assertEqual(len(self.store.index()), 386)
        self.store.exclude("m-az-20", True)
        seed(self.store)
        seed(self.store)
        self.assertEqual(len(self.store.index()), 761)
        old = self.store.variants("world-az-old")
        self.assertEqual(len(old), 11)
        self.assertEqual(
            {v["title"] for v in old if v["denomination"] == "1000"},
            {"1000 AZM · 1993", "1000 AZM · 2001"},
        )
        self.assertTrue(
            next(v for v in self.store.index() if v["id"] == "m-az-20")["excluded"]
        )
        self.assertEqual(
            self.store.variants("world-ru-coins")[0]["denomination"], "0.01"
        )
        self.assertEqual(
            self.store.variants("world-kg-5")[-1]["issue_date"], "2024-05-10"
        )

    def test_balkan_upgrade(self):
        with patch("monetra.balkans.install"), patch("monetra.global_pack.install"), patch("monetra.global_pack2.install"), patch("monetra.coins_pack.install"), patch("monetra.coins_pack2.install"), patch("monetra.technical_pack.install"), patch("monetra.technical_pack2.install"):
            seed(self.store)
        self.assertEqual(len(self.store.index()), 474)
        seed(self.store)
        seed(self.store)
        self.assertEqual(len(self.store.index()), 761)
        self.assertEqual(len(self.store.series("Kosova")), 2)
        self.assertEqual(self.store.series("Kosova"), self.store.series("Karadağ"))
        self.assertEqual(len(self.store.variants("world-hr-kuna")), 15)
        self.assertEqual(
            self.store.variants("world-yu-october")[-1]["denomination"], "500000000000"
        )
        self.assertEqual(
            {
                v["currency"]
                for v in self.store.index()
                if v["country"] == "Yugoslavya" and v["denomination"] == "500000000"
            },
            {"Reform dinarı", "Ekim dinarı"},
        )

    def test_offline_reference_images(self):
        import base64
        from PIL import Image
        from io import BytesIO

        seed(self.store)
        rows = [v for v in self.store.variants("world-az-old") if v["front"] and v["denomination"]=="1000"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(len({v[k] for v in rows for k in ("front", "back")}), 4)
        for v in rows:
            for side in ("front", "back"):
                with Image.open(
                    BytesIO(base64.b64decode(v[side].split(",")[1]))
                ) as img:
                    self.assertGreaterEqual(img.width, 740)
                    img.verify()
                self.assertIn(v["id"][-4:], v[side + "_source"])
        self.assertEqual(self.store.items(), [])

    def test_catalog_picture_coverage(self):
        from monetra.artwork import PAIRS, PHOTOS, REFERENCES, packed
        from PySide6.QtGui import QImage
        import base64

        seed(self.store)
        ids = {v["id"] for v in self.store.index()}
        local = set(PAIRS) | set(PHOTOS)
        self.assertFalse(local.intersection(REFERENCES))
        self.assertTrue((local | set(REFERENCES)) <= ids)
        self.assertGreaterEqual(len(local), 179)
        self.assertFalse(ids - local - set(REFERENCES) - {"world-sy-2026-5"})
        for key in PHOTOS:
            pair = packed(key)
            for side in ("front", "back"):
                data = base64.b64decode(pair[side].split(",", 1)[1])
                self.assertFalse(QImage.fromData(data).isNull(), (key, side))
                self.assertTrue(pair[side + "_source"].startswith("https://"))
        for key, urls in REFERENCES.items():
            self.assertIn(len(urls), (1, 2))
            self.assertTrue(all(url.startswith("https://") for url in urls), key)

    def test_remote_preview_is_opt_in(self):
        from monetra.artwork import attach, REFERENCES, previewable
        self.assertGreaterEqual(sum(map(previewable, REFERENCES.values())), 317)
        for url in ["http://example.org/a.jpg", "file:///a.jpg", "https://example.org/page?x=.png"]:
            self.assertFalse(previewable([url]))
        for key, urls in REFERENCES.items():
            row = dict(id=key, front="", back="")
            attach(row)
            self.assertEqual(row["previewable"], previewable(urls))
            self.assertFalse(row["front"] or row["back"])

    def test_enlarged_catalog_faces(self):
        from monetra.artwork import PHOTOS, ROOT, packed
        from zipfile import ZipFile
        from PySide6.QtGui import QImage
        import base64

        count = 0
        for key, pair in PHOTOS.items():
            for side, meta in zip(("front", "back"), pair, strict=True):
                if "enlargement" not in meta:
                    continue
                self.assertNotEqual(meta["license"], "ECB")
                with ZipFile(ROOT / (key + ".zip")) as archive:
                    src = QImage.fromData(archive.read(side + ".webp"))
                data = packed(key)
                dst = QImage.fromData(base64.b64decode(data[side].split(",", 1)[1]))
                self.assertIn("Büyütülmüş", data["license"])
                self.assertEqual(meta["enlargement"], [
                    max(src.width(), src.height()), max(dst.width(), dst.height())])
                self.assertGreater(dst.width(), src.width())
                self.assertAlmostEqual(src.height()/src.width(), dst.height()/dst.width(), delta=.002)
                count += 1
        self.assertGreaterEqual(count, 30)
