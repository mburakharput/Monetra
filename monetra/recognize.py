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


COUNTRY_HINTS = {
    "AZ": ["manat", "azərbaycan", "azerbaycan"],
    "TR": ["lira", "türkiye", "turkiye", "kuruş", "kurus", "tcmb"],
    "EU": ["euro", "ευρω", "евро", "ecb"],
    "GB": ["sterling", "bank of england", "pounds", "pound"],
    "AU": ["australia", "reserve bank of australia", "aud"],
    "US": ["united states", "federal reserve", "america", "dollar", "usd"],
    "CA": ["canada", "canadian", "banque du canada", "cad"],
    "JP": ["日本", "円", "yen", "japan", "jpy"],
    "RU": ["российск", "рубль", "рублей", "копеек", "ruble", "rub"],
    "SU": ["ссср", "государственный банк", "казначейский билет", "ussr", "sur"],
    "KZ": ["қазақстан", "теңге", "tenge", "kzt"],
    "UZ": ["o'zbekiston", "so'm", "som", "uzs"],
    "KG": ["кыргызстан", "сом", "kgs"],
    "TJ": ["тоҷикистон", "сомонӣ", "somoni", "tjs"],
    "TM": ["türkmenistan", "manat", "tmt"],
    "GE": ["საქართველო", "ლარი", "lari", "gel"],
    "AM": ["հայաստան", "դրամ", "dram", "amd"],
    "IR": ["ایران", "ریال", "rial", "irr"],
    "IQ": ["العراق", "دينار", "dinar", "iqd"],
    "SY": ["سوريا", "ليرة", "syria", "syp"],
    "BG": ["българ", "лева", "лев", "bgn"],
    "GR": ["ελλαδ", "δραχμ", "drachma", "grd"],
    "AL": ["shqipëri", "lek", "lekë", "all"],
    "BA": ["bosn", "konvertibiln", "marka", "bam"],
    "RS": ["србиј", "srbij", "динар", "dinar", "rsd"],
    "MK": ["македониј", "денар", "denar", "mkd"],
    "HR": ["hrvatsk", "kuna", "hrk"],
    "SI": ["slovenij", "tolar", "sit"],
    "RO": ["români", "romani", "lei", "leu", "ron"],
    "MD": ["moldov", "lei", "leu", "mdl"],
    "HU": ["magyar", "forint", "huf"],
    "MN": ["монгол", "төгрөг", "togrog", "tugrik", "mnt"],
    "YU": ["југослав", "jugoslav", "динар", "dinar", "yur", "yuo"],
    "CH": ["schweiz", "suisse", "svizzera", "franken", "francs", "chf"],
    "NO": ["norges bank", "kroner", "krone", "nok"],
    "SE": ["sveriges riksbank", "kronor", "krona", "sek"],
    "DK": ["danmarks nationalbank", "kroner", "krone", "dkk"],
    "PL": ["narodowy bank polski", "złotych", "złoty", "zloty", "pln"],
    "CZ": ["česká národní banka", "korun", "czk"],
    "UA": ["україни", "гривень", "гривня", "uah"],
    "CN": ["中国人民银行", "yuan", "renminbi", "cny"],
    "KR": ["한국은행", "won", "krw"],
    "IN": ["reserve bank of india", "rupees", "rupee", "inr"],
    "EG": ["central bank of egypt", "pounds", "جنيه", "egp"],
    "SA": ["saudi", "riyal", "ريال", "sar"],
    "BR": ["banco central do brasil", "reais", "real", "brl"],
    "MX": ["banco de méxico", "pesos", "peso", "mxn"],
    "AR": ["república argentina", "pesos", "peso", "ars"],
    "TH": ["bank of thailand", "baht", "บาท", "thb"],
    "ID": ["bank indonesia", "rupiah", "idr"],
    "MY": ["bank negara malaysia", "ringgit", "myr"],
    "SG": ["singapore", "sgd"],
    "NZ": ["new zealand", "nzd"],
    "PK": ["state bank of pakistan", "rupees", "pkr"],
    "ZA": ["south african reserve bank", "rand", "zar"],
    "MA": ["bank al-maghrib", "dirhams", "درهم", "mad"],
    "NG": ["central bank of nigeria", "naira", "ngn"],
    "AE": ["united arab emirates", "dirhams", "aed"],
    "QA": ["qatar central bank", "riyals", "qar"],
    "JO": ["central bank of jordan", "dinars", "jod"],
}


def signature(img):
    return cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (48, 32)).astype(float)


def edge_signature(gray):
    gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    return cv2.magnitude(gx, gy)


def similarity(ref, query):
    """Blend intensity correlation and edge correlation for better lighting tolerance."""
    if min(ref.std(), query.std()) < 12:
        return 0.0
    intensity = float(np.corrcoef(ref.ravel(), query.ravel())[0, 1])
    if not np.isfinite(intensity):
        intensity = 0.0
    ref_edge = edge_signature(ref)
    query_edge = edge_signature(query)
    if min(ref_edge.std(), query_edge.std()) < 1e-6:
        return intensity
    edge = float(np.corrcoef(ref_edge.ravel(), query_edge.ravel())[0, 1])
    if not np.isfinite(edge):
        return intensity
    return 0.6 * intensity + 0.4 * edge


