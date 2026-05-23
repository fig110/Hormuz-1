"""
Fetcher: Iron Ore 62% Fe daily via Yahoo Finance.

Acquisition pivot from Phase 0 plan: `FEF=F` (SGX FEF) is not retrievable
from yfinance / stooq in this environment (empty / 0-byte responses).
NYMEX `TIO=F` (TSI Iron Ore 62% Fe CFR China) is the working alternative
— same underlying physical assessment (CFR China 62% Fe), CME-cleared,
publicly settled.

Ticker: yfinance `TIO=F` (NYMEX TSI Iron Ore 62% Fe CFR China Index).
License: Yahoo Finance gratis-not-libre.

Output: data/raw/commodities/iron_ore_daily.parquet
"""
from _helpers import (fetch_yfinance_daily, write_artifact, write_sidecar,
                       register_in_manifest, summarize)

TICKER = "TIO=F"
DATASET_ID = "iron_ore_daily_proxy"
ARTIFACT_ID = "iron_ore_daily_proxy"
SOURCE_URL = f"https://finance.yahoo.com (via yfinance {TICKER}, interval=1d)"


def main() -> int:
    print(f"Fetching yfinance {TICKER} (NYMEX TSI Iron Ore 62% Fe CFR China)...")
    print("  (Phase-0 SGX FEF=F is not retrievable from this environment — pivoting to NYMEX TIO=F)")
    df = fetch_yfinance_daily(TICKER, start="2022-01-01")
    parquet = write_artifact(df, "iron_ore_daily")
    write_sidecar(parquet, ARTIFACT_ID,
                  sources=[{"source": f"yfinance:{TICKER}",
                            "sha256": "n/a (live endpoint)",
                            "role": "NYMEX TSI Iron Ore 62% Fe CFR China futures daily"}],
                  producer_script="code/01_acquire/commodities/iron_ore.py")
    h = register_in_manifest(parquet, DATASET_ID, SOURCE_URL,
        intended_use=("Daily NYMEX TSI Iron Ore 62% Fe CFR China futures (yfinance "
                      "TIO=F). Pivot from Phase 0 plan SGX FEF (which returned 0 "
                      "rows from yfinance and stooq in this environment). Both "
                      "contracts price the same underlying physical assessment "
                      "(62% Fe CFR China); the CME-cleared TIO is the working "
                      "free proxy. Low-Hormuz-exposure industrial outcome for "
                      "the Phase 3 cross-section."),
        license_note=("Yahoo Finance gratis-not-libre; underlying CME-cleared "
                      "settlement is publicly listed. Proxy use ratified per "
                      "Phase 0 Decision B."))
    print(f"  sha256={h[:16]}...")
    summarize("iron_ore", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
