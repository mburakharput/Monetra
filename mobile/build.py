"""Run with python -m mobile.build [output.html] from repository root."""

import base64
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit
from tempfile import TemporaryDirectory
from monetra.catalog import seed
from monetra.storage import Store


def build(target):
    with TemporaryDirectory() as temp:
        store = Store(Path(temp) / "atlas.sqlite")
        seed(store)
        keys = "id series_id country currency kind series denomination title checked_on status source_url issue_date legal_until exchange_until".split()
        atlas = []
        for series in store.series():
            for row in store.variants(series["id"]):
                row["series"] = series["title"]
                row["series_url"] = series["source_url"]
                row["shared"] = series["shared"]
                row["previewable"] = row.get("previewable", False)
                row["external"] = row.get("external", [])
                row["back_rights"] = row.get("back_rights", row.get("license_url"))
                if row.get("license_url"):
                    row["art"] = {
                        k: row[k]
                        for k in (
                            "front",
                            "back",
                            "front_source",
                            "back_source",
                            "license_url",
                            "credit",
                            "license",
                        )
                    }
                else:
                    row["art"] = None
                atlas.append(
                    {
                        k: row[k]
                        for k in keys
                        + [
                            "facts",
                            "detail_url",
                            "series_url",
                            "code",
                            "description",
                            "shared", "previewable", "external", "back_rights",
                            "art",
                        ]
                    }
                )
    template = Path(__file__).with_name("index.html").read_text(encoding="utf8")
    origins = sorted({"https://" + urlsplit(url).hostname for v in atlas
                      if v["previewable"] for url in v["external"]})
    template = template.replace("@IMAGE_HOSTS@", " ".join(origins))
    symbol = Path("monetra/assets/monetra-96.png").read_bytes()
    html = template.replace("@LOGO@", base64.b64encode(symbol).decode()).replace(
        "MONETRA_ATLAS_DATA",
        json.dumps(atlas, ensure_ascii=False).replace("<", r"\u003c"),
    )
    Path(target).write_text(html, encoding="utf8")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "Monetra-Cep.html")
