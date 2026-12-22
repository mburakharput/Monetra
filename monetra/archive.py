"""Consistent SQLite snapshots, verified restoration and filtered reports."""

import csv, hashlib, json, os, re, shutil, sqlite3, tempfile, zipfile
from pathlib import Path
from datetime import datetime

DB = "collection.sqlite3"


def check(folder):
    path = folder / DB
    if not path.is_file():
        raise ValueError("Veritabanı eksik.")
    with sqlite3.connect(path) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        if (
            db.execute("PRAGMA integrity_check").fetchone()[0] != "ok"
            or db.execute("PRAGMA foreign_key_check").fetchone()
            or db.execute("PRAGMA user_version").fetchone()[0] not in (2, 3, 4, 5)
        ):
            raise ValueError("Yedek bütünlük kontrolü başarısız.")
        query = "SELECT front_path,back_path,front_preview,back_preview FROM item"
        if db.execute("PRAGMA user_version").fetchone()[0] >= 4:
            query += " UNION ALL SELECT original,preview,NULL,NULL FROM photo"
        for row in db.execute(query):
            for rel in row:
                if rel and (
                    not re.fullmatch(
                        r"(originals|previews)/[a-f0-9]{64}\.(png|jpg|webp)",
                        rel.replace(chr(92), "/"),
                    )
                    or not (folder / "photos" / rel).is_file()
                ):
                    raise ValueError("Bağlı fotoğraf eksik veya geçersiz.")
    db.close()


def snapshot(store, target):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        stage = Path(temp)
        with store.connect() as db:
            out = sqlite3.connect(stage / DB)
            try:
                db.backup(out)
            finally:
                out.close()
        photos = store.path.parent / "photos"
        hashes = {}
        with zipfile.ZipFile(stage / "copy.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for f in [stage / DB, *photos.glob("*/*")]:
                if not f.is_file() or f.is_symlink():
                    continue
                if f.name != DB and not f.resolve().is_relative_to(photos.resolve()):
                    raise ValueError("Fotoğraf yolu geçersiz.")
                key = DB if f == stage / DB else f.relative_to(photos.parent).as_posix()
                data = f.read_bytes()
                hashes[key] = hashlib.sha256(data).hexdigest()
                z.writestr(key, data)
            z.writestr("checks.json", json.dumps(hashes))
        unpack(stage / "copy.zip", stage / "verify")
        os.replace(stage / "copy.zip", target)


def unpack(source, stage):
    stage.mkdir()
    with zipfile.ZipFile(source) as z:
        names = z.namelist()
        size = sum(i.file_size for i in z.infolist())
        if (
            len(names) != len(set(names))
            or size > shutil.disk_usage(stage).free
            or z.getinfo("checks.json").file_size > 20_000_000
        ):
            raise ValueError("Arşiv boyutu veya içeriği geçersiz.")
        hashes = json.loads(z.read("checks.json"))
        if set(names) != {*hashes, "checks.json"}:
            raise ValueError("Eksik yedek kaydı.")
        for name, digest in hashes.items():
            if name != DB and not re.fullmatch(
                r"photos/(originals|previews)/[a-f0-9]{64}\.(png|jpg|webp)", name
            ):
                raise ValueError("Geçersiz arşiv yolu.")
            dest = stage / name
            dest.parent.mkdir(exist_ok=True, parents=True)
            with z.open(name) as f, dest.open("xb") as out:
                shutil.copyfileobj(f, out)
            with dest.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                    raise ValueError("Dosya özeti uyuşmuyor.")
    check(stage)


def restore(store, source):
    root = store.path.parent
    with tempfile.TemporaryDirectory(dir=root) as temp:
        stage = Path(temp) / "incoming"
        unpack(source, stage)
        from .storage import Store

        staging = Store(stage / DB)
        staging.stats()
        staging.index()
        staging.history()
        staging.wishes()
        staging.items()
        for series in staging.series():
            staging.variants(series["id"])
        snapshot(
            store,
            root / "backups" / datetime.now().strftime("onceki-%Y%m%d-%H%M%S-%f.zip"),
        )
        moved = []
        installed = []
        try:
            for key in ("photos", DB):
                live = root / key
                if live.exists():
                    live.rename(Path(temp) / key)
                    moved.append(key)
                if (stage / key).exists():
                    (stage / key).rename(live)
                    installed.append(key)
            check(root)
        except Exception:
            for key in reversed(installed):
                (root / key).rename(stage / key)
            for key in reversed(moved):
                (Path(temp) / key).rename(root / key)
            raise


def report(rows, path):
    table = [
        [
            "Ülke",
            "Birim",
            "Değer",
            "Tür",
            "Yıl",
            "Adet",
            "Kondisyon",
            "Darphane",
            "Seri no",
        ]
    ]
    for r in rows:
        table.append(
            [
                str(r.get(k) or "")
                for k in (
                    "country",
                    "currency",
                    "denomination",
                    "kind_label",
                    "year",
                    "quantity",
                    "condition",
                    "mint",
                    "serial",
                )
            ]
        )
    if path.suffix.lower() == ".pdf":
        from reportlab.pdfgen.canvas import Canvas
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont

        font = Path(os.getenv("WINDIR", "C:/Windows")) / "Fonts/arial.ttf"
        pdfmetrics.registerFont(
            TTFont(
                "Local",
                str(
                    font
                    if font.exists()
                    else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
                ),
            )
        )
        c = Canvas(str(path), pagesize=(842, 595))
        for i in range(1, max(2, len(table)), 30):
            c.setFont("Local", 10)
            for j, row in enumerate([table[0]] + table[i : i + 30]):
                for k, value in enumerate(row):
                    size = min(
                        10, 84 / max(1, pdfmetrics.stringWidth(value, "Local", 1))
                    )
                    c.setFont("Local", size)
                    c.drawString(16 + 90 * k, 560 - 17 * j, value)
            c.showPage()
        c.save()
        return
    safe = [
        [("'" + x if x.lstrip().startswith(("=", "+", "-", "@")) else x) for x in row]
        for row in table
    ]
    if path.suffix.lower() == ".xlsx":
        from openpyxl import Workbook

        book = Workbook()
        for row in safe:
            book.active.append(row)
        book.save(path)
    elif path.suffix.lower() == ".csv":
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f, delimiter=";").writerows(safe)
    else:
        raise ValueError("PDF, CSV veya XLSX uzantısı seçin.")
