"""Build offline display copies from the original catalog previews."""
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1] / "monetra/assets/catalog"


def enlarge(data):
    with Image.open(BytesIO(data)) as image:
        w, h = image.size
        if max(w, h) >= 550:
            return None
        scale = min(4, (800 if min(w, h) / max(w, h) > .85 else 1200) / max(w, h))
        size = (round(w * scale), round(h * scale))
        view = image.convert("RGBA").resize(size, Image.Resampling.LANCZOS)
        rgb = view.convert("RGB").filter(ImageFilter.UnsharpMask(1.2, 55, 4))
        rgb.putalpha(view.getchannel("A"))
        out = BytesIO()
        rgb.save(out, "WEBP", quality=95, method=5)
        return out.getvalue(), max(w, h), max(size)


def build():
    metadata = ROOT / "photos.json"
    photos = json.loads(metadata.read_text(encoding="utf8"))
    for key, pair in photos.items():
        if any(face["license"] == "ECB" for face in pair):
            continue
        archive = ROOT / (key + ".zip")
        with ZipFile(archive) as src:
            originals = {face: src.read(face + ".webp") for face in ("front", "back")}
        additions = {}
        for face, info in zip(originals, pair, strict=True):
            result = enlarge(originals[face])
            if result:
                data, source, target = result
                additions[face] = data
                info["enlargement"] = [source, target]
                print(key, face, source, target)
        if additions:
            temp = archive.with_suffix(".tmp")
            with ZipFile(temp, "w") as dst:
                for face, data in originals.items():
                    dst.writestr(face + ".webp", data)
                for face, data in additions.items():
                    dst.writestr(face + "-large.webp", data)
            temp.replace(archive)
    metadata.write_text(json.dumps(photos, ensure_ascii=False, sort_keys=True, indent=1) + "\n", encoding="utf8")


if __name__ == "__main__":
    build()
