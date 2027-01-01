"""Offline starter data. Scope: denominations, not individual printings."""

from decimal import Decimal
import json
from pathlib import Path
from tempfile import TemporaryDirectory

AZ = "https://cbar.az/page-28/currency-in-circulation?language=en"
TR = "https://tcmb.gov.tr/wps/wcm/connect/TR/TCMB%2BTR/Main%2BMenu/Banknotlar/Cumhuriyet%2BDonemi%2BBanknotlari/Emisyon%2BGruplari/"
EU = "https://www.ecb.europa.eu/euro/banknotes/current/html/index.en.html"


def seed(store):
    from .expansion import expand

    initial(store)
    expand(store)
    reforms(store)
    from .turkey import install

    install(store)
    from .world import install as install_world

    install_world(store)
    from .neighbors import install as install_neighbors

    install_neighbors(store)
    from .eurasia import install as install_eurasia

    install_eurasia(store)
    from .balkans import install as install_balkans

    install_balkans(store)
    from .global_pack import install as install_global

    install_global(store)
    from .global_pack2 import install as install_global2

    install_global2(store)
    from .coins_pack import install as install_coins

    install_coins(store)
    from .coins_pack2 import install as install_coins2

    install_coins2(store)
    from .technical_pack import install as install_technical

    install_technical(store)
    from .technical_pack2 import install as install_technical2

    install_technical2(store)


def initial(store):
    if store.get_setting("starter1", ""):
        return
    doc = dict(schema=1, countries=[], currencies=[], series=[], variants=[])
    for code, name in [("AZ", "Azerbaycan"), ("TR", "Türkiye"), ("EU", "Euro Bölgesi")]:
        doc["countries"].append(
            dict(id="m-" + code, name=name, iso2=code if code != "EU" else None)
        )
    for code, name in [
        ("AZN", "Manat"),
        ("Q", "Qəpik"),
        ("YTL", "Yeni Türk lirası"),
        ("TRY", "Türk lirası"),
        ("EUR", "Euro"),
    ]:
        doc["currencies"].append(
            dict(
                id="m-" + code,
                name=name,
                code=code if code not in ("Q", "YTL") else None,
            )
        )
    for key, country, unit, title, year, values, url, issuer in [
        (
            "az",
            "AZ",
            "AZN",
            "AZN · güncel kupür grubu",
            2006,
            [1, 5, 10, 20, 50, 100, 200],
            AZ,
            "Azərbaycan Mərkəzi Bankı",
        ),
        (
            "q",
            "AZ",
            "Q",
            "Manatın alt birimi · 100 qəpik",
            2006,
            [1, 3, 5, 10, 20, 50],
            AZ,
            "Azərbaycan Mərkəzi Bankı",
        ),
        (
            "e8",
            "TR",
            "YTL",
            "E8 · Yeni Türk lirası",
            2005,
            [1, 5, 10, 20, 50, 100],
            TR,
            "TCMB",
        ),
        (
            "e9",
            "TR",
            "TRY",
            "E9 · Türk lirası",
            2009,
            [5, 10, 20, 50, 100, 200],
            TR,
            "TCMB",
        ),
        (
            "first",
            "EU",
            "EUR",
            "Birinci seri",
            2002,
            [5, 10, 20, 50, 100, 200, 500],
            EU,
            "Eurosystem",
        ),
        (
            "europa",
            "EU",
            "EUR",
            "Europa serisi",
            2013,
            [5, 10, 20, 50, 100, 200],
            EU,
            "Eurosystem",
        ),
    ]:
        src = dict(source_url=url, checked_on="2026-12-22")
        sid = "m-" + key
        doc["series"].append(
            dict(
                id=sid,
                country_id="m-" + country,
                currency_id="m-" + unit,
                title=title,
                start_year=year,
                issuer=issuer,
                kind="coin" if key == "q" else "banknote",
                description="Kupür düzeyi. Tasarım ve baskı varyantları eksiktir. Başlangıç yılı her kupürün ihraç yılı olmayabilir.",
                **src,
            )
        )
        for n in values:
            dates = (
                dict(
                    legal_from="2005-01-01",
                    issue_date="2005-01-01",
                    legal_until="2009-12-31",
                    exchange_until="2019-12-31",
                )
                if key == "e8"
                else {}
            )
            doc["variants"].append(
                dict(
                    id=f"{sid}-{n}",
                    series_id=sid,
                    denomination=str(n),
                    title=f"{n} {unit if unit != 'Q' else 'qəpik'}",
                    status_evidence="withdrawn" if dates else "current",
                    **dates,
                    **src,
                )
            )
    with TemporaryDirectory() as d:
        p = Path(d) / "atlas.json"
        p.write_text(json.dumps(doc), encoding="utf8")
        store.import_catalog(p)
    store.set_setting("starter1", "1")


def summary(rows, ident=None):
    values = sorted({Decimal(r["denomination"]) for r in rows})
    owned = {Decimal(r["denomination"]) for r in rows if r["owned"]}
    current = next((Decimal(r["denomination"]) for r in rows if r["id"] == ident), None)
    active = [r for r in rows if not r.get("excluded")]
    goals = {Decimal(r["denomination"]) for r in active}
    completed = {Decimal(r["denomination"]) for r in active if r["owned"]}
    return dict(
        goals=len(goals),
        completed=len(completed),
        missing=len(goals - completed),
        percent=round(100 * len(completed) / len(goals)) if goals else None,
        targets=len(active),
        variants_owned=sum(bool(r["owned"]) for r in active),
        count=len(values),
        owned=len(owned),
        position=values.index(current) + 1 if current is not None else 0,
        line="   ".join(("✓ " if x in owned else "") + str(x) for x in values),
    )


def reforms(store):
    if store.get_setting("periods1", ""):
        return
    tr = "https://tcmb.gov.tr/wps/wcm/connect/TR/TCMB%2BTR/Main%2BMenu/Banka%2BHakkinda/Tarihce/"
    az = "https://www.cbar.az/page-4/history?language=en"
    doc = dict(
        schema=1,
        currencies=[dict(id="m-AZM", name="Eski manat", code="AZM")],
        periods=[],
    )
    for country, code, start, end, next_code, factor, subunit, url in [
        ("TR", "YTL", "2005-01-01", "2008-12-31", "TRY", "1", "Yeni kuruş", tr),
        ("TR", "TRY", "2009-01-01", None, None, None, "Kuruş", tr),
        ("AZ", "AZM", "1992-08-15", "2006-12-31", "AZN", "5000", None, az),
        ("AZ", "AZN", "2006-01-01", None, None, None, "Qəpik", az),
    ]:
        doc["periods"].append(
            dict(
                id="period-" + code,
                country_id="m-" + country,
                currency_id="m-" + code,
                start=start,
                end=end,
                successor_id="m-" + next_code if next_code else None,
                factor=factor,
                subunit=subunit,
                source_url=url,
                checked_on="2026-12-22",
            )
        )
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "reforms.json"
        path.write_text(json.dumps(doc), encoding="utf8")
        store.import_catalog(path)
    store.set_setting("periods1", "1")
