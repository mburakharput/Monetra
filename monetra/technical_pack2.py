"""Extended technical dimensions, colors, materials, and currency periods."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

CHECKED = "2027-01-01"


def document():
    details = []

    def add_notes(prefix, url, rows, material="Pamuk kâğıt"):
        for denom, size, color in rows:
            details.append(
                dict(
                    variant_id=f"{prefix}-{denom}",
                    source_url=url,
                    fields={"Ölçü": size, "Ana renk": color, "Malzeme": material},
                )
            )

    # Norway 8th series (Norges Bank)
    add_notes(
        "world-no-s8",
        "https://www.norges-bank.no/en/topics/notes-and-coins/new-banknote-series/",
        [
            ("50", "126 × 70 mm", "Yeşil"),
            ("100", "133 × 70 mm", "Kırmızı"),
            ("200", "140 × 70 mm", "Mavi"),
            ("500", "147 × 70 mm", "Turuncu"),
            ("1000", "154 × 70 mm", "Mor"),
        ],
    )

    # Sweden 2015-2016 series (Riksbank)
    add_notes(
        "world-se-s2015",
        "https://www.riksbank.se/en-gb/payments--cash/notes--coins/notes/valid-banknotes/",
        [
            ("20", "120 × 66 mm", "Mor"),
            ("50", "126 × 66 mm", "Turuncu"),
            ("100", "133 × 66 mm", "Mavi"),
            ("200", "140 × 66 mm", "Yeşil"),
            ("500", "147 × 66 mm", "Kırmızı"),
            ("1000", "154 × 66 mm", "Gri-kahverengi"),
        ],
    )

    # Denmark 2009 Bridges series (Nationalbanken)
    add_notes(
        "world-dk-s2009",
        "https://www.nationalbanken.dk/en/what-we-do/notes-and-coins/danish-banknotes",
        [
            ("50", "125 × 72 mm", "Mor"),
            ("100", "135 × 72 mm", "Turuncu-sarı"),
            ("200", "145 × 72 mm", "Yeşil"),
            ("500", "155 × 72 mm", "Mavi"),
            ("1000", "165 × 72 mm", "Kırmızı"),
        ],
    )

    # Poland Kings series (NBP)
    add_notes(
        "world-pl-kings",
        "https://nbp.pl/en/banknotes-and-coins/banknotes-of-the-nbp/",
        [
            ("10", "120 × 60 mm", "Kahverengi"),
            ("20", "126 × 63 mm", "Mor"),
            ("50", "132 × 66 mm", "Mavi"),
            ("100", "138 × 69 mm", "Yeşil"),
            ("200", "144 × 72 mm", "Sarı-altın"),
            ("500", "150 × 75 mm", "Çok renkli"),
        ],
    )

    # Czechia current series (CNB)
    add_notes(
        "world-cz-current",
        "https://www.cnb.cz/en/banknotes-and-coins/banknotes/",
        [
            ("100", "140 × 69 mm", "Yeşil"),
            ("200", "146 × 69 mm", "Turuncu"),
            ("500", "152 × 69 mm", "Pembe-kahverengi"),
            ("1000", "158 × 74 mm", "Mor"),
            ("2000", "164 × 74 mm", "Yeşil"),
            ("5000", "170 × 74 mm", "Mavi-mor"),
        ],
    )

    # China 5th series RMB (PBoC)
    add_notes(
        "world-cn-s5",
        "https://www.pbc.gov.cn/en/3688006/index.html",
        [
            ("1", "130 × 63 mm", "Zeytin yeşili"),
            ("5", "135 × 63 mm", "Mor"),
            ("10", "140 × 70 mm", "Mavi"),
            ("20", "145 × 70 mm", "Kahverengi"),
            ("50", "150 × 70 mm", "Yeşil"),
            ("100", "155 × 77 mm", "Kırmızı"),
        ],
    )

    # South Korea current series (BoK)
    add_notes(
        "world-kr-current",
        "https://www.bok.or.kr/eng/main/contents.do?menuNo=400049",
        [
            ("1000", "136 × 68 mm", "Mavi"),
            ("5000", "142 × 68 mm", "Kırmızı-turuncu"),
            ("10000", "148 × 68 mm", "Yeşil"),
            ("50000", "154 × 68 mm", "Sarı"),
        ],
    )

    # India Mahatma Gandhi New series (RBI)
    add_notes(
        "world-in-mgnew",
        "https://www.rbi.org.in/commonman/English/Currency/Scripts/Banknotes.aspx",
        [
            ("10", "123 × 63 mm", "Çikolata kahvesi"),
            ("20", "129 × 63 mm", "Sarı-yeşil"),
            ("50", "135 × 66 mm", "Turkuaz"),
            ("100", "142 × 66 mm", "Lavanta"),
            ("200", "146 × 66 mm", "Parlak sarı"),
            ("500", "150 × 66 mm", "Taş grisi"),
        ],
    )

    # New Zealand 7th series (RBNZ) - Polymer
    add_notes(
        "world-nz-s7",
        "https://www.rbnz.govt.nz/money-and-cash/banknotes/banknotes-in-circulation",
        [
            ("5", "135 × 66 mm", "Turuncu-kahverengi"),
            ("10", "140 × 68 mm", "Mavi"),
            ("20", "145 × 70 mm", "Yeşil"),
            ("50", "150 × 72 mm", "Mor"),
            ("100", "155 × 74 mm", "Kırmızı"),
        ],
        material="Polimer",
    )

    # Brazil 2nd family (BCB)
    add_notes(
        "world-br-s2",
        "https://www.bcb.gov.br/en/notesandcoins",
        [
            ("2", "121 × 65 mm", "Mavi"),
            ("5", "128 × 65 mm", "Mor"),
            ("10", "135 × 65 mm", "Kırmızı"),
            ("20", "142 × 65 mm", "Sarı"),
            ("50", "149 × 70 mm", "Kahverengi"),
            ("100", "156 × 70 mm", "Camgöbeği"),
            ("200", "142 × 65 mm", "Gri"),
        ],
    )

    # Currency periods for additional countries (expands timeline from 8 -> 28)
    period_rows = [
        ("NO", "NOK", "1875-04-17", "Øre", "https://www.norges-bank.no/en/topics/notes-and-coins/new-banknote-series/"),
        ("SE", "SEK", "1873-05-05", "Öre", "https://www.riksbank.se/en-gb/payments--cash/notes--coins/notes/valid-banknotes/"),
        ("DK", "DKK", "1875-01-01", "Øre", "https://www.nationalbanken.dk/en/what-we-do/notes-and-coins/danish-banknotes"),
        ("CZ", "CZK", "1993-02-08", "Haléř", "https://www.cnb.cz/en/banknotes-and-coins/banknotes/"),
        ("UA", "UAH", "1996-09-02", "Kopiyka", "https://bank.gov.ua/en/uah/obig-banknote"),
        ("CN", "CNY", "1948-12-01", "Jiao / Fen", "https://www.pbc.gov.cn/en/3688006/index.html"),
        ("KR", "KRW", "1962-06-10", "Jeon", "https://www.bok.or.kr/eng/main/contents.do?menuNo=400049"),
        ("IN", "INR", "1957-04-01", "Paisa", "https://www.rbi.org.in/commonman/English/Currency/Scripts/Banknotes.aspx"),
        ("MX", "MXN", "1993-01-01", "Centavo", "https://www.banxico.org.mx/banknotes-and-coins/g-family-banknotes.html"),
        ("TH", "THB", "1898-01-01", "Satang", "https://www.bot.or.th/en/our-roles/banknotes.html"),
        ("ID", "IDR", "1945-10-01", "Sen", "https://www.bi.go.id/en/rupiah/gambar-uang/default.aspx"),
        ("MY", "MYR", "1967-06-12", "Sen", "https://www.bnm.gov.my/malaysian-currency"),
        ("SG", "SGD", "1967-06-12", "Cent", "https://www.mas.gov.sg/currency/singapore-currency"),
        ("NZ", "NZD", "1967-07-10", "Cent", "https://www.rbnz.govt.nz/money-and-cash/banknotes/banknotes-in-circulation"),
        ("ZA", "ZAR", "1961-02-14", "Cent", "https://www.resbank.co.za/en/home/what-we-do/banknotes-and-coin"),
        ("MA", "MAD", "1960-10-16", "Santim", "https://www.bkam.ma/en/Coins-and-banknotes"),
        ("AE", "AED", "1973-05-19", "Fils", "https://www.centralbank.ae/en/our-operations/currency-and-coins/"),
        ("QA", "QAR", "1973-05-19", "Dirham", "https://www.qcb.gov.qa/en/Pages/Banknotes.aspx"),
        ("JO", "JOD", "1950-07-01", "Piastre / Fils", "https://www.cbj.gov.jo/Pages/viewpage.aspx?pageID=225"),
        ("SA", "SAR", "1952-10-22", "Halala", "https://www.sama.gov.sa/en-US/Currency/Banknotes/Pages/SixthIssue.aspx"),
    ]
    periods = [
        dict(
            id=f"period-{code}",
            country_id=f"m-{cc}",
            currency_id=f"m-{code}",
            start=start,
            end=None,
            successor_id=None,
            factor=None,
            subunit=subunit,
            source_url=url,
            checked_on=CHECKED,
        )
        for cc, code, start, subunit, url in period_rows
    ]

    return dict(schema=1, details=details, periods=periods)


def install(store):
    if store.get_setting("technical2", ""):
        return
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "technical2.json"
        path.write_text(json.dumps(document()), encoding="utf8")
        store.import_catalog(path)
    store.set_setting("technical2", "1")
