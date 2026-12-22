"""Offline reference pictures, never item photographs."""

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


def attach(row):
    year = PAIRS.get(row["id"])
    if year and not (row["front"] or row["back"]):
        row.update(pictures(year))
