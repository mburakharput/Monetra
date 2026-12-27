"""Offline reference pictures, never item photographs."""

import json
from urllib.parse import urlsplit
from zipfile import ZipFile, BadZipFile
import logging
import base64
from functools import lru_cache
from pathlib import Path

PAIRS = {f"world-az-old-1000-{year}": year for year in (1993, 2001)}


@lru_cache(maxsize=16)
def pictures(year):
    result = {}
    for field, side in (("front", "obverse"), ("back", "reverse")):
        path = Path(__file__).parent / "assets" / "catalog" / f"azm-{year}-{side}.jpg"
        result[field] = "data:image/jpeg;base64," + base64.b64encode(
            path.read_bytes()
        ).decode("ascii")
        result[field + "_source"] = (
            f"https://commons.wikimedia.org/wiki/File:1000_manat_{year},_Azerbaijan_({side}).jpg"
        )
    return dict(
        result,
        credit="Ilgar Rimazi · Wikimedia Commons",
        license="CC BY-SA 4.0",
        license_url="https://creativecommons.org/licenses/by-sa/4.0/",
    )


ROOT = Path(__file__).parent / "assets" / "catalog"
PHOTOS = json.loads((ROOT / "photos.json").read_text(encoding="utf8"))
REFERENCES = json.loads((ROOT / "references.json").read_text(encoding="utf8"))
RIGHTS = {
    "CBR": ("Kaynak gösterimi · Ticari kullanım dışı", "https://cbr.ru/eng/about/"),
    "PD": ("Kamu malı", "https://creativecommons.org/publicdomain/mark/1.0/"),
    "CC0": ("CC0", "https://creativecommons.org/publicdomain/zero/1.0/"),
    "ECB": ("ECB · SPECIMEN", "https://www.ecb.europa.eu/euro/banknotes/images/html/index.en.html"),
    "BOE": ("Bank of England · SPECIMEN", "https://www.bankofengland.co.uk/banknotes"),
    "BOJ": ("Bank of Japan", "https://www.boj.or.jp/en/note_tfjgs/note/"),
}
for code in ("by-sa/4.0", "by-sa/3.0", "by/4.0"):
    RIGHTS[code] = ("CC " + code.upper().replace("/", " "), f"https://creativecommons.org/licenses/{code}/")


@lru_cache(maxsize=128)
def packed(key):
    result = {}
    credits = []
    sizes = []
    with ZipFile(ROOT / (key + ".zip")) as archive:
        for face, meta in zip(("front", "back"), PHOTOS[key], strict=True):
            label, url = RIGHTS[meta["license"]]
            ext = "jpg" if meta["license"] == "ECB" else "webp"
            mime = "jpeg" if ext == "jpg" else ext
            data = archive.read(face + "." + ext)
            if ext == "webp" and meta.get("enlargement") and face + "-large.webp" in archive.namelist():
                data = archive.read(face + "-large.webp")
                before, after = meta["enlargement"]
                side = "Ön" if face == "front" else "Arka"
                sizes.append(f"{side} {before} → {after} px")
            result[face] = f"data:image/{mime};base64," + base64.b64encode(data).decode("ascii")
            result[face + "_source"] = meta["url"]
            result[face + "_rights"] = url
            credits.append(meta["credit"] + " · " + label)
    result["credit"] = " / ".join(dict.fromkeys(credits))
    result["license"] = "WebP önizleme" if ext == "webp" else "72 dpi"
    if sizes:
        result["license"] += " · Büyütülmüş · " + " / ".join(sizes)
    elif min(m.get("width") or 1000 for m in PHOTOS[key]) < 450:
        result["license"] += " · Düşük çözünürlük"
    result["license_url"] = result["front_rights"]
    return result


def previewable(urls):
    """Only direct HTTPS image files from bundled references."""
    return bool(urls) and all(
        u.scheme == "https" and u.hostname and u.hostname != "commons.wikimedia.org" and not u.username
        and u.path.lower().endswith((".jpg", ".jpeg", ".png", ".gif"))
        for u in map(urlsplit, urls)
    )


def attach(row):
    key = row["id"]
    if row["front"] or row["back"]:
        return
    row["external"] = REFERENCES.get(key, [])
    row["previewable"] = previewable(row["external"])
    try:
        if key in PAIRS:
            row.update(pictures(PAIRS[key]))
        elif key in PHOTOS:
            row.update(packed(key))
    except (OSError, BadZipFile, KeyError):
        logging.exception("Katalog görseli okunamadı %s", key)
        if key in PHOTOS:
            row["external"] = [r["url"] for r in PHOTOS[key]]
