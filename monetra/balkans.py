"""Balkan selections and shared euro lookup."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from .world import Pack

EURO_USERS = {
    "Karadağ": "ME",
    "Kosova": "XK",
    "Hırvatistan": "HR",
    "Slovenya": "SI",
    "Yunanistan": "GR",
    "Bulgaristan": "BG",
}
EURO_SOURCE = (
    "https://economy-finance.ec.europa.eu/euro/use-euro/euro-outside-euro-area_en"
)


def shared_users(row):
    return (
        list(EURO_USERS)
        if row["country"] == "Euro Bölgesi" and row["kind"] == "banknote"
        else []
    )


REGIONS = {
    "AL": ("Arnavutluk", "ALL", "Arnavut leki", "L", "Bank of Albania", ""),
    "BA": (
        "Bosna-Hersek",
        "BAM",
        "Konvertibl mark",
        "KM",
        "Central Bank of Bosnia and Herzegovina",
        "",
    ),
    "RS": (
        "Sırbistan",
        "RSD",
        "Sırp dinarı",
        "дин",
        "Narodna banka Srbije",
        "Narodna banka Srbije",
    ),
    "MK": ("Kuzey Makedonya", "MKD", "Makedon denarı", "ден", "Narodna banka", ""),
    "HR": ("Hırvatistan", "HRK", "Hırvat kunası", "kn", "Hrvatska narodna banka", ""),
    "SI": ("Slovenya", "SIT", "Sloven toları", "SIT", "Banka Slovenije", ""),
    "RO": ("Romanya", "RON", "Rumen leyi", "lei", "Banca Națională a României", ""),
    "MD": ("Moldova", "MDL", "Moldova leyi", "lei", "Banca Națională a Moldovei", ""),
    "HU": ("Macaristan", "HUF", "Macar forinti", "Ft", "Magyar Nemzeti Bank", ""),
    "YU": (
        "Yugoslavya",
        "YUR",
        "Reform dinarı",
        "дин",
        "Narodna banka Jugoslavije",
        "",
    ),
}


def document():
    p = Pack(REGIONS)

    def add(
        region,
        key,
        title,
        url,
        values,
        *,
        status="current",
        until=None,
        start=None,
        coin=False,
        details=None,
    ):
        sid = p.group(region, key, title, url, start, coin=coin)
        for i, value in enumerate(values):
            facts = details[i] if details else {}
            year = facts.get("Baskı", "")
            label = f"{value} {REGIONS[region][1]}" + (" · " + year if year else "")
            p.entry(
                sid,
                value,
                label,
                url,
                until=until,
                evidence=status,
                variant=year,
                facts=facts,
            )

    add(
        "AL",
        "lek",
        "Lek · Yeni seri",
        "https://www.bankofalbania.org/Currency/Banknotes_in_circulation",
        [200, 500, 1000, 2000, 5000, 10000],
    )
    add(
        "BA",
        "km",
        "Konvertibl mark · Dolaşım kupürleri",
        "https://www.cbbh.ba/Content/Read/19?title=KMBanknotes",
        [10, 20, 50, 100, 200],
    )
    add(
        "RS",
        "dinar",
        "Dinar · Banknotlar",
        "https://www.nbs.rs/en/novac-i-placanja/novcanice",
        [10, 20, 50, 100, 200, 500, 1000, 2000, 5000],
    )
    add(
        "RS",
        "coins",
        "Dinar · Madeni paralar",
        "https://www.nbs.rs/en/novac-i-placanja/kovanice/index.html",
        [1, 2, 5, 10, 20],
        coin=True,
    )
    add(
        "MK",
        "polymer",
        "Denar · 2018 polimer",
        "https://www.nbrm.mk/content/Annual%20Report%202018%20NBRM.pdf#page=65",
        [10, 50],
        start=2018,
        status="unknown",
        details=[{"Malzeme": "Polimer"}] * 2,
    )
    hr = [
        (5, 2001),
        (10, 2001),
        (10, 2004),
        (10, 2012),
        (20, 2001),
        (20, 2012),
        (20, 2014),
        (50, 2002),
        (50, 2012),
        (100, 2002),
        (100, 2012),
        (200, 2002),
        (200, 2012),
        (500, 1993),
        (1000, 1993),
    ]
    add(
        "HR",
        "kuna",
        "Kuna · Euro öncesi baskılar",
        "https://www.ecb.europa.eu/euro/exchange/hr/html/index.en.html",
        [v for v, _ in hr],
        start=1993,
        until="2023-01-14",
        details=[{"Baskı": str(y)} for _, y in hr],
    )
    add(
        "SI",
        "tolar",
        "Tolar · Euro öncesi kupürler",
        "https://www.ecb.europa.eu/euro/exchange/sl/html/index.en.html",
        [10, 20, 50, 100, 200, 500, 1000, 5000, 10000],
        until="2007-01-14",
    )
    add(
        "RO",
        "leu",
        "Ley · Portreler",
        "https://www.bnr.ro/829-elemente-de-siguranta",
        [1, 5, 10, 20, 50, 100, 200, 500],
        details=[
            {"Portre": x}
            for x in [
                "Nicolae Iorga",
                "George Enescu",
                "Nicolae Grigorescu",
                "Ecaterina Teodoroiu",
                "Aurel Vlaicu",
                "Ion Luca Caragiale",
                "Lucian Blaga",
                "Mihai Eminescu",
            ]
        ],
    )
    add(
        "MD",
        "leu",
        "Ley · Banknot seçkisi",
        "https://www.bnm.md/files/BROSURA.pdf",
        [1, 5, 10, 20, 50, 100, 200, 500, 1000],
        status="unknown",
    )
    add(
        "HU",
        "forint",
        "Forint · Yenilenmiş seri",
        "https://www.mnb.hu/en/banknotes-and-coins/banknotes",
        [500, 1000, 2000, 5000, 10000, 20000],
        details=[{"Boyut": "154 × 70 mm", "Malzeme": "Pamuk kâğıt"}] * 6,
    )
    url = "https://www.allnumis.com/banknotes-catalog/yugoslavia/issue-1993"
    add(
        "YU",
        "reform",
        "1993 · Ekim öncesi yüksek kupürler",
        url,
        [
            100000,
            500000,
            1000000,
            5000000,
            10000000,
            50000000,
            100000000,
            500000000,
            1000000000,
        ],
        start=1993,
        status="withdrawn",
        details=[{"Katalog": f"P.{i}"} for i in range(118, 127)],
    )
    p.data["variants"][-2]["source_url"] = "https://en.numista.com/209514"
    p.data["currencies"].append(
        dict(id="m-YUO", code="YUO", name="Ekim dinarı", symbol="дин")
    )
    sid = p.group(
        "YU",
        "october",
        "1993 · Ekim dinarı · Yüksek kupürler",
        "https://en.numista.com/203659",
        1993,
        1993,
    )
    p.data["series"][-1]["currency_id"] = "m-YUO"
    for n, ref in [
        (50000000, 203688),
        (500000000, 205305),
        (5000000000, 203684),
        (50000000000, 203671),
        (500000000000, 203659),
    ]:
        p.entry(
            sid,
            n,
            f"{n:,} YUO".replace(",", "."),
            f"https://en.numista.com/{ref}",
            evidence="withdrawn",
            facts={"Dönem": "Ekim 1993 reformu sonrası"},
        )
    return p.data


def install(store):
    if store.get_setting("balkans1", ""):
        return
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "balkans.json"
        path.write_text(json.dumps(document()), encoding="utf8")
        store.import_catalog(path)
    store.set_setting("balkans1", "1")
