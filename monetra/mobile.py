"""Portable phone exports. Never accept SQL, paths or updates from a file."""

import base64
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from uuid import UUID
from .images import import_photo

LIMIT = 50_000_000


def import_mobile(store, photos, path):
    with Path(path).open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("50 MB sınırı aşıldı. Kayıtları ayrı ayrı aktarın.")
    package = json.loads(raw)
    rows = (
        package.get("items")
        if isinstance(package, dict) and package.get("format") == "monetra-cep-1"
        else None
    )
    if not isinstance(rows, list) or not 1 <= len(rows) <= 500:
        raise ValueError("Geçerli bir Monetra Cep dosyası seçin.")
    added = 0
    with TemporaryDirectory() as tmp, store.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        for row in rows:
            if not isinstance(row, dict) or not all(
                isinstance(v, str) for v in row.values()
            ):
                raise ValueError("Bozuk Cep kaydı.")
            ident = str(UUID(row["id"]))
            if db.execute("SELECT 1 FROM item WHERE id=?", (ident,)).fetchone():
                continue
            data = {
                k: row.get(k, "")
                for k in (
                    "country",
                    "currency",
                    "denomination",
                    "kind",
                    "year",
                    "notes",
                    "variant_id",
                    "serial",
                )
            }
            data["id"] = ident
            for face in ("front", "back"):
                if photo := row.get(face):
                    if (
                        not photo.startswith("data:image/jpeg;base64,")
                        or len(photo) > 10_000_000
                    ):
                        raise ValueError("Geçersiz Cep fotoğrafı.")
                    source = Path(tmp) / face
                    source.write_bytes(
                        base64.b64decode(photo.split(",", 1)[1], validate=True)
                    )
                    original, preview = import_photo(source, Path(tmp) / "staged")
                    data[face + "_path"] = original
                    data[face + "_preview"] = preview
            if data.get("front_path") and data.get("front_path") == data.get(
                "back_path"
            ):
                raise ValueError("İki yüz için farklı fotoğraflar seçin.")
            store.save_item(data, transaction=db)
            added += 1
        staged = Path(tmp) / "staged"
        for f in staged.glob("*/*"):
            target = Path(photos) / f.relative_to(staged)
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                from shutil import copyfile

                temp = target.with_suffix(".mobile.tmp")
                try:
                    copyfile(f, temp)
                    temp.replace(target)
                finally:
                    temp.unlink(missing_ok=True)
    return {
        "message": f"{added} yeni kayıt eklendi. {len(rows) - added} mevcut kayıt atlandı."
    }
