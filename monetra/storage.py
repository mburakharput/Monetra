"""Local catalog and personal inventory. The first schema is versioned."""

from __future__ import annotations

from contextlib import contextmanager, nullcontext
from datetime import date
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import sqlite3
import uuid

SCHEMA = """
CREATE TABLE country (
 id TEXT PRIMARY KEY, name TEXT NOT NULL, iso2 TEXT
);
CREATE TABLE currency (
 id TEXT PRIMARY KEY, name TEXT NOT NULL, code TEXT, symbol TEXT
);
CREATE TABLE series (
 id TEXT PRIMARY KEY, country_id TEXT NOT NULL REFERENCES country(id),
 currency_id TEXT NOT NULL REFERENCES currency(id), title TEXT NOT NULL,
 kind TEXT NOT NULL CHECK(kind IN ('banknote','coin')), issuer TEXT,
 start_year INTEGER, end_year INTEGER, source_url TEXT NOT NULL,
 checked_on TEXT NOT NULL, coverage TEXT NOT NULL CHECK(coverage IN ('partial','complete')),
 description TEXT NOT NULL DEFAULT ''
);
CREATE TABLE variant (
 id TEXT PRIMARY KEY, series_id TEXT NOT NULL REFERENCES series(id),
 denomination TEXT NOT NULL, title TEXT NOT NULL, issue_date TEXT,
 legal_from TEXT, legal_until TEXT, exchange_until TEXT,
 status_evidence TEXT NOT NULL DEFAULT 'unknown' CHECK(status_evidence IN ('current','withdrawn','unknown')),
 source_url TEXT NOT NULL, checked_on TEXT NOT NULL,
 description TEXT NOT NULL DEFAULT '', catalog_number TEXT,
 UNIQUE(series_id,id)
);
CREATE TABLE item (
 id TEXT PRIMARY KEY, variant_id TEXT REFERENCES variant(id),
 country TEXT NOT NULL, currency TEXT NOT NULL, denomination TEXT NOT NULL,
 kind TEXT NOT NULL CHECK(kind IN ('banknote','coin')), year INTEGER,
 quantity INTEGER NOT NULL CHECK(quantity > 0), condition TEXT NOT NULL,
 notes TEXT NOT NULL, front_path TEXT, back_path TEXT,
 front_preview TEXT, back_preview TEXT,
 created_on TEXT NOT NULL
);
CREATE TABLE valuation (
 id INTEGER PRIMARY KEY, item_id TEXT NOT NULL REFERENCES item(id) ON DELETE CASCADE,
 kind TEXT NOT NULL CHECK(kind IN ('purchase','estimate')),
 amount TEXT NOT NULL, currency TEXT NOT NULL, dated TEXT NOT NULL,
 source TEXT NOT NULL
);
CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE INDEX idx_items_search ON item(country,currency,kind,year);
CREATE INDEX idx_items_variant ON item(variant_id);
CREATE INDEX idx_variant_series ON variant(series_id);
CREATE INDEX idx_valuation_item ON valuation(item_id,kind,id);
PRAGMA user_version=1;
"""


def decimal_text(value, *, allow_zero=False):
    try:
        number = Decimal(str(value).replace(",", ".").strip())
    except (InvalidOperation, ValueError):
        raise ValueError("Geçerli bir sayı girin.") from None
    if not number.is_finite() or number < 0 or (number == 0 and not allow_zero):
        raise ValueError("Geçerli, pozitif bir değer girin.")
    if number.adjusted() > 17 or number.as_tuple().exponent < -8:
        raise ValueError("Sayı çok büyük veya çok hassas.")
    return format(number.normalize(), "f") if number else "0"


def required(value, field, limit=200):
    text = str(value or "").strip()
    if not text or len(text) > limit:
        raise ValueError(f"{field} alanı zorunludur (en fazla {limit} karakter).")
    return text


def optional_date(value):
    if not value:
        return None
    return date.fromisoformat(str(value)).isoformat()


def source_url(value):
    from urllib.parse import urlparse

    value = required(value, "Kaynak adresi", 2048)
    u = urlparse(value)
    if u.scheme not in ("http", "https") or not u.hostname or u.username or u.password:
        raise ValueError("Kaynak adresi geçerli bir HTTP(S) adresi olmalıdır.")
    return value


