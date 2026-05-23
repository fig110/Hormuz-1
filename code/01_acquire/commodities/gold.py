"""
Fetcher: Gold daily via COMEX gold futures (Yahoo Finance).

Acquisition pivot from Phase 0 plan: FRED `GOLDAMGBD228NLBM` (LBMA AM
fixing) has been **discontinued** by FRED with no replacement — the
series returns HTTP 404 (verified 2026-05-24). The closest free daily
proxy is COMEX gold futures via Yahoo Finance.

Ticker: yfinance `GC=F` (COMEX Gold Futures continuous front-month).
This is a settlement-proxy (CME publishes daily settlement openly).
License: Yahoo Finance gratis-not-libre.

Output: data/raw/commodities/gold_daily.parquet

Note: The paywalled Morgan Stanley publication (used by Phase 0 Claim 1
for the −13% / −14.5% question) is a PI-handled action and is NOT
pursued here. The COMEX gold series is sufficient for the Phase 3
cross-sectional dose-response — the gold β is the load-bearing
not-load-bearing-cosmetic distinction from the Operating Doctrine §7.
"""
from _helpers import (fetch_yfinance_daily, write_artifact, write_sidecar,
                       register_in_manifest, summarize)

TICKER = "GC=F"
DATASET_ID = "gold_daily_comex"
ARTIFACT_ID = "gold_daily_comex"
SOURCE_URL = f"https://finance.yahoo.com (via yfinance {TICKER}, interval=1d)"


def main() -> int:
    print(f"Fetching yfinance {TICKER} (COMEX gold front-month daily)...")
    print("  (Phase-0 FRED GOLDAMGBD228NLBM is discontinued — pivoting to COMEX proxy)")
    df = fetch_yfinance_daily(TICKER, start="2022-01-01")
    parquet = write_artifact(df, "gold_daily")
    write_sidecar(parquet, ARTIFACT_ID,
                  sources=[{"source": f"yfinance:{TICKER}",
                            "sha256": "n/a (live endpoint)",
                            "role": "COMEX gold front-month futures daily, USD/oz"}],
                  producer_script="code/01_acquire/commodities/gold.py")
    h = register_in_manifest(parquet, DATASET_ID, SOURCE_URL,
        intended_use=("Daily COMEX gold futures continuous front-month (yfinance "
                      "GC=F). Pivot from Phase 0 plan: FRED GOLDAMGBD228NLBM is "
                      "discontinued. CME gold settlement is publicly available and "
                      "is used as the daily proxy. Phase 3 cross-sectional outcome — "
                      "gold β anchors the low-Hormuz-exposure end of the design."),
        license_note=("Yahoo Finance gratis-not-libre; the underlying COMEX "
                      "settlement is publicly listed by CME. Proxy use ratified "
                      "per Phase 0 Decision B."))
    print(f"  sha256={h[:16]}...")
    summarize("gold (COMEX proxy)", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
