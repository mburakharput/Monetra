"""Versioned, checksum-verified currency classifier (ONNX Runtime or prototype NPZ)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import cv2
import numpy as np

DEFAULT_MODEL_DIR = Path(__file__).parent / "assets" / "models"


def extract_features(img_bgr: np.ndarray) -> np.ndarray:
    """Compact lighting-tolerant descriptor: normalized gray + Sobel edges + HSV histogram."""
    gray = cv2.resize(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY), (48, 32)).astype(np.float32)
    gray_std = float(gray.std())
    if gray_std > 1e-6:
        gray = (gray - float(gray.mean())) / gray_std
    else:
        gray = np.zeros_like(gray)

    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    edge = cv2.magnitude(gx, gy)
    edge_norm = float(np.linalg.norm(edge))
    if edge_norm > 1e-6:
        edge = edge / edge_norm

    hsv = cv2.cvtColor(cv2.resize(img_bgr, (96, 64)), cv2.COLOR_BGR2HSV)
    hist_h = cv2.calcHist([hsv], [0], None, [18], [0, 180]).ravel().astype(np.float32)
    hist_s = cv2.calcHist([hsv], [1], None, [8], [0, 256]).ravel().astype(np.float32)
    for h in (hist_h, hist_s):
        s = float(h.sum())
        if s > 1e-6:
            h /= s

    vec = np.concatenate([gray.ravel() * 0.45, edge.ravel() * 0.45, hist_h * 0.06, hist_s * 0.04])
    norm = float(np.linalg.norm(vec))
    return vec / norm if norm > 1e-6 else vec


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


class CurrencyClassifier:
    """Safe loader for versioned custom currency models with SHA-256 verification."""

    def __init__(self, model_dir: Path | str | None = None):
        self.model_dir = Path(model_dir) if model_dir is not None else DEFAULT_MODEL_DIR
        self.manifest: dict[str, Any] | None = None
        self.labels: list[str] = []
        self.backend: str | None = None
        self._prototypes: np.ndarray | None = None
        self._session: Any = None
        self._input_name: str = ""
        self._input_size: tuple[int, int] = (224, 224)
        self._error: str = ""
        self._load()

    def _load(self) -> None:
        manifest_path = self.model_dir / "model_manifest.json"
        if not manifest_path.is_file():
            return
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf8"))
            if manifest.get("schema") != 1:
                raise ValueError("Desteklenmeyen model manifest şeması.")
            model_file = self.model_dir / manifest["file"]
            labels_file = self.model_dir / manifest.get("labels", "labels.json")
            if not model_file.is_file() or not labels_file.is_file():
                raise ValueError("Model veya etiket dosyası eksik.")
            expected = str(manifest.get("sha256", "")).lower()
            actual = sha256_file(model_file).lower()
            if not expected or actual != expected:
                raise ValueError("Model SHA-256 doğrulaması başarısız.")
            labels = json.loads(labels_file.read_text(encoding="utf8"))
            if not isinstance(labels, list) or not labels:
                raise ValueError("Etiket listesi boş veya geçersiz.")
            kind = manifest.get("backend", "prototypes")
            if kind == "onnx":
                import onnxruntime as ort

                sess = ort.InferenceSession(str(model_file), providers=["CPUExecutionProvider"])
                self._session = sess
                self._input_name = sess.get_inputs()[0].name
                size = manifest.get("input_size", [224, 224])
                self._input_size = (int(size[0]), int(size[1]))
            elif kind == "prototypes":
                data = np.load(model_file)
                matrix = data["embeddings"].astype(np.float32)
                if matrix.shape[0] != len(labels):
                    raise ValueError("Embedding sayısı etiket sayısıyla uyuşmuyor.")
                self._prototypes = matrix
            else:
                raise ValueError(f"Desteklenmeyen model türü: {kind}")
            self.manifest = manifest
            self.labels = [str(x) for x in labels]
            self.backend = kind
        except Exception as exc:
            self._error = str(exc)
            self.manifest = None
            self.labels = []
            self.backend = None
            self._prototypes = None
            self._session = None

    def status(self) -> dict[str, Any]:
        return {
            "installed": self.backend is not None,
            "backend": self.backend or "",
            "version": (self.manifest or {}).get("version", ""),
            "classes": len(self.labels),
            "sha256": (self.manifest or {}).get("sha256", ""),
            "error": self._error,
        }

    def predict(self, img_bgr: np.ndarray, top_k: int = 8) -> list[tuple[str, float]]:
        if not self.backend or img_bgr is None or img_bgr.size == 0:
            return []
        if self.backend == "prototypes" and self._prototypes is not None:
            vec = extract_features(img_bgr)
            if vec.shape[0] != self._prototypes.shape[1]:
                return []
            scores = self._prototypes @ vec
            order = np.argsort(-scores)[:top_k]
            return [(self.labels[int(i)], float(scores[int(i)])) for i in order]
        if self.backend == "onnx" and self._session is not None:
            w, h = self._input_size
            resized = cv2.resize(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB), (w, h)).astype(np.float32) / 255.0
            tensor = np.transpose(resized, (2, 0, 1))[None, ...]
            logits = np.asarray(self._session.run(None, {self._input_name: tensor})[0]).ravel()
            shifted = logits - logits.max()
            probs = np.exp(shifted) / np.exp(shifted).sum()
            order = np.argsort(-probs)[:top_k]
            return [(self.labels[int(i)], float(probs[int(i)])) for i in order]
        return []
