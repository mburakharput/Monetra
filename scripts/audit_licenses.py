"""Verify attribution and license metadata for every bundled offline catalog image."""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

from monetra.artwork import PAIRS, PHOTOS, RIGHTS

ROOT = Path(__file__).resolve().parents[1] / "monetra" / "assets" / "catalog"


def main() -> None:
    by_license = Counter()
    issues = []

    for key, faces in PHOTOS.items():
        if len(faces) != 2:
            issues.append(f"{key}: expected 2 faces, got {len(faces)}")
        if not (ROOT / f"{key}.zip").is_file():
            issues.append(f"{key}: missing zip archive")
        for idx, meta in enumerate(faces):
            lic = meta.get("license", "")
            credit = (meta.get("credit") or "").strip()
            url = (meta.get("url") or "").strip()
            if lic not in RIGHTS:
                issues.append(f"{key}[{idx}]: unknown license '{lic}'")
            if not credit:
                issues.append(f"{key}[{idx}]: missing credit")
            if not url.startswith("https://"):
                issues.append(f"{key}[{idx}]: invalid source url '{url}'")
            by_license[lic] += 1

    print(f"Toplam çevrimdışı arşiv (photos.json): {len(PHOTOS)} (+ {len(PAIRS)} PAIRS = {len(PHOTOS) + len(PAIRS)})")
    print("Lisans dağılımı (yüz bazlı):")
    for lic, count in by_license.most_common():
        label, _url = RIGHTS.get(lic, ("?", ""))
        print(f"  {lic:<10} {count:4d} yüz  · {label}")
    print(f"Sorun sayısı: {len(issues)}")
    for item in issues[:20]:
        print("  !", item)
    if issues:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