def legal_status(variant, as_of=None):
    """Unknown is never silently promoted to current."""
    today = as_of or date.today()
    start = optional_date(variant.get("legal_from"))
    end = optional_date(variant.get("legal_until"))
    if start and today < date.fromisoformat(start):
        return "Henüz tedavülde değil"
    if variant.get("collectible"):
        return "Sadece koleksiyonluk"
    if start and end and start <= today.isoformat() <= end:
        return "Tedavülde"
    # legal_until means last legal tender day (inclusive).
    if end and today > date.fromisoformat(end):
        exchange = optional_date(variant.get("exchange_until"))
        return (
            "Tedavülden kalkmış · değiştirilebilir"
            if exchange and today <= date.fromisoformat(exchange)
            else "Tedavülden kalkmış"
        )
    checked = optional_date(variant.get("checked_on"))
    if checked and today == date.fromisoformat(checked):
        return {"current": "Tedavülde", "withdrawn": "Tedavülden kalkmış"}.get(
            variant.get("status_evidence"), "Doğrulanmadı"
        )
    if (
        checked
        and today.isoformat() > checked
        and variant.get("status_evidence") in ("current", "withdrawn")
    ):
        return (
            (
                "Tedavülde"
                if variant["status_evidence"] == "current"
                else "Tedavülden kalkmış"
            )
            + " ("
            + checked
            + ")"
        )
    return (
        "Durum yeniden doğrulanmalı"
        if variant.get("status_evidence") != "unknown"
        else "Doğrulanmadı"
    )


