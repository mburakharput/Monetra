"""Local OCR and comparison against confirmed personal examples."""

import re
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageOps
from functools import lru_cache
from .images import MAX_PIXELS, MAX_BYTES


@lru_cache(maxsize=1)
def reader():
    from rapidocr_onnxruntime import RapidOCR

    return RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1)


def frame(path):
    if Path(path).stat().st_size > MAX_BYTES:
        raise ValueError("25 MB sınırı aşıldı.")
    with Image.open(path) as im:
        if im.width * im.height > MAX_PIXELS:
            raise ValueError("40 MP sınırı aşıldı.")
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((1400, 1400))
        img = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 40, 140)
    contours, _ = cv2.findContours(
        cv2.dilate(edges, np.ones((5, 5), np.uint8)),
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )
    for c in sorted(contours, key=cv2.contourArea, reverse=True)[:1]:
        if cv2.contourArea(c) < 0.22 * gray.size:
            break
        corners = cv2.approxPolyDP(c, 0.025 * cv2.arcLength(c, True), True).reshape(
            -1, 2
        )
        if len(corners) == 4 and cv2.isContourConvex(corners):
            sums = corners.sum(axis=1)
            diff = np.diff(corners, axis=1)
            pts = np.float32(
                corners[[sums.argmin(), diff.argmin(), sums.argmax(), diff.argmax()]]
            )
            if len(np.unique(pts, axis=0)) != 4:
                break
            w, h = [int(np.linalg.norm(pts[i] - pts[0])) for i in (1, 3)]
            if min(w, h) < 50:
                break
            matrix = cv2.getPerspectiveTransform(
                pts, np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
            )
            img = cv2.warpPerspective(img, matrix, (w, h))
    return img


def signature(img):
    return cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (48, 32)).astype(float)


def analyze(paths, store, folder):
    texts = []
    warnings = []
    signatures = []
    for p in paths:
        img = frame(p)
        if min(img.shape[:2]) < 160 or cv2.Laplacian(img, cv2.CV_64F).var() < 50:
            warnings.append("Bulanık veya düşük çözünürlüklü fotoğraf.")
        signatures.append(signature(img))
        try:
            result, _ = reader()(img)
            texts.append(" ".join(r[1] for r in result or []))
        except Exception:
            warnings.append("OCR kullanılamadı. Görsel benzerlik deneniyor.")
            texts.append("")
    text = " ".join(texts).casefold()
    numbers = set(re.findall(r"\b\d+\b", text))
    scores = {}
    for r in store.items():
        if not r["variant_id"]:
            continue
        for i, face in enumerate(("front_preview", "back_preview")[: len(paths)]):
            if not r[face]:
                continue
            f = (folder / r[face]).resolve()
            if not f.is_relative_to(folder.resolve()) or not f.is_file():
                continue
            ref = signature(frame(f))
            if ref.std() < 12 or signatures[i].std() < 12:
                continue
            corr = float(np.corrcoef(ref.ravel(), signatures[i].ravel())[0, 1])
            if corr > 0.72:
                scores.setdefault(r["variant_id"], {})[i] = max(
                    corr, scores.get(r["variant_id"], {}).get(i, 0)
                )
    candidates = []
    for s in store.series():
        for v in store.variants(s["id"]):
            hints = [
                v["currency"],
                v["country"],
                *{
                    "AZ": ["manat", "azərbaycan"],
                    "TR": ["lira", "türkiye"],
                    "EU": ["euro", "ευρω"],
                }.get(s["country_id"][2:], []),
            ]
            unit = any(h.casefold() in text for h in hints)
            number = v["denomination"] in numbers
            visual = scores.get(v["id"], {})
            if not (number or visual):
                continue
            score = min(
                100,
                30 * number + 30 * unit + round(40 * sum(visual.values()) / len(paths)),
            )
            candidates.append(dict(v, series=s["title"], score=score))
    if len(paths) == 2:
        if paths[0] == paths[1] or np.array_equal(*signatures):
            warnings.append("Aynı görsel iki kez seçildi.")
        elif not any(len(v) == 2 for v in scores.values()):
            warnings.append("İki yüzün aynı paraya ait olduğu doğrulanamadı.")
    return dict(
        text=" · ".join(texts)[:400],
        warnings=" ".join(warnings),
        candidates=sorted(candidates, key=lambda x: -x["score"])[:8],
    )
