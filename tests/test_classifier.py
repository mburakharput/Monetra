import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from monetra.classifier import CurrencyClassifier, extract_features, sha256_file


class ClassifierTests(unittest.TestCase):
    def test_missing_model_is_safe(self):
        with TemporaryDirectory() as tmp:
            clf = CurrencyClassifier(Path(tmp) / "none")
            st = clf.status()
            self.assertFalse(st["installed"])
            self.assertEqual(clf.predict(np.zeros((64, 64, 3), dtype=np.uint8)), [])

    def test_prototype_model_and_tamper_rejection(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            img_a = np.zeros((64, 96, 3), dtype=np.uint8)
            img_a[:, :48] = (20, 180, 40)
            img_b = np.zeros((64, 96, 3), dtype=np.uint8)
            img_b[:, 48:] = (220, 40, 20)
            emb = np.stack([extract_features(img_a), extract_features(img_b)], axis=0)
            emb_path = root / "prototypes.npz"
            np.savez_compressed(emb_path, embeddings=emb)
            (root / "labels.json").write_text(json.dumps(["note-a", "note-b"]), encoding="utf8")
            manifest = {
                "schema": 1,
                "version": "1.0.0",
                "backend": "prototypes",
                "file": "prototypes.npz",
                "labels": "labels.json",
                "sha256": sha256_file(emb_path),
            }
            (root / "model_manifest.json").write_text(json.dumps(manifest), encoding="utf8")

            clf = CurrencyClassifier(root)
            self.assertTrue(clf.status()["installed"])
            preds = clf.predict(img_a, top_k=2)
            self.assertEqual(preds[0][0], "note-a")
            self.assertGreater(preds[0][1], 0.99)

            # Tamper manifest checksum -> safely refused
            manifest["sha256"] = "0" * 64
            (root / "model_manifest.json").write_text(json.dumps(manifest), encoding="utf8")
            bad = CurrencyClassifier(root)
            self.assertFalse(bad.status()["installed"])
            self.assertIn("SHA-256", bad.status()["error"])