class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                db.executescript("BEGIN;\n" + SCHEMA + "\nCOMMIT;")
                # Schema one was installed above.
            elif version not in (1, 2, 3, 4, 5):
                raise RuntimeError(
                    "Desteklenmeyen veritabanı sürümü; veri değiştirilmedi."
                )

            if version < 2:
                db.executescript("""BEGIN;
                ALTER TABLE item ADD COLUMN serial TEXT DEFAULT '';
                ALTER TABLE item ADD COLUMN mint TEXT DEFAULT '';
                ALTER TABLE item ADD COLUMN acquired TEXT DEFAULT '';
                ALTER TABLE item ADD COLUMN method TEXT DEFAULT '';
                CREATE TABLE wish(variant_id TEXT PRIMARY KEY REFERENCES variant(id), budget TEXT, priority TEXT, notes TEXT);
                CREATE TABLE rate(code TEXT, dated TEXT, amount TEXT, source TEXT, PRIMARY KEY(code,dated));
                PRAGMA user_version=2;
                COMMIT;""")

            if version < 3:
                db.executescript("""BEGIN;
                CREATE TABLE detail(variant_id TEXT PRIMARY KEY REFERENCES variant(id), metadata TEXT NOT NULL,
                    front TEXT, back TEXT, license TEXT, credit TEXT, source_url TEXT NOT NULL);
                PRAGMA user_version=3;
                COMMIT;""")

            if version < 4:
                db.executescript("""BEGIN;
                CREATE TABLE photo(item_id TEXT NOT NULL REFERENCES item(id) ON DELETE CASCADE, original TEXT NOT NULL, preview TEXT NOT NULL, captured TEXT, PRIMARY KEY(item_id,original));
                PRAGMA user_version=4;
                COMMIT;""")

        from .schema import engine_for, migrate

        self.engine = engine_for(self.path)
        migrate(self.engine)

    def exclude(self, ident, value):
        with self.connect() as db:
            if not db.execute(
                "UPDATE variant SET excluded=? WHERE id=?", (int(bool(value)), ident)
            ).rowcount:
                raise ValueError("Varyant bulunamadı.")

    def periods(self):
        with self.connect() as db:
            return [
                dict(row)
                for row in db.execute(
                    """SELECT p.*,c.name country,u.name currency,u.code,u.symbol,n.name successor FROM currency_period p JOIN country c ON c.id=p.country_id JOIN currency u ON u.id=p.currency_id LEFT JOIN currency n ON n.id=p.successor_id ORDER BY c.name,p.start"""
                )
            ]

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def get_setting(self, key, default):
        with self.connect() as db:
            row = db.execute(
                "SELECT value FROM settings WHERE key=?", (key,)
            ).fetchone()
            return row[0] if row else default

    def set_setting(self, key, value):
        with self.connect() as db:
            db.execute(
                "INSERT INTO settings VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, value),
            )

    def save_item(self, data, *, transaction=None):
        ident = data.get("id") or str(uuid.uuid4())
        kind = data.get("kind")
        if kind not in ("banknote", "coin"):
            raise ValueError("Para türünü seçin.")
        year = int(data["year"]) if str(data.get("year") or "").strip() else None
        if year is not None and not 1 <= year <= 9999:
            raise ValueError("Yıl 1–9999 aralığında olmalıdır.")
        quantity = int(data.get("quantity", 1))
        if not 1 <= quantity <= 1000000:
            raise ValueError("Adet 1–1.000.000 olmalıdır.")
        values = {
            "id": ident,
            "variant_id": data.get("variant_id") or None,
            "country": required(data.get("country"), "Ülke"),
            "currency": required(data.get("currency"), "Para birimi"),
            "denomination": decimal_text(data.get("denomination")),
            "kind": kind,
            "year": year,
            "quantity": quantity,
            "condition": str(data.get("condition") or "Belirtilmedi")[:80],
            "notes": str(data.get("notes") or "")[:10000],
            **{
                key: data.get(key) or None
                for key in ("front_path", "back_path", "front_preview", "back_preview")
            },
            "serial": str(data.get("serial") or "").strip(),
            "mint": str(data.get("mint") or "").strip(),
            "method": str(data.get("method") or "").strip(),
            "acquired": optional_date(data.get("acquired")) or "",
            "created_on": date.today().isoformat(),
        }
        if values["serial"] and quantity != 1:
            raise ValueError("Seri numaralı örnek için adet 1 olmalı.")
        with self.connect() if transaction is None else nullcontext(transaction) as db:
            if values["variant_id"]:
                v = db.execute(
                    """SELECT v.denomination,s.kind,c.name AS country,u.name AS currency
                FROM variant v JOIN series s ON s.id=v.series_id JOIN country c ON c.id=s.country_id
                JOIN currency u ON u.id=s.currency_id WHERE v.id=?""",
                    (values["variant_id"],),
                ).fetchone()
                if not v or any(
                    values[k] != v[k]
                    for k in ("denomination", "kind", "country", "currency")
                ):
                    raise ValueError("Kişisel kayıt katalog varyantıyla uyuşmuyor.")
            if (
                values["serial"]
                and db.execute(
                    "SELECT 1 FROM item WHERE serial=? AND country=? AND currency=? AND denomination=? AND id<>?",
                    (
                        values["serial"],
                        values["country"],
                        values["currency"],
                        values["denomination"],
                        ident,
                    ),
                ).fetchone()
            ):
                raise ValueError("Bu seri numarası zaten kayıtlı.")
            if values["variant_id"]:
                db.execute(
                    "DELETE FROM wish WHERE variant_id=?", (values["variant_id"],)
                )
            keys = list(values)
            update = ",".join(
                f"{k}=excluded.{k}" for k in keys if k not in ("id", "created_on")
            )
            db.execute(
                f"INSERT INTO item ({','.join(keys)}) VALUES ({','.join('?' for _ in keys)}) ON CONFLICT(id) DO UPDATE SET {update}",
                tuple(values.values()),
            )
            for f in data.get("added", []):
                db.execute("INSERT OR IGNORE INTO photo VALUES (?,?,?,?)", (ident, *f))
            for original in data.get("removed", []):
                db.execute(
                    "DELETE FROM photo WHERE item_id=? AND original=?",
                    (ident, original),
                )
        return ident

    def photos(self, ident):
        with self.connect() as db:
            return [
                dict(row)
                for row in db.execute(
                    "SELECT * FROM photo WHERE item_id=? ORDER BY rowid", (ident,)
                )
            ]

    def items(self, search="", kind="all", sort="new"):
        sort_sql = {
            "new": "created_on DESC, rowid DESC",
            "country": "country COLLATE NOCASE,currency,CAST(denomination AS REAL)",
            "year": "year IS NULL,year DESC",
            "denomination": "CAST(denomination AS REAL)",
        }.get(sort, "created_on DESC,rowid DESC")
        with self.connect() as db:
            rows = [
                dict(r) for r in db.execute("SELECT * FROM item ORDER BY " + sort_sql)
            ]
        words = search.casefold().split()
        return [
            r
            for r in rows
            if (kind == "all" or r["kind"] == kind)
            and all(
                w
                in " ".join(
                    str(r[k] or "")
                    for k in (
                        "country",
                        "currency",
                        "denomination",
                        "year",
                        "notes",
                        "mint",
                        "serial",
                        "condition",
                    )
                ).casefold()
                for w in words
            )
        ]

    def delete_item(self, ident):
        with self.connect() as db:
            db.execute("DELETE FROM item WHERE id=?", (ident,))

    def add_valuation(
        self, item_id, kind, amount, currency, source, dated=None, grade_note=""
    ):
        if kind not in ("purchase", "estimate"):
            raise ValueError("Geçersiz değerleme türü.")
        with self.connect() as db:
            db.execute(
                "INSERT INTO valuation(item_id,kind,amount,currency,dated,source,grade_at_date,grade_note) VALUES(?,?,?,?,?,?,(SELECT condition FROM item WHERE id=?),?)",
                (
                    item_id,
                    kind,
                    decimal_text(amount, allow_zero=True),
                    required(currency, "Para birimi", 10).upper(),
                    optional_date(dated) or date.today().isoformat(),
                    required(source, "Kaynak", 1000),
                    item_id,
                    str(grade_note).strip()[:500],
                ),
            )

    def stats(self):
        with self.connect() as db:
            r = dict(
                db.execute("""SELECT COUNT(DISTINCT lower(country)) AS countries,
                COALESCE(SUM(CASE WHEN kind='banknote' THEN quantity ELSE 0 END),0) AS banknotes,
                COALESCE(SUM(CASE WHEN kind='coin' THEN quantity ELSE 0 END),0) AS coins,
                COALESCE(SUM(quantity),0) AS total FROM item""").fetchone()
            )
        with self.connect() as db:
            rates = {
                v["code"]: v["amount"]
                for v in db.execute("SELECT * FROM rate ORDER BY dated")
            }
            rates["TRY"] = "1"
            base = self.get_setting("base", "TRY")
            r["base"] = base
            r["rate_dates"] = {
                v["code"]: v["dated"]
                for v in db.execute("SELECT code,dated FROM rate ORDER BY dated")
            }
            for kind in ("purchase", "estimate"):
                total = Decimal(0)
                count = 0
                for v in db.execute(
                    """SELECT i.quantity,v.* FROM item i JOIN valuation v ON v.id=(SELECT id FROM valuation WHERE item_id=i.id AND kind=? ORDER BY dated DESC,id DESC LIMIT 1)""",
                    (kind,),
                ):
                    if v["currency"] == base:
                        total += Decimal(v["amount"]) * v["quantity"]
                        count += v["quantity"]
                    elif v["currency"] in rates and base in rates:
                        total += (
                            Decimal(v["amount"])
                            * Decimal(rates[v["currency"]])
                            / Decimal(rates[base])
                            * v["quantity"]
                        )
                        count += v["quantity"]
                r[kind] = format(total, ".2f") if count else None
                r[kind + "_count"] = count
            r["value"], r["valued"] = r["estimate"], r["estimate_count"]
        return r

    def history(self):
        from bisect import bisect_right

        base = self.get_setting("base", "TRY")
        with self.connect() as db:
            rates = {}
            for row in db.execute("SELECT code,dated,amount FROM rate ORDER BY dated"):
                rates.setdefault(row["code"], []).append((row["dated"], row["amount"]))
            rows = [
                dict(r)
                for r in db.execute(
                    "SELECT v.*,i.country,i.currency AS unit,i.denomination FROM valuation v JOIN item i ON i.id=v.item_id ORDER BY dated DESC,v.id DESC"
                )
            ]

        for row in rows:
            row["converted"] = None
            row["rate_day"] = ""
            if row["currency"] == base:
                row["converted"] = row["amount"]
                continue
            pair = []
            for code in (row["currency"], base):
                if code == "TRY":
                    pair.append(("", Decimal(1)))
                    continue
                values = rates.get(code, [])
                idx = bisect_right(values, (row["dated"], "~"))
                if not idx:
                    break
                day, rate = values[idx - 1]
                pair.append((day, Decimal(rate)))
            if len(pair) == 2:
                row["converted"] = format(
                    Decimal(row["amount"]) * pair[0][1] / pair[1][1], ".2f"
                )
                row["rate_day"] = " / ".join(dict.fromkeys(d for d, r in pair if d))
        return rows

    def rate(self, code, amount, dated, source):
        code = required(code, "Kod", 10).upper()
        if (
            code == "TRY"
            or not dated
            or optional_date(dated) > date.today().isoformat()
        ):
            raise ValueError("Kur için yabancı birim ve geçerli tarih seçin.")
        with self.connect() as db:
            db.execute(
                "INSERT OR REPLACE INTO rate VALUES(?,?,?,?)",
                (
                    code,
                    optional_date(dated),
                    decimal_text(amount),
                    required(source, "Kaynak"),
                ),
            )

    def wish(self, ident, budget, priority, notes):
        with self.connect() as db:
            if db.execute("SELECT 1 FROM item WHERE variant_id=?", (ident,)).fetchone():
                raise ValueError("Zaten koleksiyonda.")
            db.execute(
                "INSERT OR REPLACE INTO wish VALUES(?,?,?,?)",
                (
                    ident,
                    decimal_text(budget, allow_zero=True) if budget else "",
                    priority,
                    notes,
                ),
            )

    def wishes(self):
        with self.connect() as db:
            return [
                dict(r)
                for r in db.execute(
                    "SELECT w.*,v.title,s.title AS series,c.name FROM wish w JOIN variant v ON w.variant_id=v.id JOIN series s ON s.id=v.series_id JOIN country c ON c.id=s.country_id"
                )
            ]

    def import_catalog(self, path):
        """Atomic import of provenance-bearing records, with stable IDs."""
        path = Path(path)
        if path.stat().st_size > 30_000_000:
            raise ValueError("Katalog dosyası 30 MB sınırını aşıyor.")
        doc = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(doc, dict) or doc.get("schema") != 1:
            raise ValueError("Desteklenmeyen katalog şeması.")
        columns = {
            "countries": ("country", ("id", "name", "iso2")),
            "currencies": ("currency", ("id", "name", "code", "symbol")),
            "series": (
                "series",
                (
                    "id",
                    "country_id",
                    "currency_id",
                    "title",
                    "kind",
                    "issuer",
                    "start_year",
                    "end_year",
                    "source_url",
                    "checked_on",
                    "coverage",
                    "description",
                ),
            ),
            "variants": (
                "variant",
                (
                    "id",
                    "series_id",
                    "denomination",
                    "title",
                    "issue_date",
                    "legal_from",
                    "legal_until",
                    "exchange_until",
                    "status_evidence",
                    "source_url",
                    "checked_on",
                    "description",
                    "catalog_number",
                ),
            ),
        }
        with self.connect() as db:
            for group, (table, keys) in columns.items():
                records = doc.get(group, [])
                if not isinstance(records, list):
                    raise ValueError(f"{group}: liste bekleniyor.")
                seen = set()
                for entry in records:
                    if not isinstance(entry, dict):
                        raise ValueError("Geçersiz katalog kaydı.")
                    record = {k: entry.get(k) for k in keys}
                    record["id"] = required(record["id"], "Katalog kimliği")
                    if record["id"] in seen:
                        raise ValueError("Tekrarlanan katalog kimliği.")
                    seen.add(record["id"])
                    if table in ("country", "currency"):
                        record["name"] = required(record["name"], "Ad")
                    else:
                        record["title"] = required(record["title"], "Başlık")
                        record["source_url"] = source_url(record["source_url"])
                        record["checked_on"] = optional_date(record["checked_on"])
                        if (
                            not record["checked_on"]
                            or record["checked_on"] > date.today().isoformat()
                        ):
                            raise ValueError(
                                "Geçerli kaynak kontrol tarihi zorunludur."
                            )
                        record["description"] = str(record["description"] or "")
                    if table == "variant":
                        record["denomination"] = decimal_text(record["denomination"])
                        record["status_evidence"] = (
                            record["status_evidence"] or "unknown"
                        )
                        for k in (
                            "issue_date",
                            "legal_from",
                            "legal_until",
                            "exchange_until",
                        ):
                            record[k] = optional_date(record[k])
                        if (
                            record["legal_from"]
                            and record["legal_until"]
                            and record["legal_from"] > record["legal_until"]
                        ):
                            raise ValueError("Geçerlilik tarihleri ters.")
                    if table == "series":
                        record["coverage"] = record["coverage"] or "partial"
                        for k in ("start_year", "end_year"):
                            if record[k] is not None:
                                record[k] = int(record[k])
                                if not 1 <= record[k] <= 9999:
                                    raise ValueError("Geçersiz emisyon yılı.")
                        if (
                            record["start_year"]
                            and record["end_year"]
                            and record["start_year"] > record["end_year"]
                        ):
                            raise ValueError("Emisyon yılları ters.")
                    if table == "variant":
                        if (
                            record["exchange_until"]
                            and record["legal_until"]
                            and record["exchange_until"] < record["legal_until"]
                        ):
                            raise ValueError(
                                "Değişim tarihi geçerlilik bitişinden önce olamaz."
                            )
                        if not isinstance(entry.get("collectible", False), bool):
                            raise ValueError(
                                "Koleksiyonluk alanı doğru veya yanlış olmalı."
                            )
                        if entry.get("collectible") and (
                            record["status_evidence"] != "unknown"
                            or record["legal_from"]
                            or record["legal_until"]
                        ):
                            raise ValueError(
                                "Koleksiyonluk ve yasal tedavül bilgileri çelişiyor."
                            )
                        record["collectible"] = int(entry.get("collectible", False))
                    # Never silently overwrite an existing catalog identity.
                    old = db.execute(
                        f"SELECT * FROM {table} WHERE id=?", (record["id"],)
                    ).fetchone()
                    if old:
                        if any(old[k] != record[k] for k in record):
                            raise ValueError(
                                f"Mevcut katalog kimliği farklı veri içeriyor: {record['id']}"
                            )
                        continue
                    db.execute(
                        f"INSERT INTO {table} ({','.join(record)}) VALUES ({','.join('?' for _ in record)})",
                        tuple(record.values()),
                    )
            for period in doc.get("periods", []):
                start = optional_date(period.get("start"))
                end = optional_date(period.get("end"))
                checked = optional_date(period.get("checked_on"))
                if (
                    not start
                    or (end and end < start)
                    or not checked
                    or checked > date.today().isoformat()
                ):
                    raise ValueError("Para birimi dönem tarihlerini kontrol edin.")
                successor = period.get("successor_id")
                factor = (
                    decimal_text(period["factor"])
                    if period.get("factor") is not None
                    else None
                )
                if (factor and not successor) or successor == period["currency_id"]:
                    raise ValueError("Geçersiz para birimi geçişi.")
                row = (
                    required(period.get("id"), "Dönem"),
                    period["country_id"],
                    period["currency_id"],
                    start,
                    end,
                    successor,
                    factor,
                    period.get("subunit"),
                    source_url(period.get("source_url")),
                    checked,
                )
                old = db.execute(
                    "SELECT * FROM currency_period WHERE id=?", (row[0],)
                ).fetchone()
                if old and tuple(old) != row:
                    raise ValueError("Dönem kimliği çakışıyor.")
                if not old:
                    db.execute(
                        "INSERT INTO currency_period VALUES(?,?,?,?,?,?,?,?,?,?)", row
                    )
            for extra in doc.get("details", []):
                from .images import catalog_preview

                ident = required(extra.get("variant_id"), "Varyant")
                fields = extra.get("fields", {})
                if (
                    not isinstance(fields, dict)
                    or len(fields) > 40
                    or not all(
                        isinstance(v, str) and len(v) <= 1000 for v in fields.values()
                    )
                ):
                    raise ValueError("Katalog alanları metin olmalı.")
                front, back = [
                    catalog_preview(extra.get(face)) for face in ("front", "back")
                ]
                credit = license_name = None
                if front or back:
                    credit = required(extra.get("credit"), "Görsel sahibi")
                    license_name = required(extra.get("license"), "Kullanım izni")
                db.execute(
                    "INSERT OR REPLACE INTO detail VALUES (?,?,?,?,?,?,?)",
                    (
                        ident,
                        json.dumps(fields, ensure_ascii=False),
                        front,
                        back,
                        license_name,
                        credit,
                        source_url(extra.get("source_url")),
                    ),
                )
        return len(doc.get("variants", []))

    def series(self, search="", kind="all"):
        with self.connect() as db:
            rows = [
                dict(r)
                for r in db.execute("""SELECT s.*,c.name AS country,c.iso2,u.code,u.symbol,u.name AS currency,
              (SELECT GROUP_CONCAT(title||' '||denomination,' ') FROM variant WHERE series_id=s.id) AS keywords
              FROM series s JOIN country c ON c.id=s.country_id JOIN currency u ON u.id=s.currency_id
              ORDER BY c.name,s.start_year DESC,s.title""")
            ]
        from .balkans import shared_users

        for row in rows:
            row["shared"] = " ".join(shared_users(row))
        return [
            r
            for r in rows
            if (kind == "all" or r["kind"] == kind)
            and all(
                w
                in " ".join(
                    str(r[k] or "")
                    for k in (
                        "country",
                        "currency",
                        "title",
                        "start_year",
                        "end_year",
                        "keywords",
                        "shared",
                        "code",
                        "symbol",
                        "issuer",
                    )
                ).casefold()
                for w in search.casefold().split()
            )
        ]

    def linked_series(self, variant_id):
        if not variant_id:
            return {}
        with self.connect() as db:
            row = db.execute(
                """SELECT s.*,c.name AS country,c.iso2,u.code,u.symbol,u.name AS currency
                FROM variant v JOIN series s ON s.id=v.series_id
                JOIN country c ON c.id=s.country_id JOIN currency u ON u.id=s.currency_id
                WHERE v.id=?""",
                (variant_id,),
            ).fetchone()
        if not row:
            return {}
        series = dict(row)
        variants = self.variants(series["id"])
        selected = next((v for v in variants if v["id"] == variant_id), {})
        return {**series, "variants": variants, "selected_variant": selected}

    def photo_candidates(self, variant_id):
        with self.connect() as db:
            return [dict(row) for row in db.execute(
                """SELECT front_path, back_path, front_preview, back_preview
                   FROM item WHERE variant_id=? AND
                   COALESCE(front_path, back_path, front_preview, back_preview) IS NOT NULL
                   ORDER BY created_on DESC, rowid DESC""", (variant_id,)
            )]

    def variants(self, series_id):
        from .artwork import attach

        with self.connect() as db:
            rows = [
                dict(r)
                for r in db.execute(
                    """SELECT v.*,s.kind,c.name AS country,c.iso2,u.code,u.symbol,u.name AS currency,(SELECT front_preview FROM item WHERE variant_id=v.id AND front_preview IS NOT NULL LIMIT 1) personal_preview,d.front,d.back,d.license,d.credit,d.metadata,d.source_url AS detail_url,
                COALESCE((SELECT SUM(quantity) FROM item WHERE variant_id=v.id),0) AS owned
                FROM variant v JOIN series s ON s.id=v.series_id
                JOIN country c ON c.id=s.country_id JOIN currency u ON u.id=s.currency_id
                LEFT JOIN detail d ON d.variant_id=v.id WHERE v.series_id=?""",
                    (series_id,),
                )
            ]
        for row in rows:
            row["status"] = legal_status(row)
            attach(row)
            row["facts"] = "\n".join(
                f"{key} · {value}"
                for key, value in json.loads(row["metadata"] or "{}").items()
            )
        return sorted(rows, key=lambda r: (Decimal(r["denomination"]), r["title"]))

    def index(self):
        with self.connect() as db:
            records = [
                dict(r)
                for r in db.execute("""SELECT v.*,c.name AS country,u.name AS currency,s.kind,s.title AS series,
                (SELECT SUM(quantity) FROM item WHERE variant_id=v.id) AS owned
                FROM variant v JOIN series s ON v.series_id=s.id JOIN country c ON c.id=s.country_id
                JOIN currency u ON s.currency_id=u.id ORDER BY c.name,s.start_year,CAST(v.denomination AS REAL)""")
            ]
        for row in records:
            row["status"] = legal_status(row)
            row["label"] = f"{row['country']} · {row['series']} · {row['title']}"
        return records
