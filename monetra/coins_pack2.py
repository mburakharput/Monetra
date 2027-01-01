"""Circulating coin expansion pack 2 (4 series, 16 coins: CN, KR, SE, BR)."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

COINS2_DOC = [
    (
        "world-cn-coins",
        "m-CN",
        "m-CNY",
        "Güncel madeni paralar",
        "People's Bank of China",
        2019,
        "https://www.pbc.gov.cn/en/3688006/index.html",
        [
            ("0.1", "1 jiao"),
            ("0.5", "5 jiao"),
            ("1", "1 yuan"),
        ],
    ),
    (
        "world-kr-coins",
        "m-KR",
        "m-KRW",
        "Güncel madeni paralar",
        "Bank of Korea",
        1983,
        "https://www.bok.or.kr/eng/main/contents.do?menuNo=400049",
        [
            ("10", "10 won"),
            ("50", "50 won"),
            ("100", "100 won"),
            ("500", "500 won"),
        ],
    ),
    (
        "world-se-coins",
        "m-SE",
        "m-SEK",
        "Güncel madeni paralar",
        "Sveriges Riksbank",
        2016,
        "https://www.riksbank.se/en-gb/payments--cash/notes--coins/coins/valid-coins/",
        [
            ("1", "1 krona"),
            ("2", "2 kronor"),
            ("5", "5 kronor"),
            ("10", "10 kronor"),
        ],
    ),
    (
        "world-br-coins",
        "m-BR",
        "m-BRL",
        "Güncel madeni paralar · 2. aile",
        "Banco Central do Brasil",
        1998,
        "https://www.bcb.gov.br/en/notesandcoins",
        [
            ("0.05", "5 centavos"),
            ("0.1", "10 centavos"),
            ("0.25", "25 centavos"),
            ("0.5", "50 centavos"),
            ("1", "1 real"),
        ],
    ),
]


def document():
    doc = {"schema": 1, "countries": [], "currencies": [], "series": [], "variants": []}
    checked = "2027-01-01"
    for sid, cid, uid, title, issuer, start, url, items in COINS2_DOC:
        doc["series"].append(
            dict(
                id=sid,
                country_id=cid,
                currency_id=uid,
                title=title,
                kind="coin",
                issuer=issuer,
                start_year=start,
                end_year=None,
                source_url=url,
                checked_on=checked,
                coverage="partial",
                description="Kupür bazlı dolaşım madeni para seçkisi. Yıllık ve hatıra baskılar ayrı izlenir.",
            )
        )
        for denom, label in items:
            vid = f"{sid}-{denom.replace('.', '_')}"
            doc["variants"].append(
                dict(
                    id=vid,
                    series_id=sid,
                    denomination=denom,
                    title=label,
                    issue_date=None,
                    legal_from=None,
                    legal_until=None,
                    exchange_until=None,
                    status_evidence="current",
                    source_url=url,
                    checked_on=checked,
                    description="",
                    catalog_number=None,
                )
            )
    return doc


def install(store):
    if store.get_setting("coins2", ""):
        return
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "coins2.json"
        path.write_text(json.dumps(document()), encoding="utf8")
        store.import_catalog(path)
    store.set_setting("coins2", "1")
