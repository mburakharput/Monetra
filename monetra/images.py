"""Private image store; validate decoded format before accepting originals."""

from pathlib import Path
from hashlib import sha256
from io import BytesIO
import os
import tempfile
from PIL import Image, ImageOps

MAX_BYTES = 25 * 1024 * 1024
MAX_PIXELS = 40_000_000


def import_photo(source, root):
    source, root = Path(source), Path(root)
    with source.open("rb") as f:
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Fotoğraf 25 MB sınırını aşıyor.")
    with Image.open(BytesIO(data)) as image:
        suffix = {"PNG": "png", "JPEG": "jpg", "WEBP": "webp"}.get(image.format)
        if (
            not suffix
            or image.width * image.height > MAX_PIXELS
            or getattr(image, "n_frames", 1) != 1
        ):
            raise ValueError(
                "Tek kare PNG, JPEG veya WebP fotoğraf seçin (en fazla 40 MP)."
            )
        image.load()
        preview = ImageOps.exif_transpose(image).convert("RGB")
        preview.thumbnail((1280, 1280))
    digest = sha256(data).hexdigest()
    original = root / "originals" / f"{digest}.{suffix}"
    thumb = root / "previews" / f"{digest}.jpg"
    for target in (original, thumb):
        target.parent.mkdir(parents=True, exist_ok=True)

    def atomic_write(target, writer):
        if target.exists():
            return
        fd, temp = tempfile.mkstemp(dir=target.parent)
        try:
            with os.fdopen(fd, "wb") as f:
                writer(f)
            os.replace(temp, target)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)

    atomic_write(original, lambda f: f.write(data))
    atomic_write(thumb, lambda f: preview.save(f, format="JPEG", quality=90))
    return str(original.relative_to(root)), str(thumb.relative_to(root))


def transform_photo(source, root, *, rotate=0, crop_box=None):
    """Non-destructive rotate (multiples of 90) and/or crop into a new stored copy."""
    if rotate not in (0, 90, 180, 270):
        raise ValueError("Döndürme açısı 0, 90, 180 veya 270 derece olmalıdır.")
    source = Path(source)
    with Image.open(source) as im:
        if getattr(im, "n_frames", 1) != 1 or im.width * im.height > MAX_PIXELS:
            raise ValueError("Geçersiz veya çok büyük fotoğraf.")
        work = ImageOps.exif_transpose(im).convert("RGB")
        if rotate:
            work = work.rotate(-rotate, expand=True)
        if crop_box is not None:
            left, top, right, bottom = (int(v) for v in crop_box)
            if not (0 <= left < right <= work.width and 0 <= top < bottom <= work.height):
                raise ValueError("Kırpma alanı görsel sınırları dışında.")
            work = work.crop((left, top, right, bottom))
        buffer = BytesIO()
        work.save(buffer, format="PNG")
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = Path(tmp.name)
        tmp.write(buffer.getvalue())
    try:
        return import_photo(tmp_path, root)
    finally:
        tmp_path.unlink(missing_ok=True)


def catalog_preview(value):
    """Accept licensed inline photographs only. Never resolve paths or URLs."""
    import base64

    if not value:
        return None
    with Image.open(BytesIO(base64.b64decode(value, validate=True))) as im:
        if (
            im.format not in ("PNG", "JPEG", "WEBP")
            or im.width * im.height > MAX_PIXELS
            or getattr(im, "n_frames", 1) != 1
        ):
            raise ValueError("Geçersiz atlas görseli.")
        im.thumbnail((800, 600))
        buffer = BytesIO()
        im.convert("RGB").save(buffer, format="JPEG", quality=86)
        return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode(
            "ascii"
        )
