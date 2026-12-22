"""User-triggered, bounded reads. No personal inventory is sent."""

from datetime import date
from decimal import Decimal
import json
import os
import re
import httpx
from defusedxml.ElementTree import fromstring

ECB = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml"
NUMISTA = "https://api.numista.com/v3/types"


def fetch(url, params=None, headers=None):
    try:
        with httpx.stream(
            "GET",
            url,
            params=params,
            headers=headers,
            timeout=12,
            follow_redirects=False,
        ) as response:
            if response.status_code in (401, 403):
                raise ValueError(
                    "Sağlayıcı erişimi reddetti. Anahtar ve izinleri kontrol edin."
                )
            if response.status_code == 429:
                raise ValueError("Sorgu kotası doldu. Daha sonra deneyin.")
            response.raise_for_status()
            data = bytearray()
            for part in response.iter_bytes(65536):
                if len(data) + len(part) > 2000000:
                    raise ValueError("Sağlayıcı yanıtı boyut sınırını aşıyor.")
                data.extend(part)
            return bytes(data)
    except httpx.HTTPError:
        raise ValueError(
            "Sağlayıcıya bağlanılamadı. Kayıtlı veriler korundu."
        ) from None


def ecb_rates(payload):
    root = fromstring(payload, forbid_dtd=True)
    days = [
        node
        for node in root.iter()
        if node.tag.split("}")[-1] == "Cube" and "time" in node.attrib
    ]
    if len(days) != 1:
        raise ValueError("Tek günlük ECB verisi bekleniyor.")
    day = date.fromisoformat(days[0].attrib["time"])
    if day > date.today():
        raise ValueError("Gelecek tarihli kur reddedildi.")
    rates = {"EUR": Decimal(1)}
    for row in days[0]:
        code = row.get("currency", "")
        value = row.get("rate", "")
        if (
            not re.fullmatch("[A-Z]{3}", code)
            or code in rates
            or not re.fullmatch(r"[0-9]{1,10}(?:\.[0-9]{1,10})?", value)
            or Decimal(value) <= 0
        ):
            raise ValueError("Geçersiz veya yinelenen ECB kuru.")
        rates[code] = Decimal(value)
    if "TRY" not in rates or len(rates) < 3:
        raise ValueError("Eksik ECB verisi.")
    values = {
        c: format(rates["TRY"] / amount, ".8f")
        for c, amount in rates.items()
        if c != "TRY"
    }
    if any(Decimal(n) <= 0 for n in values.values()):
        raise ValueError("Hassasiyet sınırı aşıldı.")
    return day.isoformat(), values


def update_rates(store):
    day, values = ecb_rates(fetch(ECB))
    with store.connect() as db:
        db.executemany(
            "INSERT INTO rate VALUES(?,?,?,?) ON CONFLICT(code,dated) DO UPDATE SET amount=excluded.amount WHERE rate.source=excluded.source",
            [(c, day, v, ECB) for c, v in values.items()],
        )
        count = db.total_changes
    return {
        "message": f"{day} · {count} ECB kuru işlendi. Aynı tarihli manuel girişler korundu."
    }


def search_types(query, category, page=1):
    key = os.environ.get("NUMISTA_API_KEY", "").strip()
    if not key:
        raise ValueError(
            "Çevrimiçi arama için NUMISTA_API_KEY gerekli. Yerel Atlas kullanılabilir."
        )
    if not key.isascii() or not key.isprintable():
        raise ValueError("Numista anahtarı geçersiz.")
    if (
        category not in ("banknote", "coin")
        or not 1 <= page <= 1000
        or not 1 <= len(query.strip()) <= 120
    ):
        raise ValueError("Arama alanlarını kontrol edin.")
    data = json.loads(
        fetch(
            NUMISTA,
            {
                "q": query.strip(),
                "category": category,
                "page": page,
                "count": 20,
                "lang": "en",
            },
            {"Numista-API-Key": key},
        )
    )
    if not isinstance(data, dict) or not isinstance(data.get("types"), list):
        raise ValueError("Numista yanıt biçimi tanınmadı.")
    rows = []
    for entry in data["types"][:20]:
        ident = int(entry["id"])
        if ident <= 0:
            raise ValueError("Geçersiz Numista numarası.")
        issuer = entry.get("issuer") or {}
        years = " – ".join(
            dict.fromkeys(
                str(entry[k]) for k in ("min_year", "max_year") if entry.get(k)
            )
        )
        rows.append(
            dict(
                id=ident,
                title=str(entry.get("title") or f"N° {ident}")[:200],
                issuer=str(
                    issuer.get("name", "") if isinstance(issuer, dict) else issuer
                )[:100],
                years=years,
                url=f"https://en.numista.com/{ident}",
            )
        )
    return dict(
        rows=rows,
        page=page,
        total=int(data.get("count", len(rows))),
        query=query,
        category=category,
    )