def numbers_in(text):
    """Preserve grouped denominations, avoid turning 20.000.000 into 20."""
    from decimal import Decimal

    text = text.replace("円", " 円")
    values = set()
    for token in re.findall(
        r"(?<!\w)(?:\d{1,3}(?:[., \u00a0]\d{3})+(?!\d)|\d+(?:[,.]\d{1,2})?)(?!\w)", text
    ):
        if re.search(r"[., \u00a0]\d{3}$", token):
            token = re.sub(r"\D", "", token)
        if len(token) <= 20:
            values.add(format(Decimal(token.replace(",", ".")).normalize(), "f"))
    if re.search(r"\b50\s*kuru[şs]\b", text):
        values.discard("50")
        values.add("0.5")
    return values


@lru_cache(maxsize=1)
def classifier():
    from .classifier import CurrencyClassifier

    return CurrencyClassifier()


def analyze(paths, store, folder):
    texts = []
    warnings = []
    signatures = []
    shapes = []
    clf_scores: dict[str, float] = {}
    clf = classifier()
    for p in paths:
        img = frame(p)
        if min(img.shape[:2]) < 160 or cv2.Laplacian(img, cv2.CV_64F).var() < 50:
            warnings.append("Bulanık veya düşük çözünürlüklü fotoğraf.")
        signatures.append(signature(img))
        if clf.backend:
            for vid, prob in clf.predict(img, top_k=8):
                if prob > 0.35:
                    clf_scores[vid] = max(clf_scores.get(vid, 0.0), prob)
        h, w = img.shape[:2]
        if max(h, w) / min(h, w) > 1.65:
            shapes.append("banknote")
        else:
            edges = cv2.Canny(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 45, 130)
            contours, _ = cv2.findContours(
                edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            for c in contours:
                perimeter = cv2.arcLength(c, True)
                area = cv2.contourArea(c)
                if (
                    perimeter
                    and area > 0.22 * w * h
                    and 4 * np.pi * area / perimeter**2 > 0.76
                ):
                    shapes.append("coin")
                    break
        try:
            result, _ = reader()(img)
            texts.append(" ".join(r[1] for r in result or []))
        except Exception:
            warnings.append("OCR kullanılamadı. Görsel benzerlik deneniyor.")
            texts.append("")
    text = " ".join(texts).casefold()
    numbers = numbers_in(text)
    from datetime import date

    years = sorted(
        n for n in numbers if len(n) == 4 and 1500 <= int(n) <= date.today().year
    )
    shape = shapes[0] if len(set(shapes)) == 1 else ""
    if len(set(shapes)) > 1:
        warnings.append("Yüzlerin şekilleri uyumsuz.")
    if years:
        warnings.append("Okunan tarih basım yılı olmayabilir.")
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
            corr = similarity(ref, signatures[i])
            if corr > 0.70:
                scores.setdefault(r["variant_id"], {})[i] = max(
                    corr, scores.get(r["variant_id"], {}).get(i, 0)
                )
    candidates = []
    for s in store.series():
        for v in store.variants(s["id"]):
            import base64

            for index, face in enumerate(("front", "back")[: len(paths)]):
                if not v.get(face):
                    continue
                binary = base64.b64decode(v[face].split(",", 1)[1])
                image = cv2.imdecode(np.frombuffer(binary, np.uint8), cv2.IMREAD_COLOR)
                if image is None:
                    continue
                ref = signature(image)
                corr = similarity(ref, signatures[index])
                if corr > 0.70:
                    score_map = scores.setdefault(v["id"], {})
                    score_map[index] = max(score_map.get(index, 0), corr)
            hints = [
                v["currency"],
                v["country"],
                *COUNTRY_HINTS.get(s["country_id"][2:], []),
            ]
            unit = any(h.casefold() in text for h in hints)
            number = v["denomination"] in numbers
            visual = scores.get(v["id"], {})
            if (
                v.get("code") in ("EUR", "USD", "CAD")
                and v["kind"] == "coin"
                and "cent" in text
            ):
                from decimal import Decimal

                number = (
                    str(int(Decimal(v["denomination"]) * 100)) in numbers
                    and Decimal(v["denomination"]) < 1
                )
            if not (number or visual or v["id"] in clf_scores):
                continue
            score = min(
                100,
                30 * number
                + 25 * unit
                + 10 * (v["kind"] == shape)
                + round(35 * sum(visual.values()) / len(paths))
                + round(15 * clf_scores.get(v["id"], 0.0)),
            )
            if years and v.get("issue_date") and v["issue_date"][:4] in years:
                score = min(100, score + 5)
            candidates.append(dict(v, series=s["title"], score=score))
    candidates.sort(key=lambda x: -x["score"])
    if len(candidates) > 1 and candidates[0]["score"] == candidates[1]["score"]:
        warnings.append(
            "Birden fazla aday aynı puanda. Emisyon ve tertibi Atlas’tan kontrol edin."
        )
    if len(paths) == 2:
        if paths[0] == paths[1] or np.array_equal(*signatures):
            warnings.append("Aynı görsel iki kez seçildi.")
        elif not any(len(v) == 2 for v in scores.values()):
            warnings.append("İki yüzün aynı paraya ait olduğu doğrulanamadı.")
    return dict(
        text=" · ".join(texts)[:400],
        years=years,
        shape=shape,
        warnings=" ".join(warnings),
        candidates=candidates[:8],
    )
