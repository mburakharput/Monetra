"""QML bridge. No database queries in presentation code."""

from pathlib import Path
from PySide6.QtCore import QObject, Property, Signal, Slot, QUrl
from .storage import Store
from .schema import grades, save_grades
from .catalog import seed, summary
from .images import import_photo


class Controller(QObject):
    changed = Signal()
    saved = Signal()
    message = Signal(str)

    def __init__(self, root, home=None):
        self.home = Path(home or root)
        super().__init__()
        self.root = Path(root)
        self.store = Store(self.root / "collection.sqlite3")
        import socket
        from PySide6.QtCore import QTimer
        from datetime import datetime
        from .phone import local

        seed(self.store)
        try:
            ip = next(
                (
                    x
                    for x in socket.gethostbyname_ex(socket.gethostname())[2]
                    if local(x)
                ),
                "",
            )
        except OSError:
            ip = ""
        self.pair = None
        self._extra = dict(
            location=str(self.root),
            online={},
            qr="",
            busy=False,
            result={},
            ip=ip,
            front="",
            back="",
            today=datetime.now().date().isoformat(),
            atlas_day="",
        )
        self.done.connect(self.finish)
        self.incoming.connect(self.received)
        if (
            self.store.get_setting("auto", "0") == "1"
            and not (
                self.root / "backups" / datetime.now().strftime("auto-%Y%m%d.zip")
            ).exists()
        ):
            QTimer.singleShot(0, lambda: self.run("auto", {}))
        else:
            QTimer.singleShot(0, self.autoRates)
        self.photo_root = self.root / "photos"
        self._dark = self.store.get_setting("theme", "dark") != "light"
        self._filters = {}
        self._search = ""
        self._kind = "all"
        self._sort = "new"
        self._items = []
        self._series = []
        self._stats = {}
        self._selected = ""
        self._selected_series = ""
        self._variants = []
        self.refresh()

    def autoRates(self):
        if (
            self.store.get_setting("auto_fx", "0") == "1"
            and self.store.get_setting("last_fx", "") != self._extra["today"]
        ):
            self.run("fx", {})

    def _photo_url(self, rel):
        if not rel:
            return ""
        root = self.photo_root.resolve()
        file = (root / rel).resolve()
        return (
            QUrl.fromLocalFile(str(file)).toString()
            if file.is_relative_to(root) and file.is_file()
            else ""
        )

    def present(self, item):
        return {
            **item,
            "front_url": self._photo_url(item["front_preview"]),
            "back_url": self._photo_url(item["back_preview"]),
            "front_original": self._photo_url(item["front_path"]),
            "back_original": self._photo_url(item["back_path"]),
            "kind_label": "Banknot" if item["kind"] == "banknote" else "Madeni para",
        }

    def refresh(self):
        self._extra.update(
            grades=grades(self.store.engine),
            phone_allowed=self.store.get_setting("phone_allowed", "1") == "1",
            periods=self.store.periods(),
        )
        from collections import Counter

        all_items = self.store.items()
        if not self._search and self._kind == "all" and self._sort == "new":
            filtered_items = [self.present(r) for r in all_items]
        else:
            filtered_items = [
                self.present(r)
                for r in self.store.items(self._search, self._kind, self._sort)
            ]
        self._items = filtered_items
        all_series = self.store.series()
        from .balkans import EURO_USERS, EURO_SOURCE

        self._extra.update(euroUsers=EURO_USERS, euroSource=EURO_SOURCE)
        countries = Counter()
        units = Counter()
        for row in all_items:
            countries[row["country"]] += row["quantity"]
            units[row["currency"]] += row["quantity"]
        catalog = self.store.index()
        by_id = {v["id"]: v for v in catalog}
        for row in self._items:
            match = by_id.get(row["variant_id"], {})
            row["series"] = match.get("series", "")
            row["status"] = match.get("status", "Doğrulanmadı")
        self._items = [
            row
            for row in self._items
            if all(
                not val or val.casefold() in str(row.get(key) or "").casefold()
                for key, val in self._filters.items()
            )
        ]
        if self._sort == "value":
            from decimal import Decimal

            with self.store.connect() as db:
                prices = {
                    r["item_id"]: Decimal(r["amount"]) * Decimal(r["fx"])
                    if r["fx"]
                    else None
                    for r in db.execute(
                        """SELECT v.*,CASE WHEN v.currency='TRY' THEN '1' ELSE (SELECT amount FROM rate WHERE code=v.currency ORDER BY dated DESC LIMIT 1) END AS fx FROM valuation v WHERE kind='estimate' ORDER BY dated,id"""
                    )
                }
            self._items.sort(
                key=lambda row: (
                    prices.get(row["id"])
                    if prices.get(row["id"]) is not None
                    else Decimal(-1)
                ),
                reverse=True,
            )
        if self._sort == "condition":
            ranks = {
                k: {label: i for i, label in enumerate(v)}
                for k, v in self._extra["grades"].items()
            }
            self._items.sort(key=lambda x: ranks[x["kind"]].get(x["condition"], 100))
        self._extra.update(
            countries=[dict(name=k, total=v) for k, v in countries.most_common()],
            units=[dict(name=k, total=v) for k, v in units.most_common()],
            incomplete=len(
                {
                    v["series_id"]
                    for v in catalog
                    if not v["owned"] and not v["excluded"]
                }
            ),
            catalog=catalog,
            timeline=sorted(
                all_series, key=lambda s: (s["country"], s["start_year"] or 0)
            ),
            atlasCountries=sorted({s["country"] for s in all_series}.union(EURO_USERS)),
        )
        self._series = self.store.series(self._search, self._kind)
        self._stats = self.store.stats()
        if not any(x["id"] == self._selected for x in self._items):
            self._selected = self._items[0]["id"] if self._items else ""
        if not any(x["id"] == self._selected_series for x in self._series):
            self._selected_series = self._series[0]["id"] if self._series else ""
        self._variants = (
            self.atlas_rows(self._selected_series) if self._selected_series else []
        )
        with self.store.connect() as db:
            rates = [
                dict(x) for x in db.execute("SELECT * FROM rate ORDER BY dated DESC")
            ]
        self._extra.update(
            rates=rates,
            auto_fx=self.store.get_setting("auto_fx", "0") == "1",
            wishes=self.store.wishes(),
            history=self.store.history(),
            setup=self.store.get_setting("setup", "") == "yes",
            name=self.store.get_setting("name", "Monetra"),
            auto=self.store.get_setting("auto", "0") == "1",
            summary=summary(self._variants),
        )
        self.changed.emit()

    @Property(bool, notify=changed)
    def dark(self):
        return self._dark

    @Property("QVariantList", notify=changed)
    def items(self):
        return self._items

    @Property("QVariantList", notify=changed)
    def series(self):
        return self._series

    @Property("QVariantList", notify=changed)
    def variants(self):
        return self._variants

    @Property("QVariantMap", notify=changed)
    def stats(self):
        return self._stats

    @Property("QVariantMap", notify=changed)
    def selected(self):
        return next((x for x in self._items if x["id"] == self._selected), {})

    @Property("QVariantMap", notify=changed)
    def selectedSeries(self):
        return next((x for x in self._series if x["id"] == self._selected_series), {})

    @Property("QVariantMap", notify=changed)
    def linkedSeries(self):
        ident = self.selected.get("variant_id")
        series = self.store.linked_series(ident)
        if series:
            for v in series["variants"]:
                v["thumb"] = (
                    self._photo_url(v.get("personal_preview")) or v.get("front") or ""
                )
            series.update(summary(series["variants"], ident))
        return series

    @Slot(bool)
    def setDark(self, value):
        self._dark = value
        self.store.set_setting("theme", "dark" if value else "light")
        self.changed.emit()

    @Slot("QVariantMap")
    def narrow(self, filters):
        self._filters = filters
        self.refresh()

    @Slot(str, str, str)
    def filter(self, search, kind, sort):
        if self._extra["busy"]:
            return
        if search == self._search and kind == self._kind and sort == self._sort:
            return
        self._search, self._kind, self._sort = search, kind, sort
        self.refresh()

    @Slot(str)
    def select(self, ident):
        self._selected = ident
        self.changed.emit()

    @Slot(str, result="QVariantMap")
    def atlasPhotos(self, ident):
        partial = {}
        for candidate in self.store.photo_candidates(ident):
            pair = {}
            for side in ("front", "back"):
                original = self._photo_url(candidate[side + "_path"])
                preview = self._photo_url(candidate[side + "_preview"])
                if original or preview:
                    pair[side] = preview or original
                    pair[side + "_original"] = original or preview
            if pair.get("front") and pair.get("back"):
                return pair
            if not partial:
                partial = pair
        return partial

    def atlas_rows(self, ident):
        from datetime import date
        from .storage import legal_status

        rows = self.store.variants(ident)
        if self._extra["atlas_day"]:
            day = date.fromisoformat(self._extra["atlas_day"])
            for row in rows:
                row["status"] = legal_status(row, day)
        return rows

    @Slot(str)
    def atlasDate(self, text):
        from datetime import date

        try:
            day = date.fromisoformat(text.strip()) if text.strip() else None
            if day and day > date.today():
                raise ValueError
        except ValueError:
            self.message.emit(
                "Bugün veya daha önceki bir tarihi YYYY-AA-GG biçiminde girin."
            )
            return
        self._extra["atlas_day"] = day.isoformat() if day else ""
        self.selectSeries(self._selected_series)

    @Slot(str)
    def selectSeries(self, ident):
        self._selected_series = ident
        self._variants = self.atlas_rows(ident)
        self._extra["summary"] = summary(self._variants)
        self.changed.emit()

    @Property("QVariantList", notify=changed)
    def gallery(self):
        ident = self.selected.get("id")
        if not ident:
            return []
        return [
            dict(
                r,
                url=self._photo_url(r["original"]),
                thumb=self._photo_url(r["preview"]),
            )
            for r in self.store.photos(ident)
        ]

    def save_photos(self, args):
        from PIL import Image
        from datetime import datetime

        data = args["record"]
        old = next((r for r in self.store.items() if r["id"] == data.get("id")), {})
        for face in ("front", "back"):
            url = QUrl(args.get(face, ""))
            if url.isLocalFile():
                original, preview = import_photo(url.toLocalFile(), self.photo_root)
            else:
                original, preview = old.get(face + "_path"), old.get(face + "_preview")
            data[face + "_path"], data[face + "_preview"] = original, preview
        if data["front_path"] and data["front_path"] == data["back_path"]:
            raise ValueError("İki yüzde aynı dosya var. Farklı fotoğraflar seçin.")
        data["added"] = []
        for uri in args.get("more", []):
            path = QUrl(uri).toLocalFile()
            original, preview = import_photo(path, self.photo_root)
            with Image.open(path) as img:
                try:
                    captured = datetime.strptime(
                        str(img.getexif().get_ifd(34665).get(36867)),
                        "%Y:%m:%d %H:%M:%S",
                    ).isoformat()
                except (TypeError, ValueError, KeyError):
                    captured = None
            data["added"].append((original, preview, captured))
        data["removed"] = args.get("removed", [])
        return {
            "id": self.store.save_item(data),
            "message": "Koleksiyon kaydı kaydedildi.",
        }

    @Slot(str, str, int)
    def rotatePhoto(self, ident, face, degrees):
        """Non-destructively rotate a stored front/back photo into a new archive copy."""
        from .images import transform_photo

        if face not in ("front", "back"):
            self.message.emit("Geçersiz fotoğraf yüzü.")
            return
        try:
            record = next((r for r in self.store.items() if r["id"] == ident), None)
            if not record:
                raise ValueError("Kayıt bulunamadı.")
            rel = record.get(face + "_path")
            if not rel:
                raise ValueError("Döndürülecek fotoğraf bulunamadı.")
            source = (self.photo_root / rel).resolve()
            if not source.is_relative_to(self.photo_root.resolve()) or not source.is_file():
                raise ValueError("Fotoğraf dosyasına ulaşılamıyor.")
            new_orig, new_prev = transform_photo(source, self.photo_root, rotate=int(degrees) % 360)
            record[face + "_path"] = new_orig
            record[face + "_preview"] = new_prev
            self.store.save_item(record)
            self.refresh()
            self.message.emit("Fotoğraf döndürüldü. Özgün kopya arşivde korundu.")
        except Exception as exc:
            self.message.emit("Fotoğraf döndürülemedi: " + str(exc))

    @Slot(str, str, int, int, int, int)
    def cropPhoto(self, ident, face, left_pct, top_pct, right_pct, bottom_pct):
        """Non-destructively crop a stored front/back photo by percentage box (0–100)."""
        from PIL import Image, ImageOps
        from .images import transform_photo

        if face not in ("front", "back"):
            self.message.emit("Geçersiz fotoğraf yüzü.")
            return
        try:
            record = next((r for r in self.store.items() if r["id"] == ident), None)
            if not record:
                raise ValueError("Kayıt bulunamadı.")
            rel = record.get(face + "_path")
            if not rel:
                raise ValueError("Kırpılacak fotoğraf bulunamadı.")
            source = (self.photo_root / rel).resolve()
            if not source.is_relative_to(self.photo_root.resolve()) or not source.is_file():
                raise ValueError("Fotoğraf dosyasına ulaşılamıyor.")
            with Image.open(source) as im:
                norm = ImageOps.exif_transpose(im)
                w, h = norm.width, norm.height
            box = (
                max(0, int(w * left_pct / 100)),
                max(0, int(h * top_pct / 100)),
                min(w, int(w * right_pct / 100)),
                min(h, int(h * bottom_pct / 100)),
            )
            new_orig, new_prev = transform_photo(source, self.photo_root, crop_box=box)
            record[face + "_path"] = new_orig
            record[face + "_preview"] = new_prev
            self.store.save_item(record)
            self.refresh()
            self.message.emit("Fotoğraf kırpıldı. Özgün kopya arşivde korundu.")
        except Exception as exc:
            self.message.emit("Fotoğraf kırpılamadı: " + str(exc))

    @Slot(str)
    def remove(self, ident):
        try:
            self.store.delete_item(ident)
            self.refresh()
            self.message.emit("Kayıt silindi. Fotoğraf arşivi korundu.")
        except Exception as exc:
            self.message.emit("Silinemedi: " + str(exc))

    @Slot(QUrl)
    def importCatalog(self, url):
        try:
            n = self.store.import_catalog(url.toLocalFile())
            self.refresh()
            self.message.emit(
                f"Katalog içe aktarıldı ({n} varyant). Kaynakları ayrıca doğrulayın."
            )
        except Exception as exc:
            self.message.emit("Katalog yüklenemedi: " + str(exc))

    @Slot(str, str, str, str)
    def addEstimate(self, ident, amount, currency, source):
        try:
            self.store.add_valuation(ident, "estimate", amount, currency, source)
            self.refresh()
            self.message.emit("Değerleme kaydedildi.")
        except Exception as exc:
            self.message.emit("Değerleme kaydedilemedi: " + str(exc))

    done = Signal(object)
    incoming = Signal(str, str)

    @Property("QVariantMap", notify=changed)
    def extra(self):
        return self._extra

    @Slot(str, "QVariantMap")
    def run(self, op, args):
        from .archive import snapshot, restore, report
        from .phone import Pair
        from datetime import datetime
        import threading

        if self._extra["busy"]:
            self.message.emit("İşlem devam ediyor.")
            return
        try:
            if op == "link":
                record = next(i for i in self.store.items() if i["id"] == args["item"])
                if args["variant"]:
                    v = next(
                        v for v in self._extra["catalog"] if v["id"] == args["variant"]
                    )
                    if (
                        record["kind"] != v["kind"]
                        or record["denomination"] != v["denomination"]
                    ):
                        raise ValueError("Tür veya değer eşleşmedi.")
                    record.update(country=v["country"], currency=v["currency"])
                record["variant_id"] = args["variant"]
                self.store.save_item(record)
            elif op == "stop":
                if self.pair:
                    self.pair.stop()
                self._extra["qr"] = ""
            elif op == "grades":
                save_grades(self.store.engine, args)
            elif op == "exclude":
                self.store.exclude(args["id"], args["excluded"])
            elif op == "phone":
                if not self._extra["phone_allowed"]:
                    raise ValueError(
                        "Önce tercihlerden telefon aktarımını etkinleştirin."
                    )
                if self.pair:
                    self.pair.stop()
                self.pair = Pair(
                    self.root / "incoming" / str(datetime.now().timestamp()),
                    self.incoming.emit,
                )
                self._extra["qr"] = self.pair.start(args["ip"])
            elif op == "wish":
                self.store.wish(
                    args["id"], args["budget"], args["priority"], args["notes"]
                )
            elif op == "forget":
                with self.store.connect() as db:
                    db.execute("DELETE FROM wish WHERE variant_id=?", (args["id"],))
            elif op == "setup":
                allowed = args.get("phone_allowed", self._extra["phone_allowed"])
                self.store.set_setting("phone_allowed", "1" if allowed else "0")
                if not allowed and self.pair:
                    self.pair.stop()
                    self._extra["qr"] = ""
                self.store.set_setting("base", args.get("base", "TRY"))
                self.store.set_setting("auto_fx", "1" if args.get("auto_fx") else "0")
                self.store.set_setting("name", args["name"].strip() or "Monetra")
                self.store.set_setting("auto", "1" if args["auto"] else "0")
                self.store.set_setting("setup", "yes")
            elif op == "rate":
                self.store.rate(
                    args["code"], args["amount"], args["date"], args["source"]
                )
            elif op == "valuation":
                self.store.add_valuation(
                    args["id"],
                    args["kind"],
                    args["amount"],
                    args["code"],
                    args["source"],
                    args["date"],
                    args.get("grade_note", ""),
                )
            elif op in (
                "relocate",
                "fx",
                "online",
                "save",
                "backup",
                "restore",
                "report",
                "recognize",
                "mobile",
                "catalog",
                "auto",
            ):
                if op in ("restore", "relocate") and self.pair:
                    self.pair.stop()
                    self._extra["qr"] = ""
                path = Path(QUrl(args.get("url", "")).toLocalFile())
                if op in ("backup", "report") and path.resolve().is_relative_to(
                    self.root.resolve()
                ):
                    raise ValueError("Uygulama veri klasörü dışında bir hedef seçin.")
                if op == "backup" and path.suffix.lower() != ".zip":
                    raise ValueError("ZIP uzantısı gerekli.")
                rows = self._items
                self._extra["busy"] = True
                self.changed.emit()

                def work():
                    try:
                        result = {}
                        if op == "relocate":
                            from .profile import relocate

                            result = {
                                "dest": str(relocate(self.home, self.store, path)),
                                "message": "Yeni konum etkin. Önceki kopya korundu.",
                            }
                        elif op == "save":
                            result = self.save_photos(args)
                        elif op == "fx":
                            from .providers import update_rates

                            result = update_rates(self.store)
                            self.store.set_setting(
                                "last_fx", datetime.now().date().isoformat()
                            )
                        elif op == "online":
                            from .providers import search_types

                            result = search_types(
                                args["query"], args["category"], int(args["page"])
                            )
                        elif op == "auto":
                            snapshot(
                                self.store,
                                self.root
                                / "backups"
                                / datetime.now().strftime("auto-%Y%m%d.zip"),
                            )
                        elif op == "backup":
                            snapshot(self.store, path)
                        elif op == "restore":
                            restore(self.store, path)
                        elif op == "report":
                            report(rows, path)
                        elif op == "mobile":
                            from .mobile import import_mobile

                            result = import_mobile(self.store, self.photo_root, path)
                        elif op == "catalog":
                            self.store.import_catalog(path)
                        else:
                            from .recognize import analyze

                            paths = [
                                QUrl(args[k]).toLocalFile()
                                for k in ("front", "back")
                                if args.get(k)
                            ]
                            if not paths:
                                raise ValueError("Ön yüz seçin.")
                            result = analyze(paths, self.store, self.photo_root)
                        self.done.emit((op, result, ""))
                    except PermissionError:
                        import logging

                        logging.getLogger("monetra").warning(
                            "İşlem başarısız %s (PermissionError)", op
                        )
                        self.done.emit(
                            (
                                op,
                                {},
                                "Erişim engellendi. Seçilen klasör ve dosya izinlerini kontrol edin.",
                            )
                        )
                    except OSError as exc:
                        import errno, logging

                        logging.getLogger("monetra").warning(
                            "İşlem başarısız %s (%s)", op, type(exc).__name__
                        )
                        msg = (
                            "Disk alanı yetersiz. Yer açıp tekrar deneyin."
                            if exc.errno == errno.ENOSPC
                            else str(exc)
                        )
                        self.done.emit((op, {}, msg))
                    except Exception as exc:
                        import logging

                        logging.getLogger("monetra").warning(
                            "İşlem başarısız %s (%s)", op, type(exc).__name__
                        )
                        self.done.emit((op, {}, str(exc)))

                threading.Thread(target=work, daemon=True).start()
                return
            self.refresh()
            self.message.emit("İşlem tamamlandı.")
        except Exception as exc:
            self.message.emit(str(exc))

    @Slot(object)
    def finish(self, result):
        op, data, error = result
        self._extra["busy"] = False
        if op == "relocate" and not error:
            self.root = Path(data["dest"])
            self.store = Store(self.root / "collection.sqlite3")
            self.photo_root = self.root / "photos"
            self._extra["location"] = str(self.root)
        if op == "save" and not error:
            self._selected = data["id"]
            self._filters = {}
            self._search, self._kind = "", "all"
        if op == "online":
            self._extra["online"] = data
        if op == "recognize":
            self._extra["result"] = data
        if op == "restore" and not error:
            seed(self.store)
            self._dark = self.store.get_setting("theme", "dark") == "dark"
        self.refresh()
        self.message.emit(error or data.get("message") or "İşlem tamamlandı.")
        if op == "save" and not error:
            self.saved.emit()
        if op == "auto":
            self.autoRates()

    @Slot(str, str)
    def received(self, a, b):
        if self._extra["busy"]:
            from PySide6.QtCore import QTimer

            QTimer.singleShot(300, lambda: self.received(a, b))
            return
        self.run("stop", {})
        self._extra["front"] = QUrl.fromLocalFile(a).toString()
        self._extra["back"] = QUrl.fromLocalFile(b).toString() if b else ""
        self.changed.emit()
        self.photosReady.emit()

    photosReady = Signal()
