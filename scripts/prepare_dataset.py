"""Export offline catalog banknote/coin faces into a labeled train/val dataset."""

from __future__ import annotations

import base64
import json
from pathlib import Path
import tempfile

import cv2
import numpy as np

from monetra.catalog import seed
from monetra.storage import Store

DEFAULT_OUT = Path("data/classifier_dataset")


def augment(img: np.ndarray, mode: str) -> np.ndarray:
    if mode == "clean":
        return img
    if mode == "dim":
        return np.clip(img.astype(np.float32) * 0.72 + 12, 0, 255).astype(np.uint8)
    if mode == "bright":
        return np.clip(img.astype(np.float32) * 1.22 + 20, 0, 255).astype(np.uint8)
    if mode == "blur":
        return cv2.GaussianBlur(img, (5, 5), 1.1)
    if mode == "rot_pos":
        h, w = img.shape[:2]
        m = cv2.getRotationMatrix2D((w / 2, h / 2), 3.0, 1.0)
        return cv2.warpAffine(img, m, (w, h), borderMode=cv2.BORDER_REPLICATE)
    if mode == "rot_neg":
        h, w = img.shape[:2]
        m = cv2.getRotationMatrix2D((w / 2, h / 2), -3.0, 1.0)
        return cv2.warpAffine(img, m, (w, h), borderMode=cv2.BORDER_REPLICATE)
    return img


def build_dataset(out_dir: Path = DEFAULT_OUT) -> dict:
    train_dir = out_dir / "train"
    val_dir = out_dir / "val"
    train_dir.mkdir(parents=True, exist_ok=True)
    val_dir.mkdir(parents=True, exist_ok=True)

    labels: list[str] = []
    manifest_rows: list[dict] = []

    with tempfile.TemporaryDirectory() as tmp:
        store = Store(Path(tmp) / "dataset.sqlite3")
        seed(store)
        for s in store.series():
            for v in store.variants(s["id"]):
                vid = v["id"]
                if not v.get("front") and not v.get("back"):
                    continue
                labels.append(vid)
                for face in ("front", "back"):
                    b64 = v.get(face)
                    if not b64:
                        continue
                    raw = base64.b64decode(b64.split(",", 1)[1])
                    img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
                    if img is None:
                        continue
                    c_train = train_dir / vid
                    c_val = val_dir / vid
                    c_train.mkdir(parents=True, exist_ok=True)
                    c_val.mkdir(parents=True, exist_ok=True)
                    for mode in ("clean", "dim", "bright"):
                        p = c_train / f"{face}_{mode}.jpg"
                        cv2.imwrite(str(p), augment(img, mode), [cv2.IMWRITE_JPEG_QUALITY, 90])
                        manifest_rows.append({"split": "train", "label": vid, "face": face, "aug": mode, "path": p.relative_to(out_dir).as_posix()})
                    for mode in ("blur", "rot_pos", "rot_neg"):
                        p = c_val / f"{face}_{mode}.jpg"
                        cv2.imwrite(str(p), augment(img, mode), [cv2.IMWRITE_JPEG_QUALITY, 88])
                        manifest_rows.append({"split": "val", "label": vid, "face": face, "aug": mode, "path": p.relative_to(out_dir).as_posix()})

    labels = sorted(set(labels))
    (out_dir / "labels.json").write_text(json.dumps(labels, ensure_ascii=False, indent=1), encoding="utf8")
    summary = {
        "schema": 1,
        "source": "Monetra offline catalog references (no personal user photos)",
        "classes": len(labels),
        "total_images": len(manifest_rows),
        "train_images": sum(1 for r in manifest_rows if r["split"] == "train"),
        "val_images": sum(1 for r in manifest_rows if r["split"] == "val"),
        "items": manifest_rows,
    }
    (out_dir / "manifest.json").write_text(json.dumps(summary, ensure_ascii=False), encoding="utf8")
    return summary


if __name__ == "__main__":
    info = build_dataset()
    print(f"Dataset hazır: {info['classes']} sınıf · {info['train_images']} train · {info['val_images']} val ({info['total_images']} toplam)")
