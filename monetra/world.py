"""First offline world pack. Stable identifiers for series and design variants."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from .world_data import CANADA, JAPAN

CHECK = "2026-12-22"
CA = "https://www.bankofcanadamuseum.ca/complete-bank-note-series/"
CA_LEGAL = "https://www.bankofcanada.ca/2021/01/about-legal-tender/"
CA_COINS = "https://www.mint.ca/en-us/discover/canadian-circulation"
US = "https://www.uscurrency.gov/denominations"
US_COINS = "https://www.usmint.gov/learn/coins-and-medals/circulating-coins/coin-specifications"
JP = "https://www.boj.or.jp/en/note_tfjgs/note/valid/"
COUNTRIES = {
    "US": (
        "Amerika Birleşik Devletleri",
        "USD",
        "ABD doları",
        "$",
        "Federal Reserve",
        "United States Mint",
    ),
    "CA": (
        "Kanada",
        "CAD",
        "Kanada doları",
        "C$",
        "Bank of Canada",
        "Royal Canadian Mint",
    ),
    "JP": ("Japonya", "JPY", "Japon yeni", "¥", "Bank of Japan", "Japan Mint"),
}


class Pack:
    def __init__(self, countries=COUNTRIES):
        self.countries = countries
        self.data = dict(
            schema=1, countries=[], currencies=[], series=[], variants=[], details=[]
        )
        for region, (name, unit, currency, symbol, *_) in self.countries.items():
            self.data["countries"].append(
                dict(id="m-" + region, name=name, iso2=region)
            )
            self.data["currencies"].append(
                dict(id="m-" + unit, name=currency, code=unit, symbol=symbol)
            )

    def group(
        self,
        region,
        key,
        title,
        source,
        start=None,
        end=None,
        coin=False,
        description="",
    ):
        _, unit, _, _, bank, mint = self.countries[region]
        sid = f"world-{region.lower()}-{key}"
        self.data["series"].append(
            dict(
                id=sid,
                country_id="m-" + region,
                currency_id="m-" + unit,
                title=title,
                kind="coin" if coin else "banknote",
                issuer=mint if coin else bank,
                source_url=source,
                checked_on=CHECK,
                coverage="partial",
                start_year=start,
                end_year=end,
                description=description
                or "Seçili tasarımlar. İhraç dönemi, son geçerlilik tarihini göstermez.",
            )
        )
        return sid

    def entry(
        self,
        sid,
        value,
        title,
        source,
        *,
        issued=None,
        until=None,
        variant="",
        facts=None,
        reference=None,
        note="",
        evidence="current",
    ):
        ident = (
            sid
            + "-"
            + str(value).replace(".", "_")
            + ("-" + variant if variant else "")
        )
        self.data["variants"].append(
            dict(
                id=ident,
                series_id=sid,
                denomination=str(value),
                title=title,
                issue_date=issued,
                legal_from=issued,
                legal_until=until,
                status_evidence="withdrawn" if until else evidence,
                source_url=source,
                checked_on=CHECK,
                description=note,
            )
        )
        if facts:
            self.data["details"].append(
                dict(variant_id=ident, fields=facts, source_url=reference or source)
            )


def canada(pack):
    names = {
        "1935": ("İlk seri", 1935, 1935),
        "1937": ("İki dilli seri", 1937, 1937),
        "1954": ("Kanada manzaraları", 1954, 1956),
        "1969": ("Kanada’dan sahneler", 1969, 1979),
        "1986": ("Kanada kuşları", 1986, 1993),
        "2001": ("Kanada yolculuğu", 2001, 2006),
        "2011": ("Frontiers · Polimer", 2011, 2013),
        "2018": ("Dikey tasarımlar", 2018, None),
        "special": ("Anma banknotları", 1935, 2017),
    }
    ids = {
        k: pack.group(
            "CA", k, title if k == "special" else f"{start} · {title}", CA, start, end
        )
        for k, (title, start, end) in names.items()
    }
    for key, value, issued, last, size, path in CANADA:
        withdrawn = value in (1, 2, 25, 500, 1000)
        facts = {"Boyut": size}
        if last:
            facts["Son ihraç günü"] = last
        if key == "special":
            facts["Anma yılı"] = issued[:4] if issued else "1967"
        if key == "2011":
            facts["Malzeme"] = "Polimer"
        title = f"{value} CAD"
        if key == "special":
            title += " · " + facts["Anma yılı"]
        pack.entry(
            ids[key],
            value,
            title,
            CA + path,
            issued=issued,
            until="2020-12-31" if withdrawn else None,
            facts=facts,
            reference=CA_LEGAL,
            note="2021 başında yasal ödeme niteliği sona erdi. Bank of Canada üzerinden bozdurulabilir."
            if withdrawn
            else "",
        )
    pack.entry(
        ids["special"],
        10,
        "10 CAD · 2017",
        "https://www.bankofcanada.ca/2017/06/bank-canada-issues-commemorative-10-bank-note/",
        issued="2017-06-01",
        facts={"Anma": "Konfederasyonun 150. yılı"},
    )
    pack.entry(
        ids["2018"],
        10,
        "10 CAD · Viola Desmond",
        "https://www.bankofcanada.ca/2018/11/new-vertical-10-bank-note-featuring-iconic-canadian-viola-desmond/",
        issued="2018-11-19",
        facts={"Portre": "Viola Desmond", "Yön": "Dikey"},
    )


def japan(pack):
    pdf = JP + "validnotes.pdf"
    periods = [
        (1885, 1943),
        (1946, 1946),
        (1950, 1953),
        (1957, 1969),
        (1984, 1984),
        (2000, 2000),
        (2004, 2004),
        (2024, 2024),
    ]
    groups = {}
    for start, end in periods:
        label = str(start) if start == end else f"{start}–{end}"
        groups[start] = pack.group(
            "JP",
            start,
            "Yen · " + label,
            pdf,
            start,
            end,
            description="İlk ihraç yıllarına göre gruplandı. Basımı durdurulan bu listedeki tasarımlar da geçerlidir.",
        )
    for value, issued, last, size, person in JAPAN:
        year = int(issued[:4])
        group = next(start for start, end in periods if start <= year <= end)
        facts = {"Boyut": size}
        if person:
            facts["Portre"] = person
        if last:
            facts["İhracın durdurulması"] = last
        pack.entry(
            groups[group],
            value,
            f"{value} JPY · {year}",
            pdf,
            issued=issued,
            variant=str(year),
            facts=facts,
            reference="https://www.boj.or.jp/en/about/education/oshiete/money/c07.htm",
            note="İhraç durduruldu. Yasal ödeme niteliği sürüyor." if last else "",
        )


def usa(pack):
    current = pack.group(
        "US",
        "current",
        "Güncel Federal Reserve tasarımları",
        US,
        1963,
        description="Kupürler farklı yıllarda yenilendi. ABD banknotlarının eski tasarımları da geçerlidir.",
    )
    for value, year, issued in [
        (1, 1963, None),
        (2, 1976, None),
        (5, 2008, "2008-03-13"),
        (10, 2006, "2006-03-02"),
        (20, 2003, "2003-10-09"),
        (50, 2004, "2004-09-28"),
        (100, 2013, "2013-10-08"),
    ]:
        pack.entry(
            current,
            value,
            f"{value} USD · {year}",
            US + ("/2" if value == 2 else ""),
            issued=issued,
            facts={"Tasarımın başlangıcı": str(year)},
        )
    for key, start, end, rows in [
        (
            "early",
            1914,
            1993,
            [
                (5, 1914, 1993),
                (10, 1914, 1990),
                (20, 1914, 1990),
                (50, 1914, 1990),
                (100, 1914, 1990),
            ],
        ),
        (
            "security",
            1990,
            2000,
            [
                (5, 1993, 2000),
                (10, 1990, 2000),
                (20, 1990, 1998),
                (50, 1990, 1997),
                (100, 1990, 1996),
            ],
        ),
        (
            "portrait",
            1996,
            2013,
            [
                (5, 2000, 2008),
                (10, 2000, 2006),
                (20, 1998, 2003),
                (50, 1997, 2004),
                (100, 1996, 2013),
            ],
        ),
    ]:
        sid = pack.group(
            "US",
            key,
            f"Federal Reserve · {start}–{end}",
            US,
            start,
            end,
            description="Tasarım dönemi grubu. Her kupürün baskı aralığı farklı olabilir. Ayrı imza ve baskı çeşitleri kapsam dışı.",
        )
        for value, first, final in rows:
            pack.entry(
                sid,
                value,
                f"{value} USD · {first}–{final}",
                US + "/" + str(value),
                facts={"Tasarım dönemi": f"{first}–{final}"},
                reference="https://www.uscurrency.gov/about-us/frequently-asked-questions",
            )


def coins(pack):
    def add(
        sid,
        value,
        title,
        url,
        grams,
        diameter,
        metal,
        *,
        edge="",
        thickness="",
        year=None,
        note="",
        ref=None,
    ):
        facts = {"Ağırlık": grams + " g", "Çap": diameter + " mm", "Metal": metal}
        if year:
            facts["Tasarımın ilk yılı"] = str(year)
        if edge:
            facts["Kenar"] = edge
        if thickness:
            facts["Kalınlık"] = thickness + " mm"
        pack.entry(sid, value, title, url, facts=facts, note=note, reference=ref)

    jp = JP + "issue.htm"
    sid = pack.group("JP", "coins", "Yen · Güncel madeni paralar", jp, 1955, coin=True)
    for value, year, grams, diameter, metal, edge in [
        (1, 1955, "1", "20", "Alüminyum", "Düz"),
        (5, 1959, "3,75", "22", "Pirinç", "Düz"),
        (10, 1959, "4,5", "23,5", "Bronz", "Düz"),
        (50, 1967, "4", "21", "Bakır ve nikel", "Tırtıklı"),
        (100, 1967, "4,8", "22,6", "Bakır ve nikel", "Tırtıklı"),
        (
            500,
            2021,
            "7,1",
            "26,5",
            "Bakır, çinko ve nikel",
            "İki farklı aralıkta eğik tırtıl",
        ),
    ]:
        add(
            sid, value, f"{value} JPY", jp, grams, diameter, metal, edge=edge, year=year
        )
    sid = pack.group(
        "US",
        "coins",
        "Dolar · Standart madeni paralar",
        US_COINS,
        coin=True,
        description="ABD Darphanesinin yıllık set özellikleri. Bazı kupürlerin gündelik dolaşım için üretimi durmuştur.",
    )
    for value, label, grams, diameter, thickness, edge, metal in [
        ("0.01", "1 cent · Penny", "2,50", "19,05", "1,52", "Düz", "Çinko ve bakır"),
        ("0.05", "5 cent · Nickel", "5", "21,21", "1,95", "Düz", "Bakır ve nikel"),
        (
            "0.10",
            "10 cent · Dime",
            "2,268",
            "17,91",
            "1,35",
            "118 tırtıl",
            "Bakır ve nikel",
        ),
        (
            "0.25",
            "25 cent · Quarter",
            "5,67",
            "24,26",
            "1,75",
            "119 tırtıl",
            "Bakır ve nikel",
        ),
        (
            "0.50",
            "50 cent · Half Dollar",
            "11,34",
            "30,61",
            "2,15",
            "150 tırtıl",
            "Bakır ve nikel",
        ),
        (
            "1",
            "1 USD",
            "8,10",
            "26,49",
            "2",
            "Yazılı",
            "Bakır, çinko, manganez ve nikel",
        ),
    ]:
        add(
            sid,
            value,
            label,
            US_COINS,
            grams,
            diameter,
            metal,
            edge=edge,
            thickness=thickness,
        )
    sid = pack.group(
        "CA",
        "coins",
        "Kanada doları · Madeni paralar",
        CA_COINS,
        coin=True,
        description="Seçilmiş fiziksel özellikler. Önceki yıllarda aynı kupürün ölçüsü veya alaşımı değişebilir.",
    )
    for value, slug, grams, diameter, thickness, metal in [
        ("0.01", "1-cent", "2,35", "19,05", "1,45", "Bakır kaplı çelik"),
        ("0.05", "5-cents", "3,95", "21,2", "1,76", "Çelik, bakır ve nikel"),
        ("0.10", "10-cents", "1,75", "18,03", "1,22", "Çelik, bakır ve nikel"),
        ("0.25", "25-cents", "4,4", "23,88", "1,58", "Çelik, bakır ve nikel"),
        ("0.50", "50-cents", "6,9", "27,13", "1,95", "Çelik, bakır ve nikel"),
        ("1", "1-dollar", "6,27", "26,5", "1,95", "Pirinç kaplı çelik"),
        (
            "2",
            "2-dollars",
            "6,92",
            "28",
            "1,75",
            "Nikel kaplı çelik ve pirinç kaplı alüminyum bronz",
        ),
    ]:
        label = slug.split("-")[0] + " cent · CAD" if "cent" in slug else value + " CAD"
        penny = value == "0.01"
        add(
            sid,
            value,
            label,
            CA_COINS + "/" + slug,
            grams,
            diameter,
            metal,
            thickness=thickness,
            note="Dağıtım 2013’te sona erdi. Geçerliliği sürüyor." if penny else "",
            ref="https://www.mint.ca/en/faq" if penny else None,
        )


def document():
    pack = Pack()
    for populate in (canada, japan, usa, coins):
        populate(pack)
    return pack.data


def install(store):
    if store.get_setting("world1", ""):
        return
    with TemporaryDirectory() as tmp:
        p = Path(tmp) / "world1.json"
        p.write_text(json.dumps(document(), ensure_ascii=False), encoding="utf8")
        store.import_catalog(p)
    store.set_setting("world1", "1")
