"""
Fetcher: iTraxx Crossover 5-year spread (Markit/IHS).

The iTraxx Crossover 5Y is the benchmark European sub-investment-grade CDS
index. Used as Block A control variable W_t (credit risk proxy).

Access situation:
  - IHS Markit requires institutional registration (non-trivial; multi-day approval)
  - S&P Global (acquired Markit) Cloudflare-protects the download pages
  - No free public API endpoint available

This script documents the access attempt and logs the failure.
It does NOT attempt workarounds or alternative sources — per project rules,
failures are logged and surfaced to the PI for decision.

If the PI decides to use a proxy (e.g., EURIBOR-OIS spread or ECB sovereign
CDS from SDW), a new fetcher should be written for that specific source.

Run: python3 code/01_acquire/itraxx.py
"""
import sys
from pathlib import Path
import requests

REPO = Path(__file__).resolve().parents[2]
LOG = REPO / "data" / "raw" / "acquisition_log.md"

HEADERS = {"User-Agent": "Mozilla/5.0 (academic research; contact aerostami@gmail.com)"}
TIMEOUT = 20

TEST_URLS = [
    "https://www.markit.com/Commentary/Get?category=Credit",
    "https://www.spglobal.com/marketintelligence/en/mi/products/creditflow-itraxx-data.html",
]

print("iTraxx Crossover: checking Markit/S&P Global access...")
blocked = True
for url in TEST_URLS:
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True)
        if r.status_code in (200, 301, 302):
            print(f"  {r.status_code} from {url} — manual inspection required (likely login wall)")
        else:
            print(f"  {r.status_code} from {url}")
    except Exception as e:
        print(f"  FAILED: {e}")

with open(LOG, "a") as f:
    f.write(
        "\n| 2026-05-04 | itraxx_crossover | "
        "IHS Markit / S&P Global iTraxx portal | "
        "Institutional registration required; Cloudflare protection on download pages | "
        "PI decision required: (1) obtain institutional access, or (2) use ECB SDW "
        "EURIBOR-OIS or sovereign CDS proxy per data-engineer-agent fallback note |\n"
    )

print("iTraxx Crossover: institutional access required. Failure logged.")
print("No data file written. See docs/acquisition_failures.md for PI decision.")
sys.exit(1)
