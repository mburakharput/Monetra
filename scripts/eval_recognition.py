"""Evaluate visual similarity Top-1 / Top-8 accuracy across offline catalog images."""

from __future__ import annotations

import base64
from pathlib import Path
import random
import tempfile
import time

import cv2
import numpy as np

from monetra.catalog import seed
from monetra.recognize import signature, similarity
from monetra.storage import Store


def perturb(img, mode: str):
    if mode == "clean":
        return img
    if mode == "dim":
        return np.clip(img.astype(np.float32) * 0.65 + 15, 0, 255).astype(np.uint8)
    if mode == "bright":
        return np.clip(img.astype(np.float32) * 1.25 + 25, 0, 255).astype(np.uint8)
    if mode == "blur":
        return cv2.GaussianBlur(img, (5, 5), 1.2)
    return img


def main(sample_size: int = 40):
    with tempfile.TemporaryDirectory() as tmp:
        store = Store(Path(tmp) / "eval.sqlite3")
        seed(store)
        refs = []
        for s in store.series():
            for v in store.variants(s["id"]):
                if not v.get("front"):
                    continue
                raw = base64.b64decode(v["front"].split(",", 1)[1])
                img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
                if img is None:
                    continue
                refs.append((v["id"], img, signature(img)))

        rng = random.Random(42)
        sample = rng.sample(refs, min(sample_size, len(refs)))
        print(f"Referans sayısı: {len(refs)} · Test örneği: {len(sample)}")
        for mode in ("clean", "dim", "bright", "blur"):
            t0 = time.perf_counter()
            top1 = 0
            top8 = 0
            for vid, img, _ in sample:
                q_sig = signature(perturb(img, mode))
                ranked = sorted(
                    ((similarity(ref_sig, q_sig), rid) for rid, _, ref_sig in refs),
                    reverse=True,
                )
                ids = [rid for _, rid in ranked[:8]]
                if ids and ids[0] == vid:
                    top1 += 1
                if vid in ids:
                    top8 += 1
            ms = (time.perf_counter() - t0) * 1000
            n = len(sample)
            print(
                f"  {mode:<8} Top-1: {top1:2d}/{n} ({100*top1/n:5.1f}%)  "
                f"Top-8: {top8:2d}/{n} ({100*top8/n:5.1f}%)  ({ms:.0f} ms)"
            )


if __name__ == "__main__":
    main()
