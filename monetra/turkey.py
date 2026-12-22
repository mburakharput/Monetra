"""Turkish Republic issues. Dates reflect separate events in TCMB records."""

from datetime import date
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .turkey_data import ISSUES

MUSEUM = "https://sanalmuze.tcmb.gov.tr/wps/wcm/connect/sanalmuze/tr/main%2Bmenu/Emisyon%2BGruplari/emisyon%2Bgruplari/"
BANK = "https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB%2BTR/Main%2BMenu/Banknotlar/Cumhuriyet%2BDonemi%2BBanknotlari/Emisyon%2BGruplari/"
CHECK = "2026-12-22"


def document():
    data = dict(
        schema=1,
        currencies=[dict(id="m-TRL", name="Türk lirası (2005 öncesi)", code="TRL")],
        series=[],
        variants=[],
        details=[],
    )
    for group in range(1, 8):
        rows = [row for row in ISSUES if row[0] == group]
        years = [date.fromisoformat(r[3]).year for r in rows]
        sid = f"m-e{group}"
        data["series"].append(
            dict(
                id=sid,
                country_id="m-TR",
                currency_id="m-TRL",
                title=f"E{group} · {len(rows)} tertip",
                kind="banknote",
                issuer="Maliye Bakanlığı" if group == 1 else "TCMB",
                start_year=min(years),
                end_year=max(years),
                source_url=MUSEUM,
                checked_on=CHECK,
                coverage="partial",
                description="Yıllar, listedeki ilk ve son tertibin dolaşıma girişini gösterir. Tertipler ayrı izlenir.",
            )
        )
        for (
            _,
            value,
            printing,
            issue,
            withdrawn,
            expiry,
            size,
            slug,
            legal_end,
            conflict,
        ) in rows:
            ident = f"{sid}-{str(value).replace('.', '_')}-{printing.lower()}"
            label = (
                "50 kuruş"
                if value == 0.5
                else f"{value:,}".replace(",", ".") + " TL"
                if isinstance(value, int)
                else "2,50 TL"
            )
            url = (
                slug if slug.startswith("https://") else BANK + slug if slug else MUSEUM
            )
            fields = {
                "Tertip": printing,
                "Çekilme tarihi": withdrawn,
                "Zaman aşımı": expiry,
            }
            if size:
                fields["Boyut"] = size.replace("x", " × ") + " mm"
            if conflict:
                fields["Kaynak farkı"] = conflict
            data["variants"].append(
                dict(
                    id=ident,
                    series_id=sid,
                    denomination=str(value),
                    title=f"{label} · {printing}. tertip",
                    issue_date=issue,
                    legal_from=issue,
                    legal_until=legal_end,
                    exchange_until=expiry,
                    status_evidence="withdrawn",
                    source_url=url,
                    checked_on=CHECK,
                    description="Çekilme ve zorunlu tedavül bitişi ayrı tarihlerdir."
                    if legal_end
                    else "Son geçerli gün ayrıca doğrulanmadı.",
                )
            )
            data["details"].append(
                dict(variant_id=ident, source_url=MUSEUM, fields=fields)
            )
    return data


def install(store):
    if store.get_setting("tr_hist_1", ""):
        return
    doc = document()
    with TemporaryDirectory() as temp:
        p = Path(temp) / "tr.json"
        p.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf8")
        store.import_catalog(p)
    store.set_setting("tr_hist_1", "1")
