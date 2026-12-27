"""Global banknote expansion pack (12 countries, 12 series, 69 denominations)."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from .world import Pack

REGIONS = {
    "CH": ("İsviçre", "CHF", "İsviçre frangı", "Fr.", "Swiss National Bank", ""),
    "NO": ("Norveç", "NOK", "Norveç kronu", "kr", "Norges Bank", ""),
    "SE": ("İsveç", "SEK", "İsveç kronu", "kr", "Sveriges Riksbank", ""),
    "DK": ("Danimarka", "DKK", "Danimarka kronu", "kr", "Danmarks Nationalbank", ""),
    "PL": ("Polonya", "PLN", "Polonya zlotisi", "zł", "Narodowy Bank Polski", ""),
    "CZ": ("Çekya", "CZK", "Çek korunası", "Kč", "Czech National Bank", ""),
    "UA": ("Ukrayna", "UAH", "Ukrayna grivnası", "₴", "National Bank of Ukraine", ""),
    "CN": ("Çin", "CNY", "Çin yuanı", "¥", "People's Bank of China", ""),
    "KR": ("Güney Kore", "KRW", "Güney Kore wonu", "₩", "Bank of Korea", ""),
    "IN": ("Hindistan", "INR", "Hindistan rupisi", "₹", "Reserve Bank of India", ""),
    "EG": ("Mısır", "EGP", "Mısır lirası", "£", "Central Bank of Egypt", ""),
    "SA": ("Suudi Arabistan", "SAR", "Suudi riyali", "﷼", "Saudi Central Bank", ""),
}

GROUPS = [
    ("CH", "s9", "9. seri", "https://www.snb.ch/en/the-snb/mandates-goals/cash/all-series/9th-series", 2016, [10, 20, 50, 100, 200, 1000]),
    ("NO", "s8", "8. seri · Deniz teması", "https://www.norges-bank.no/en/topics/notes-and-coins/new-banknote-series/", 2017, [50, 100, 200, 500, 1000]),
    ("SE", "s2015", "2015–2016 serisi", "https://www.riksbank.se/en-gb/payments--cash/notes--coins/notes/valid-banknotes/", 2015, [20, 50, 100, 200, 500, 1000]),
    ("DK", "s2009", "2009 · Köprüler serisi", "https://www.nationalbanken.dk/en/what-we-do/notes-and-coins/danish-banknotes", 2009, [50, 100, 200, 500, 1000]),
    ("PL", "kings", "Polonya hükümdarları serisi", "https://nbp.pl/en/banknotes-and-coins/banknotes-of-the-nbp/", 1995, [10, 20, 50, 100, 200, 500]),
    ("CZ", "current", "Güncel çek korunası serisi", "https://www.cnb.cz/en/banknotes-and-coins/banknotes/", 1993, [100, 200, 500, 1000, 2000, 5000]),
    ("UA", "gen4", "IV. nesil banknotlar", "https://bank.gov.ua/en/uah/obig-banknote", 2014, [20, 50, 100, 200, 500, 1000]),
    ("CN", "s5", "5. seri · Renminbi", "https://www.pbc.gov.cn/en/3688006/index.html", 1999, [1, 5, 10, 20, 50, 100]),
    ("KR", "current", "Güncel won serisi", "https://www.bok.or.kr/eng/main/contents.do?menuNo=400049", 2006, [1000, 5000, 10000, 50000]),
    ("IN", "mgnew", "Mahatma Gandhi (Yeni) serisi", "https://www.rbi.org.in/commonman/English/Currency/Scripts/Banknotes.aspx", 2016, [10, 20, 50, 100, 200, 500]),
    ("EG", "current", "Güncel banknot grubu", "https://www.cbe.org.eg/en/currency-and-exchange/egyptian-currency", None, [5, 10, 20, 50, 100, 200]),
    ("SA", "s6", "6. seri", "https://www.sama.gov.sa/en-US/Currency/Banknotes/Pages/SixthIssue.aspx", 2016, [5, 10, 20, 50, 100, 200, 500]),
]


def document():
    p = Pack(REGIONS)
    for region, key, title, url, start, values in GROUPS:
        sid = p.group(region, key, title, url, start)
        code = REGIONS[region][1]
        for value in values:
            p.entry(
                sid,
                value,
                f"{value} {code}",
                url,
                facts={"Baskı grubu": title},
                evidence="current",
            )
    return p.data


def install(store):
    if store.get_setting("global1", ""):
        return
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "global.json"
        path.write_text(json.dumps(document()), encoding="utf8")
        store.import_catalog(path)
    store.set_setting("global1", "1")
