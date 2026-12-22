"""Dated reference facts, grouped by issuer. No external artwork."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

BOE = "https://www.bankofengland.co.uk/banknotes/withdrawn-banknotes"
CURRENT = "https://www.bankofengland.co.uk/banknotes/current-banknotes"
RBA = "https://banknotes.rba.gov.au/australias-banknotes/next-generation-banknotes-program/"
COINS = "https://www.ecb.europa.eu/euro/coins/html/index.en.html"
ARCHIVE = [
    ["F", "20", "2007-03-13", "2022-09-30"],
    ["F", "50", "2011-11-02", "2022-09-30"],
    ["E", "10", "2000-11-07", "2018-03-01"],
    ["E", "5", "2002-05-21", "2017-05-05"],
    ["E", "20", "1999-06-22", "2010-06-30"],
    ["E", "50", "1994-04-20", "2014-04-30"],
    ["E", "10", "1993-11-22", "2003-07-31"],
    ["E", "20", "1993-09-27", "2001-02-28"],
    ["E", "5", "1993-03-01", "2003-11-21"],
    ["E", "10", "1992-04-29", "2003-07-31"],
    ["E", "20", "1991-06-05", "2001-02-28"],
    ["E", "5", "1990-06-07", "2003-11-21"],
    ["D", "50", "1981-03-20", "1996-09-20"],
    ["D", "1", "1981-03-20", "1988-03-11"],
    ["D", "1", "1978-02-09", "1988-03-11"],
    ["D", "10", "1975-02-20", "1994-05-20"],
    ["D", "5", "1971-11-11", "1991-11-29"],
    ["D", "20", "1970-07-09", "1993-03-19"],
    ["C", "10", "1964-02-21", "1979-05-31"],
    ["C", "5", "1963-02-21", "1973-08-31"],
    ["C", "0.5", "1961-10-12", "1970-11-22"],
    ["C", "1", "1960-03-17", "1979-05-31"],
    ["B", "5", "1957-02-21", "1967-06-27"],
    ["A", "0.5", "1948-10-25", "1962-10-29"],
    ["A", "1", "1948-09-13", "1962-05-28"],
    ["A", "1", "1948-06-17", "1962-05-28"],
    ["A", "0.5", "1948-06-17", "1962-10-29"],
    ["W", "0.5", "1940-04-02", "1962-10-22"],
    ["W", "1", "1940-03-29", "1962-05-28"],
    ["A", "1", "1928-11-22", "1962-05-28"],
    ["A", "0.5", "1928-11-22", "1962-10-29"],
    ["T3", "0.5", "1918-10-22", "1933-08-01"],
    ["T3", "1", "1917-01-22", "1933-08-01"],
    ["T2", "0.5", "1915-01-21", "1920-06-12"],
    ["T2", "1", "1914-10-23", "1920-06-12"],
    ["T1", "0.5", "1914-08-14", "1920-06-12"],
    ["T1", "1", "1914-08-07", "1920-06-12"],
]


def expand(store):
    if store.get_setting("starter2", ""):
        return
    doc = dict(
        schema=1,
        countries=[
            dict(id="m-GB", name="Birleşik Krallık", iso2="GB"),
            dict(id="m-AU", name="Avustralya", iso2="AU"),
        ],
        currencies=[
            dict(id="m-GBP", name="Sterlin", code="GBP", symbol="£"),
            dict(id="m-AUD", name="Avustralya doları", code="AUD", symbol="A$"),
        ],
        series=[],
        variants=[],
    )

    def add(key, region, unit, title, issuer, source, year, entries, description):
        base = dict(source_url=source, checked_on="2026-12-22")
        sid = "m-" + key
        doc["series"].append(
            dict(
                id=sid,
                country_id="m-" + region,
                currency_id="m-" + unit,
                title=title,
                issuer=issuer,
                start_year=year,
                kind="coin" if region == "EU" else "banknote",
                description=description,
                coverage="partial",
                **base,
            )
        )
        for n, label, start, end in entries:
            doc["variants"].append(
                dict(
                    id=f"{sid}-{n}-{start or 'group'}",
                    series_id=sid,
                    denomination=str(n),
                    title=label,
                    issue_date=start,
                    legal_from=start,
                    legal_until=end,
                    status_evidence="withdrawn" if end else "current",
                    **base,
                )
            )

    for group in sorted({r[0] for r in ARCHIVE}):
        treasury = group.startswith("T")
        title = (
            "Hazine · " + group[1] + ". seri"
            if treasury
            else "Savaş dönemi"
            if group == "W"
            else group + " serisi"
        )
        entries = [
            (n, ("10 şilin" if n == "0.5" else "£" + n) + " · " + start[:4], start, end)
            for code, n, start, end in ARCHIVE
            if code == group
        ]
        add(
            "gb-" + group,
            "GB",
            "GBP",
            title,
            "HM Treasury" if treasury else "Bank of England",
            BOE,
            min(int(e[2][:4]) for e in entries),
            entries,
            "Arşiv kayıtları. 10 şilin yarım sterlin olarak sıralanır. Son tarih yasal ödeme statüsüyle ilgilidir.",
        )
    for key, title, year in [
        ("qe", "II. Elizabeth", 2016),
        ("kc", "III. Charles", 2024),
    ]:
        add(
            "gb-" + key,
            "GB",
            "GBP",
            "Polimer · " + title,
            "Bank of England",
            CURRENT,
            year,
            [
                (n, f"£{n} · {title}", "2024-06-05" if key == "kc" else None, None)
                for n in [5, 10, 20, 50]
            ],
            "İki portre grubu birlikte dolaşımdadır. İskoçya ve Kuzey İrlanda ihraçları ayrıca ele alınır.",
        )
    add(
        "aud-ng",
        "AU",
        "AUD",
        "Yeni nesil banknotlar",
        "Reserve Bank of Australia",
        RBA,
        2016,
        [
            (n, f"A$ {n}", day, None)
            for n, day in [
                (5, "2016-09-01"),
                (10, "2017-09-20"),
                (50, "2018-10-18"),
                (20, "2019-10-09"),
                (100, "2020-10-29"),
            ]
        ],
        "2016–2020 arasında farklı tarihlerde çıkarılan beş kupür.",
    )
    add(
        "euro-coins",
        "EU",
        "EUR",
        "Ortak madeni para grubu",
        "Euro Bölgesi ülkeleri",
        COINS,
        2002,
        [
            (
                str(n / 100) if n < 100 else str(n // 100),
                f"{n} cent" if n < 100 else f"{n // 100} euro",
                None,
                None,
            )
            for n in [1, 2, 5, 10, 20, 50, 100, 200]
        ],
        "Ortak ve ulusal yüz bulunur. Ülke, darphane ve hatıra varyantları gruba dahil edilmedi.",
    )
    with TemporaryDirectory() as d:
        path = Path(d) / "pack.json"
        path.write_text(json.dumps(doc), encoding="utf8")
        store.import_catalog(path)
    store.set_setting("starter2", "1")
