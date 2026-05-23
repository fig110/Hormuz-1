"""
Fetcher: ICE Dutch TTF natural gas futures daily via Yahoo Finance.

Ticker: yfinance `TTF=F` (ICE Dutch TTF Natural Gas Calendar Month front).
License: Yahoo Finance gratis-not-libre; replication-package note matches
the existing Appendix A §A.6 STOXX caveat.

Output: data/raw/commodities/ttf_daily.parquet

Why Yahoo: the underlying ICE settlement is published on ICE's paid
website, but Yahoo redistributes daily closes for the calendar-month
contract under the `TTF=F` ticker. This is the same access tier used
elsewhere in the inherited pipeline (STOXX 600, MOVE).
"""
from _helpers import (fetch_yfinance_daily, write_artifact, write_sidecar,
                       register_in_manifest, summarize)

TICKER = "TTF=F"
DATASET_ID = "ttf_daily_yfinance"
ARTIFACT_ID = "ttf_daily_yfinance"
SOURCE_URL = f"https://finance.yahoo.com (via yfinance {TICKER}, interval=1d)"


def main() -> int:
    print(f"Fetching yfinance {TICKER} (Dutch TTF daily)...")
    df = fetch_yfinance_daily(TICKER, start="2022-01-01")
    parquet = write_artifact(df, "ttf_daily")
    write_sidecar(parquet, ARTIFACT_ID,
                  sources=[{"source": f"yfinance:{TICKER}",
                            "sha256": "n/a (live Yahoo endpoint)",
                            "role": "ICE Dutch TTF natural gas front-month, €/MWh"}],
                  producer_script="code/01_acquire/commodities/ttf.py")
    h = register_in_manifest(parquet, DATASET_ID, SOURCE_URL,
        intended_use=("Daily ICE Dutch TTF natural gas front-month (Yahoo TTF=F); "
                      "European leg of the within-commodity gas placebo "
                      "(Phase 3); Phase 0 Claim 4 backing dataset."),
        license_note=("Yahoo Finance gratis-not-libre; replication-package note "
                      "extends the Appendix A §A.6 STOXX 600 caveat to TTF=F."))
    print(f"  sha256={h[:16]}...")
    summarize("ttf", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
