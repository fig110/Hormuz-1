"""
Fetcher: CBOT wheat front-month daily via Yahoo Finance.

Ticker: yfinance `ZW=F` (CBOT Wheat Futures continuous front-month, cents/bu).
License: Yahoo Finance gratis-not-libre.

Output: data/raw/commodities/cbot_wheat_daily.parquet
"""
from _helpers import (fetch_yfinance_daily, write_artifact, write_sidecar,
                       register_in_manifest, summarize)

TICKER = "ZW=F"
DATASET_ID = "cbot_wheat_daily_yfinance"
ARTIFACT_ID = "cbot_wheat_daily_yfinance"
SOURCE_URL = f"https://finance.yahoo.com (via yfinance {TICKER}, interval=1d)"


def main() -> int:
    print(f"Fetching yfinance {TICKER} (CBOT wheat daily)...")
    df = fetch_yfinance_daily(TICKER, start="2022-01-01")
    parquet = write_artifact(df, "cbot_wheat_daily")
    write_sidecar(parquet, ARTIFACT_ID,
                  sources=[{"source": f"yfinance:{TICKER}",
                            "sha256": "n/a (live Yahoo endpoint)",
                            "role": "CBOT wheat front-month daily, cents/bu"}],
                  producer_script="code/01_acquire/commodities/cbot_wheat.py")
    h = register_in_manifest(parquet, DATASET_ID, SOURCE_URL,
        intended_use=("Daily CBOT wheat front-month (Yahoo ZW=F); food-grain "
                      "outcome for the cross-sectional dose-response (Phase 3). "
                      "Wheat's Hormuz transit share is low so its β should be "
                      "modest, anchoring the low end of the cross-sectional curve."),
        license_note=("Yahoo Finance gratis-not-libre; replication-package note "
                      "extends the Appendix A §A.6 STOXX 600 caveat to ZW=F."))
    print(f"  sha256={h[:16]}...")
    summarize("cbot_wheat", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
