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
