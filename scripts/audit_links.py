"""Check HTTP reachability of catalog reference URLs without downloading images."""

from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
from urllib.parse import urlsplit

import httpx

ROOT = Path(__file__).resolve().parents[1] / "monetra" / "assets" / "catalog"
DIRECT_EXT = (".jpg", ".jpeg", ".png", ".gif", ".webp")


def classify(urls: list[str]) -> str:
    if not urls:
        return "missing"
    is_direct = all(
        urlsplit(u).scheme == "https"
        and urlsplit(u).hostname != "commons.wikimedia.org"
        and urlsplit(u).path.lower().endswith(DIRECT_EXT)
        for u in urls
    )
    if is_direct and len(urls) == 2:
        return "online_pair"
    if is_direct and len(urls) == 1:
        return "single_file"
    return "external_page"


def check_url(client: httpx.Client, url: str) -> tuple[str, int | str, str]:
    try:
        resp = client.head(url, follow_redirects=True)
        if resp.status_code in (405, 403):
            with client.stream("GET", url, follow_redirects=True) as stream:
                return url, stream.status_code, stream.headers.get("content-type", "")
        return url, resp.status_code, resp.headers.get("content-type", "")
    except httpx.HTTPError as exc:
        return url, type(exc).__name__, ""


def main() -> None:
    refs = json.loads((ROOT / "references.json").read_text(encoding="utf8"))
    cats = Counter(classify(urls) for urls in refs.values())
    print("Kategori dağılımı:", dict(cats))

    unique_urls = sorted({u for urls in refs.values() for u in urls})
    print(f"Benzersiz URL sayısı: {len(unique_urls)}")

    by_host: dict[str, Counter] = {}
    failures: list[tuple[str, int | str]] = []
    headers = {"User-Agent": "Monetra-LinkAudit/0.16.0"}
    with httpx.Client(timeout=10.0, headers=headers) as client:
        with ThreadPoolExecutor(max_workers=12) as pool:
            futures = {pool.submit(check_url, client, u): u for u in unique_urls}
            for fut in as_completed(futures):
                url, status, _ctype = fut.result()
                host = urlsplit(url).hostname or "unknown"
                by_host.setdefault(host, Counter())[str(status)] += 1
                if status != 200:
                    failures.append((url, status))

    print("\nSunucu bazlı durum:")
    for host in sorted(by_host):
        print(f"  {host}: {dict(by_host[host])}")

    print(f"\n200 dışı URL sayısı: {len(failures)}")
    for url, status in sorted(failures)[:40]:
        print(f"  [{status}] {url}")
    if len(failures) > 40:
        print(f"  ... ve {len(failures) - 40} kayıt daha.")


if __name__ == "__main__":
    main()
