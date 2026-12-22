"""Central Asia and historic roubles. Dates apply only to documented designs."""

import json
from tempfile import TemporaryDirectory
from pathlib import Path
from .world import Pack

REGIONS = {
    "KZ": (
        "Kazakistan",
        "KZT",
        "Kazak tengesi",
        "₸",
        "National Bank of Kazakhstan",
        "",
    ),
    "UZ": ("Özbekistan", "UZS", "Özbek somu", "soʻm", "Central Bank of Uzbekistan", ""),
    "TM": (
        "Türkmenistan",
        "TMT",
        "Türkmen manatı",
        "m",
        "Central Bank of Turkmenistan",
        "",
    ),
    "KG": (
        "Kırgızistan",
        "KGS",
        "Kırgız somu",
        "сом",
        "National Bank of the Kyrgyz Republic",
        "",
    ),
    "TJ": (
        "Tacikistan",
        "TJS",
        "Tacik somonisi",
        "см",
        "National Bank of Tajikistan",
        "",
    ),
    "MN": ("Moğolistan", "MNT", "Moğol tugriki", "₮", "Bank of Mongolia", ""),
    "RU": ("Rusya", "RUB", "Rus rublesi", "₽", "Bank of Russia", "Bank of Russia"),
    "SU": ("Sovyetler Birliği", "SUR", "Sovyet rublesi", "руб", "Gosbank", ""),
    "AZ": ("Azerbaycan", "AZM", "Eski manat", "", "Azərbaycan Milli Bankı", ""),
}


