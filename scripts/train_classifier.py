"""Train a lightweight versioned prototype classifier from data/classifier_dataset."""

from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np

from monetra.classifier import extract_features, sha256_file

DATASET_DIR = Path("data/classifier_dataset")
MODEL_DIR = Path("monetra/assets/models")


def train(dataset_dir: Path = DATASET_DIR, model_dir: Path = MODEL_DIR, version: str = "0.1.0") -> dict:
    manifest = json.loads((dataset_dir / "manifest.json").read_text(encoding="utf8"))
    labels = json.loads((dataset_dir / "labels.json").read_text(encoding="utf8"))
    idx_map = {label: i for i, label in enumerate(labels)}

    buckets: list[list[np.ndarray]] = [[] for _ in labels]
    for row in manifest["items"]:
        if row["split"] != "train":
            continue
        img = cv2.imread(str(dataset_dir / row["path"]), cv2.IMREAD_COLOR)
        if img is None:
            continue
        buckets[idx_map[row["label"]]].append(extract_features(img))

    dim = len(buckets[0][0])
    embeddings = np.zeros((len(labels), dim), dtype=np.float32)
    for i, vecs in enumerate(buckets):
        if not vecs:
            continue
        mean_vec = np.mean(np.stack(vecs, axis=0), axis=0)
        norm = float(np.linalg.norm(mean_vec))
        embeddings[i] = mean_vec / norm if norm > 1e-6 else mean_vec

    # Evaluate honestly on held-out val split
    top1 = 0
    top5 = 0
    total = 0
    for row in manifest["items"]:
        if row["split"] != "val":
            continue
        img = cv2.imread(str(dataset_dir / row["path"]), cv2.IMREAD_COLOR)
        if img is None:
            continue
        q = extract_features(img)
        scores = embeddings @ q
        order = np.argsort(-scores)[:5]
        target = idx_map[row["label"]]
        if order[0] == target:
            top1 += 1
        if target in order:
            top5 += 1
        total += 1

    model_dir.mkdir(parents=True, exist_ok=True)
    emb_path = model_dir / "prototypes.npz"
    np.savez_compressed(emb_path, embeddings=embeddings)
    (model_dir / "labels.json").write_text(json.dumps(labels, ensure_ascii=False, indent=1), encoding="utf8")

    metrics = {
        "val_samples": total,
        "top1_accuracy": round(top1 / total, 4) if total else 0.0,
        "top5_accuracy": round(top5 / total, 4) if total else 0.0,
    }
    model_manifest = {
        "schema": 1,
        "version": version,
        "backend": "prototypes",
        "file": emb_path.name,
        "labels": "labels.json",
        "classes": len(labels),
        "sha256": sha256_file(emb_path),
        "metrics": metrics,
        "note": "Catalog reference prototype model. Not evaluated on real phone photographs.",
    }
    (model_dir / "model_manifest.json").write_text(
        json.dumps(model_manifest, ensure_ascii=False, indent=2), encoding="utf8"
    )
    return model_manifest


if __name__ == "__main__":
    res = train()
    m = res["metrics"]
    print(
        f"Model kaydedildi: v{res['version']} · {res['classes']} sınıf · "
        f"Val Top-1: {100*m['top1_accuracy']:.1f}% · Top-5: {100*m['top5_accuracy']:.1f}% "
        f"({m['val_samples']} örnek)"
    )
