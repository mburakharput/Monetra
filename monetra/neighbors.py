"""Regional catalogue selections. Keep print years distinct from legal dates."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from .world import Pack

REGIONS = {
    "GE": ("Gürcistan", "GEL", "Gürcistan larisi", "₾", "National Bank of Georgia", ""),
    "AM": (
        "Ermenistan",
        "AMD",
        "Ermeni dramı",
        "֏",
        "Central Bank of Armenia",
        "Central Bank of Armenia",
    ),
    "IR": ("İran", "IRR", "İran riyali", "﷼", "Central Bank of Iran", ""),
    "IQ": ("Irak", "IQD", "Irak dinarı", "د.ع", "Central Bank of Iraq", ""),
    "SY": ("Suriye", "SYP", "Suriye lirası", "ل.س", "Central Bank of Syria", ""),
    "BG": ("Bulgaristan", "BGN", "Bulgar levası", "лв", "Bulgarian National Bank", ""),
    "GR": ("Yunanistan", "GRD", "Yunan drahmisi", "Δρχ", "Bank of Greece", ""),
}


def document():
    p = Pack(REGIONS)

    def add(
        region,
        key,
        title,
        url,
        rows,
        *,
        start=None,
        end=None,
        until=None,
        status="unknown",
        field="Baskı yılı",
        coin=False,
    ):
        sid = p.group(region, key, title, url, start, end, coin=coin)
        for value, label in rows:
            p.entry(
                sid,
                value,
                f"{value} {REGIONS[region][1]} · {label}",
                url,
                facts={field: str(label)},
                until=until,
                evidence=status,
            )

    add(
        "GE",
        "lari",
        "Lari · Portreler",
        "https://nbg.gov.ge/en/georgian-money",
        [
            (5, "Ivane Javakhishvili"),
            (10, "Akaki Tsereteli"),
            (20, "Ilia Chavchavadze"),
            (50, "Kraliçe Tamar"),
            (100, "Shota Rustaveli"),
        ],
        field="Portre",
        status="current",
    )
    am = "https://www.cba.am/en/banknotes-in-circulation"
    add(
        "AM",
        "2",
        "Dram · II. seri · Geçerli kupürler",
        am,
        [(50000, 2001), (100000, 2009)],
        status="current",
    )
    add(
        "AM",
        "3",
        "Dram · III. seri",
        am,
        [
            (1000, "2018, 2022"),
            (2000, "2018"),
            (5000, "2018, 2024"),
            (10000, "2018, 2024"),
            (20000, "2018, 2021, 2024"),
            (50000, "2018"),
        ],
        start=2018,
        status="current",
        field="İhraç yılları",
    )
    add(
        "AM",
        "jubilee",
        "Dram · 30. yıl anma paraları",
        "https://www.cba.am/en/commemorative-and-jubilee/45",
        [(n, 2023) for n in (10, 20, 50, 100, 200, 500)],
        start=2023,
        coin=True,
        status="current",
    )
    add(
        "IQ",
        "2018",
        "Dinar · 2018 ikinci baskı",
        "https://cbi.iq/page/89",
        [(n, 2018) for n in (250, 500, 1000, 10000, 25000)],
        start=2018,
        status="current",
    )
    add(
        "SY",
        "2026",
        "Yeni lira · İlk duyurulan kupürler",
        "https://sana.sy/en/economic/2285882/",
        [(n, 2026) for n in (5, 10, 25, 50, 100, 500)],
        start=2026,
        field="Değişim başlangıç yılı",
    )
    add(
        "IR",
        "portraits",
        "Riyal · Humeyni portreli seçili tasarımlar",
        "https://www.banknoteworld.it/iran.htm",
        [
            (5000, "P.152a"),
            (10000, "P.159"),
            (20000, "P.150Aa"),
            (50000, "P.149a"),
            (100000, "P.151a"),
        ],
        field="Banknote World katalog referansı",
    )
    bg = "https://www.ecb.europa.eu/euro/exchange/bg/html/index.en.html"
    for key, years in [
        ("1999", [1999] * 4 + [2003]),
        ("2006", [2009, 2008, 2007, 2006]),
        ("2018", [2020, 2020, 2020, 2019, 2018]),
    ]:
        add(
            "BG",
            key,
            f"Leva · {min(years)}–{max(years)}",
            bg,
            zip([5, 10, 20, 50, 100], years),
            start=min(years),
            end=max(years),
            until="2026-01-31",
        )
    gr = "https://www.ecb.europa.eu/euro/exchange/gr/html/index.en.html"
    for key, label, values in [
        ("old", "Eski seri", [5000]),
        ("new", "Yeni seri", [100, 200, 500, 1000, 5000, 10000]),
    ]:
        add(
            "GR",
            key,
            "Drahmi · " + label,
            gr,
            [(n, label) for n in values],
            until="2002-02-28",
            field="ECB grubu",
        )
    return p.data


def install(store):
    if store.get_setting("neighbors1", ""):
        return
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "neighbors.json"
        path.write_text(json.dumps(document()), encoding="utf8")
        store.import_catalog(path)
    store.set_setting("neighbors1", "1")