def document():
    p = Pack(REGIONS)
    # Reuse the country and historical currency already installed by reforms().
    for key, ident in [("countries", "m-AZ"), ("currencies", "m-AZM")]:
        p.data[key] = [r for r in p.data[key] if r["id"] != ident]

    def group(
        region,
        key,
        title,
        url,
        start,
        end,
        values,
        *,
        status="unknown",
        coin=False,
        issuer=None,
        until=None,
    ):
        sid = p.group(region, key, title, url, start, end, coin=coin)
        if issuer:
            p.data["series"][-1]["issuer"] = issuer
        for value, facts in values:
            variant = facts.get("Baskı", "")
            label = f"{value} {REGIONS[region][1]}" + (
                " · " + variant if variant else ""
            )
            if "Alt birim" in facts:
                label = facts["Alt birim"]
            p.entry(
                sid,
                value,
                label,
                url,
                issued=facts.get("İhraç"),
                until=until,
                variant=variant,
                facts=facts,
                evidence=status,
            )

    group(
        "AZ",
        "old",
        "Eski manat · 1992–2006",
        "https://www.cbar.az/moneymarks/banknotes?category=3",
        1992,
        2006,
        [(n, {}) for n in [1, 5, 10, 50, 100, 250, 500, 10000, 50000]]
        + [(1000, {"Baskı": y}) for y in ("1993", "2001")],
        until="2006-12-31",
    )
    group(
        "KZ",
        "saka",
        "Saka stili",
        "https://nationalbank.kz/en/page/money-guide",
        2023,
        None,
        [
            (n, {"İhraç ayı": month})
            for n, month in [
                (5000, "2023-12"),
                (10000, "2024-06"),
                (2000, "2024-12"),
                (1000, "2025-03"),
                (500, "2025-12"),
            ]
        ],
        status="current",
    )
    uz = "https://cbu.uz/en/banknotes-coins/banknotes/"
    for start, end, rows in [
        (
            2001,
            2019,
            [(1000, 2001), (5000, 2013), (10000, 2017), (50000, 2017), (100000, 2019)],
        ),
        (
            2021,
            2022,
            [(n, 2021) for n in (2000, 5000, 10000, 20000, 50000, 100000)]
            + [(200000, 2022)],
        ),
    ]:
        group(
            "UZ",
            str(start),
            f"Som · {start}–{end}",
            uz,
            start,
            end,
            [(n, {"Baskı": str(year)}) for n, year in rows],
            status="current",
        )
    group(
        "TM",
        "2009",
        "Yeni manat · 2009",
        "https://www.banknote.news/files/archive-2009.php",
        2009,
        2009,
        [
            (n, {"Katalog": f"P.{i}"})
            for i, n in enumerate([1, 5, 10, 20, 50, 100, 500], 22)
        ],
    )
    kg = "https://www.nbkr.kg/printver.jsp?item=146&lang=ENG"
    som = [20, 50, 100, 200, 500, 1000, 5000]
    group(
        "KG",
        "4",
        "IV. seri · 2016 yenilemesi",
        kg,
        2017,
        2018,
        [(n, {"Baskı": "2016"}) for n in som],
        status="current",
    )
    group(
        "KG",
        "5",
        "V. seri · 2023",
        kg,
        2023,
        2024,
        [
            (n, {"İhraç": d, "Boyut": size + " mm"})
            for n, d, size in zip(
                som,
                ["2024-02-15"] * 3 + ["2023-05-10"] * 3 + ["2024-05-10"],
                ["120×58", "126×61", "132×63", "138×66", "144×68", "150×71", "156×73"],
            )
        ],
        status="current",
    )
    group(
        "TJ",
        "somoni",
        "Somoni · Banknot ölçüleri",
        "https://nbt.tj/en/banknotes_coins/banknotes.php",
        None,
        None,
        [
            (n, {"Boyut": size + " mm", "Malzeme": "Pamuk kâğıt"})
            for n, size in zip(
                [1, 3, 5, 10, 20, 50, 100, 200, 500],
                [
                    "141×65",
                    "141×65",
                    "144×65",
                    "147×65",
                    "150×65",
                    "153×65",
                    "156×65",
                    "159×68",
                    "162×71",
                ],
            )
        ],
    )
    group(
        "MN",
        "togrog",
        "Tugrik · Dolaşım banknotları",
        "https://www.mongolbank.mn/en/p/1416",
        1993,
        None,
        [
            (n, {"Boyut": size + " mm", "Kaynak yılı": str(y)})
            for n, y, size in [
                (1, 1993, "115×57"),
                (5, 2008, "120×59"),
                (10, 1993, "125×61"),
                (20, 1993, "130×64"),
                (50, 1993, "135×66"),
                (100, 1993, "140×68"),
                (500, 1993, "145×70"),
                (1000, 1993, "150×72"),
                (5000, 1994, "150×72"),
                (10000, 1995, "150×72"),
                (20000, 2006, "150×72"),
            ]
        ],
        status="current",
    )
    ru = "https://www.cbr.ru/Collection/Collection/File/8332/ar_1998_e.pdf#page=115"
    group(
        "RU",
        "1997",
        "1997 · İlk banknot grubu",
        ru,
        1997,
        1997,
        [(n, {}) for n in (5, 10, 50, 100, 500)],
    )
    group(
        "RU",
        "coins",
        "1997 · Kopek ve ruble",
        ru,
        1997,
        1997,
        [(f"0.{n:02}", {"Alt birim": f"{n} kopek"}) for n in (1, 5, 10, 50)]
        + [(n, {}) for n in (1, 2, 5)],
        coin=True,
    )
    su = "https://www.marxists.org/history/ussr/culture/soviet-life/full-issues/1961/sim_soviet-life_1961-03_3.pdf#page=2"
    for key, title, issuer, notes in [
        ("treasury", "Hazine kâğıtları", "SSCB Hazinesi", [1, 3, 5]),
        ("bank", "Devlet Bankası", "Gosbank", [10, 25, 50, 100]),
    ]:
        group(
            "SU",
            key,
            "1961 · " + title,
            su,
            1961,
            None,
            [(n, {"Seri": "1961"}) for n in notes],
            issuer=issuer,
            status="withdrawn",
        )
    return p.data


def install(store):
    if store.get_setting("eurasia1", ""):
        return
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "eurasia.json"
        path.write_text(json.dumps(document()), encoding="utf8")
        store.import_catalog(path)
    store.set_setting("eurasia1", "1")
