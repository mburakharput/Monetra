"""Verified physical dimensions, metals, and reform periods for key catalog items."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

CHECKED = "2026-12-27"


def document():
    details = []

    # Turkish circulating coins (Darphane)
    tr_url = "https://www.darphane.gov.tr/madeni-paralar"
    tr_coins = [
        ("0_01", "16,50 mm", "2,20 g", "Bakır kaplı çelik"),
        ("0_05", "17,50 mm", "2,90 g", "Pirinç kaplı çelik"),
        ("0_1", "18,50 mm", "3,15 g", "Pirinç kaplı çelik"),
        ("0_25", "20,50 mm", "4,00 g", "Bakır-nikel kaplı çelik"),
        ("0_5", "23,85 mm", "6,80 g", "Bi-metalik (bakır-nikel / pirinç)"),
        ("1", "26,15 mm", "8,20 g", "Bi-metalik (bakır-nikel / pirinç)"),
    ]
    for code, diam, weight, metal in tr_coins:
        details.append(
            dict(
                variant_id=f"world-tr-coins-{code}",
                source_url=tr_url,
                fields={"Çap": diam, "Ağırlık": weight, "Alaşım": metal},
            )
        )

    # Swiss 9th series banknotes (SNB)
    ch_url = "https://www.snb.ch/en/the-snb/mandates-goals/cash/all-series/9th-series"
    for denom, size, color in [
        ("10", "123 × 70 mm", "Sarı"),
        ("20", "130 × 70 mm", "Kırmızı"),
        ("50", "137 × 70 mm", "Yeşil"),
        ("100", "144 × 70 mm", "Mavi"),
        ("200", "151 × 70 mm", "Kahverengi"),
        ("1000", "158 × 70 mm", "Mor"),
    ]:
        details.append(
            dict(
                variant_id=f"world-ch-s9-{denom}",
                source_url=ch_url,
                fields={"Ölçü": size, "Ana renk": color, "Malzeme": "Pamuk-polimer kompozit"},
            )
        )

    # UK circulating coins (Royal Mint)
    gb_url = "https://www.royalmint.com/discover/uk-coins/coin-design-and-specifications/"
    for code, diam, weight, metal in [
        ("0_01", "20,32 mm", "3,56 g", "Bakır kaplı çelik"),
        ("0_02", "25,91 mm", "7,12 g", "Bakır kaplı çelik"),
        ("0_05", "18,00 mm", "3,25 g", "Nikel kaplı çelik"),
        ("0_1", "24,50 mm", "6,50 g", "Nikel kaplı çelik"),
        ("0_2", "21,40 mm", "5,00 g", "Bakır-nikel"),
        ("0_5", "27,30 mm", "8,00 g", "Bakır-nikel"),
        ("1", "23,03 mm", "8,75 g", "Bi-metalik (12 köşeli)"),
        ("2", "28,40 mm", "12,00 g", "Bi-metalik"),
    ]:
        details.append(
            dict(
                variant_id=f"world-gb-coins-{code}",
                source_url=gb_url,
                fields={"Çap": diam, "Ağırlık": weight, "Alaşım": metal},
            )
        )

    # Swiss circulating coins (Swissmint)
    chc_url = "https://www.swissmint.ch/en/current-circulating-coins"
    for code, diam, weight, metal in [
        ("0_05", "17,15 mm", "1,80 g", "Bakır-alüminyum-nikel"),
        ("0_1", "19,15 mm", "3,00 g", "Bakır-nikel"),
        ("0_2", "21,05 mm", "4,00 g", "Bakır-nikel"),
        ("0_5", "18,20 mm", "2,20 g", "Bakır-nikel"),
        ("1", "23,20 mm", "4,40 g", "Bakır-nikel"),
        ("2", "27,40 mm", "8,80 g", "Bakır-nikel"),
        ("5", "31,45 mm", "13,20 g", "Bakır-nikel"),
    ]:
        details.append(
            dict(
                variant_id=f"world-ch-coins-{code}",
                source_url=chc_url,
                fields={"Çap": diam, "Ağırlık": weight, "Alaşım": metal},
            )
        )

    # Additional currency reform / active periods
    periods = [
        dict(
            id="period-GBP",
            country_id="m-GB",
            currency_id="m-GBP",
            start="1971-02-15",
            end=None,
            successor_id=None,
            factor=None,
            subunit="Penny",
            source_url="https://www.bankofengland.co.uk/banknotes",
            checked_on=CHECKED,
        ),
        dict(
            id="period-CHF",
            country_id="m-CH",
            currency_id="m-CHF",
            start="1850-05-07",
            end=None,
            successor_id=None,
            factor=None,
            subunit="Rappen / Centime",
            source_url=ch_url,
            checked_on=CHECKED,
        ),
        dict(
            id="period-PLN",
            country_id="m-PL",
            currency_id="m-PLN",
            start="1995-01-01",
            end=None,
            successor_id=None,
            factor=None,
            subunit="Grosz",
            source_url="https://nbp.pl/en/banknotes-and-coins/banknotes-of-the-nbp/",
            checked_on=CHECKED,
        ),
        dict(
            id="period-BRL",
            country_id="m-BR",
            currency_id="m-BRL",
            start="1994-07-01",
            end=None,
            successor_id=None,
            factor=None,
            subunit="Centavo",
            source_url="https://www.bcb.gov.br/en/notesandcoins",
            checked_on=CHECKED,
        ),
    ]

    return dict(schema=1, details=details, periods=periods)


def install(store):
    if store.get_setting("technical1", ""):
        return
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "technical.json"
        path.write_text(json.dumps(document()), encoding="utf8")
        store.import_catalog(path)
    store.set_setting("technical1", "1")
