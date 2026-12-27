"""Move a profile by verified copy. Never delete the old profile."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
from .archive import DB, snapshot, unpack, check


def active(home):
    marker = home / "profile.path"
    if not marker.exists():
        return home
    target = Path(marker.read_text(encoding="utf8"))
    if not target.is_absolute() or not (target / DB).is_file():
        raise RuntimeError(
            "Monetra koleksiyonuna ulaşılamıyor. Seçilen diski bağlayıp tekrar deneyin. "
            + str(target)
        )
    return target


def relocate(home, store, parent):
    parent = Path(parent).resolve()
    if not parent.exists() or not parent.is_dir():
        raise ValueError(
            "Geçerli profil dışında, MonetraData içermeyen bir klasör seçin."
        )
    dest = parent / "MonetraData"
    if (
        not parent.is_dir()
        or dest.exists()
        or parent.is_relative_to(store.path.parent.resolve())
        or parent.is_relative_to(home.resolve())
    ):
        raise ValueError(
            "Geçerli profil dışında, MonetraData içermeyen bir klasör seçin."
        )
    with TemporaryDirectory(dir=parent) as temp:
        zipfile = Path(temp) / "profile.zip"
        snapshot(store, zipfile)
        staged = Path(temp) / "ready"
        unpack(zipfile, staged)
        check(staged)
        dest.mkdir()
        for f in staged.iterdir():
            f.rename(dest / f.name)
    check(dest)
    marker = home / "profile.path"
    tmp = home / "profile.path.new"
    tmp.write_text(str(dest), encoding="utf8")
    os.replace(tmp, marker)
    return dest
