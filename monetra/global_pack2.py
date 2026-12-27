"""Global banknote expansion pack 2 (15 countries, 15 series, 93 denominations)."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from .world import Pack

REGIONS = {
    "BR": ("Brezilya", "BRL", "Brezilya reali", "R$", "Banco Central do Brasil", ""),
    "MX": ("Meksika", "MXN", "Meksika pesosu", "$", "Banco de México", ""),
    "AR": ("Arjantin", "ARS", "Arjantin pesosu", "$", "Banco Central de la República Argentina", ""),
    "TH": ("Tayland", "THB", "Tayland bahtı", "฿", "Bank of Thailand", ""),
    "ID": ("Endonezya", "IDR", "Endonezya rupisi", "Rp", "Bank Indonesia", ""),
    "MY": ("Malezya", "MYR", "Malezya ringgiti", "RM", "Bank Negara Malaysia", ""),
    "SG": ("Singapur", "SGD", "Singapur doları", "S$", "Monetary Authority of Singapore", ""),
    "NZ": ("Yeni Zelanda", "NZD", "Yeni Zelanda doları", "NZ$", "Reserve Bank of New Zealand", ""),
    "PK": ("Pakistan", "PKR", "Pakistan rupisi", "₨", "State Bank of Pakistan", ""),
    "ZA": ("Güney Afrika", "ZAR", "Güney Afrika randı", "R", "South African Reserve Bank", ""),
    "MA": ("Fas", "MAD", "Fas dirhemi", "د.م.", "Bank Al-Maghrib", ""),
    "NG": ("Nijerya", "NGN", "Nijerya nairası", "₦", "Central Bank of Nigeria", ""),
    "AE": ("Birleşik Arap Emirlikleri", "AED", "BAE dirhemi", "د.إ", "Central Bank of the UAE", ""),
    "QA": ("Katar", "QAR", "Katar riyali", "﷼", "Qatar Central Bank", ""),
    "JO": ("Ürdün", "JOD", "Ürdün dinarı", "د.أ", "Central Bank of Jordan", ""),
}

GROUPS = [
    ("BR", "s2", "2. aile real banknotları", "https://www.bcb.gov.br/en/notesandcoins", 2010, [2, 5, 10, 20, 50, 100, 200]),
    ("MX", "genG", "G ailesi banknotları", "https://www.banxico.org.mx/banknotes-and-coins/g-family-banknotes.html", 2018, [20, 50, 100, 200, 500, 1000]),
    ("AR", "current", "Güncel peso banknot grubu", "https://www.bcra.gob.ar/MediosPago/Emisiones_vigentes.asp", None, [100, 200, 500, 1000, 2000, 10000, 20000]),
    ("TH", "s17", "17. seri · Kral Rama X", "https://www.bot.or.th/en/our-roles/banknotes.html", 2018, [20, 50, 100, 500, 1000]),
    ("ID", "te2022", "2022 emisyonu", "https://www.bi.go.id/en/rupiah/gambar-uang/default.aspx", 2022, [1000, 2000, 5000, 10000, 20000, 50000, 100000]),
    ("MY", "s4", "4. seri · Polimer ve kâğıt", "https://www.bnm.gov.my/malaysian-currency", 2012, [1, 5, 10, 20, 50, 100]),
    ("SG", "portrait", "Portre serisi", "https://www.mas.gov.sg/currency/singapore-currency", 1999, [2, 5, 10, 50, 100, 1000]),
    ("NZ", "s7", "7. seri · Parlak polimer", "https://www.rbnz.govt.nz/money-and-cash/banknotes/banknotes-in-circulation", 2015, [5, 10, 20, 50, 100]),
    ("PK", "current", "Güncel rupi banknotları", "https://www.sbp.org.pk/finance/Banknotes.asp", 2005, [10, 20, 50, 100, 500, 1000, 5000]),
    ("ZA", "upgraded", "Yenilenmiş rand serisi", "https://www.resbank.co.za/en/home/what-we-do/banknotes-and-coin", 2023, [10, 20, 50, 100, 200]),
    ("MA", "s2023", "2023–2024 serisi", "https://www.bkam.ma/en/Coins-and-banknotes", 2023, [20, 50, 100, 200]),
    ("NG", "current", "Güncel naira banknotları", "https://www.cbn.gov.ng/Currency/", None, [5, 10, 20, 50, 100, 200, 500, 1000]),
    ("AE", "s4", "4. seri · Polimer ve kâğıt", "https://www.centralbank.ae/en/our-operations/currency-and-coins/", 2021, [5, 10, 20, 50, 100, 200, 500, 1000]),
    ("QA", "s5", "5. seri", "https://www.qcb.gov.qa/en/Pages/Banknotes.aspx", 2020, [1, 5, 10, 50, 100, 200, 500]),
    ("JO", "s5", "5. emisyon", "https://www.cbj.gov.jo/Pages/viewpage.aspx?pageID=225", 2022, [1, 5, 10, 20, 50]),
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
    if store.get_setting("global2", ""):
        return
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "global2.json"
        path.write_text(json.dumps(document()), encoding="utf8")
        store.import_catalog(path)
    store.set_setting("global2", "1")
