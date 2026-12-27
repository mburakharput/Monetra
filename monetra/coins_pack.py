"""Circulating coin expansion pack (3 series, 21 coins: TR, GB, CH)."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

COINS_DOC = [
    (
        "world-tr-coins",
        "m-TR",
        "m-TRY",
        "Güncel madeni paralar",
        "Darphane ve Damga Matbaası",
        2009,
        "https://www.darphane.gov.tr/madeni-paralar",
        [
            ("0.01", "1 kuruş"),
            ("0.05", "5 kuruş"),
            ("0.1", "10 kuruş"),
            ("0.25", "25 kuruş"),
            ("0.5", "50 kuruş"),
            ("1", "1 Türk lirası"),
        ],
    ),
    (
        "world-gb-coins",
        "m-GB",
        "m-GBP",
        "Güncel madeni paralar",
        "The Royal Mint",
        1971,
        "https://www.royalmint.com/discover/uk-coins/coin-design-and-specifications/",
        [
            ("0.01", "1 penny"),
            ("0.02", "2 pence"),
            ("0.05", "5 pence"),
            ("0.1", "10 pence"),
            ("0.2", "20 pence"),
            ("0.5", "50 pence"),
            ("1", "1 pound"),
            ("2", "2 pounds"),
        ],
    ),
    (
        "world-ch-coins",
        "m-CH",
        "m-CHF",
        "Güncel madeni paralar",
        "Swissmint",
        None,
        "https://www.swissmint.ch/en/current-circulating-coins",
        [
            ("0.05", "5 Rappen"),
            ("0.1", "10 Rappen"),
            ("0.2", "20 Rappen"),
            ("0.5", "½ Frank"),
            ("1", "1 Frank"),
            ("2", "2 Franken"),
            ("5", "5 Franken"),
        ],
    ),
]


def document():
    doc = {"schema": 1, "countries": [], "currencies": [], "series": [], "variants": []}
    checked = "2026-12-27"
    for sid, cid, uid, title, issuer, start, url, items in COINS_DOC:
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
    if store.get_setting("coins1", ""):
        return
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "coins.json"
        path.write_text(json.dumps(document()), encoding="utf8")
        store.import_catalog(path)
    store.set_setting("coins1", "1")
