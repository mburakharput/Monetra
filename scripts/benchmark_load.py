"""Synthetic 1,000 and 10,000 item load benchmark for Monetra local storage."""

from __future__ import annotations

from pathlib import Path
import tempfile
import time
import tracemalloc

from monetra.catalog import seed
from monetra.storage import Store


def measure(label, fn):
    start = time.perf_counter()
    result = fn()
    elapsed_ms = (time.perf_counter() - start) * 1000
    print(f"  {label:<28} {elapsed_ms:8.1f} ms")
    return result, elapsed_ms


def run_benchmark(count: int):
    print(f"\n=== Benchmark: {count:,} kayıt ===")
    tracemalloc.start()
    with tempfile.TemporaryDirectory() as tmp:
        db = Store(Path(tmp) / "bench.sqlite3")
        seed(db)
        catalog = db.index()
        countries = ["Türkiye", "Azerbaycan", "Euro Bölgesi", "Japonya", "ABD"]
        currencies = ["Türk lirası", "Manat", "Euro", "Yen", "Dolar"]
        denominations = ["1", "5", "10", "20", "50", "100"]

        def insert_all():
            with db.connect() as conn:
                for i in range(count):
                    c_idx = i % len(countries)
                    d_val = denominations[i % len(denominations)]
                    kind = "coin" if i % 5 == 0 else "banknote"
                    year = 1980 + (i % 46)
                    conn.execute(
                        """INSERT INTO item(
                            id, variant_id, country, currency, denomination, kind,
                            year, quantity, condition, notes, created_on, serial, mint, method, acquired
                        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (
                            f"bench-{i}",
                            None,
                            countries[c_idx],
                            currencies[c_idx],
                            d_val,
                            kind,
                            year,
                            1 + (i % 3),
                            "UNC" if i % 4 == 0 else "XF",
                            f"Sentetik performans kaydı #{i}",
                            "2026-12-27",
                            f"S{i:06d}" if i % 2 == 0 else "",
                            "İstanbul" if c_idx == 0 else "",
                            "Test",
                            "2026-12-27",
                        ),
                    )
                    if i % 3 == 0:
                        conn.execute(
                            """INSERT INTO valuation(
                                item_id, kind, amount, currency, dated, source, grade_at_date, grade_note
                            ) VALUES (?,?,?,?,?,?,?,?)""",
                            (
                                f"bench-{i}",
                                "estimate",
                                str(10 + (i % 200)),
                                "TRY",
                                "2026-12-27",
                                "Sentetik tahmin",
                                "UNC",
                                "",
                            ),
                        )

        measure("Toplu ekleme (SQLite)", insert_all)
        measure("items() tam liste", lambda: db.items())
        measure("items('türkiye 20')", lambda: db.items("türkiye 20"))
        measure("items('S00050')", lambda: db.items("S00050"))
        measure("items(sort='year')", lambda: db.items(sort="year"))
        measure("stats() toplamlar", lambda: db.stats())
        measure("index() katalog + sahiplik", lambda: db.index())
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        print(f"  {'Tepe Python bellek':<28} {peak_bytes / (1024 * 1024):8.2f} MB")
        print(f"  {'Katalog varyant sayısı':<28} {len(catalog):8d}")


if __name__ == "__main__":
    for size in (1000, 10000):
        run_benchmark(size)
