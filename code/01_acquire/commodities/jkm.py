"""
Fetcher: JKM (Japan-Korea Marker) LNG futures daily.

PROXY DOCUMENTATION (Phase 0 Decision B):
  The underlying *S&P Global Platts JKM assessment* is paywalled and
  redistribution-restricted. CME Group lists JKM LNG futures (`JKM`) which
  settle financially to the Platts JKM assessment. Daily settlement prices
  of the CME-listed contract are publicly available. We therefore treat
  the futures settlement as the replication proxy.

Primary access path: yfinance `JKM=F` (NYMEX-listed proxy).
Fallback 1: stooq.com `jkm.f`.
Fallback 2: surface-and-stop with PI direction.

License: Yahoo Finance gratis-not-libre; settlements via CME public site.

Output: data/raw/commodities/jkm_daily.parquet
"""
from _helpers import (fetch_yfinance_daily, fetch_stooq_daily, write_artifact,
                       write_sidecar, register_in_manifest, summarize,
                       AcquireError)

TICKER = "JKM=F"
STOOQ_SYMBOL = "jkm.f"
DATASET_ID = "jkm_daily_proxy"
ARTIFACT_ID = "jkm_daily_proxy"
SOURCE_URL_PRIMARY = f"https://finance.yahoo.com (via yfinance {TICKER}, interval=1d)"
SOURCE_URL_STOOQ = f"https://stooq.com/q/d/l/?s={STOOQ_SYMBOL}&i=d"


def main() -> int:
    print(f"Fetching JKM futures (proxy for paywalled Platts JKM assessment)...")
    try:
        df = fetch_yfinance_daily(TICKER, start="2022-01-01")
        source_url = SOURCE_URL_PRIMARY
        source_tag = f"yfinance:{TICKER}"
    except AcquireError as e:
        print(f"  yfinance {TICKER} failed: {e}")
        print(f"  Falling back to stooq {STOOQ_SYMBOL}...")
        try:
            df = fetch_stooq_daily(STOOQ_SYMBOL)
            source_url = SOURCE_URL_STOOQ
            source_tag = f"stooq:{STOOQ_SYMBOL}"
        except AcquireError as e2:
            print(f"  stooq fallback also failed: {e2}")
            print("\nSURFACE-AND-STOP: no free JKM daily futures proxy reachable from this environment.")
            print("PI direction needed: (a) supply IEEX/Platts paid feed, (b) accept JKM via the IEA")
            print("CC-BY 2024-25 dataset alone (no post-event daily updates), or (c) approve a manual")
            print("monthly Argus/Platts retrieval channel.")
            return 1
    parquet = write_artifact(df, "jkm_daily")
    write_sidecar(parquet, ARTIFACT_ID,
                  sources=[{"source": source_tag,
                            "sha256": "n/a (live endpoint)",
                            "role": "JKM LNG futures settlement (proxy for Platts JKM assessment)"}],
                  producer_script="code/01_acquire/commodities/jkm.py")
    h = register_in_manifest(parquet, DATASET_ID, source_url,
        intended_use=("Daily JKM LNG futures settlement, proxy for paywalled "
                      "S&P Global Platts JKM assessment; Asian leg of the gas "
                      "placebo (Phase 3); Phase 0 Claim 3 backing dataset. "
                      "Proxy decision ratified in PI direction (Phase 0 reply, "
                      "Decision B)."),
        license_note=("Yahoo Finance / stooq gratis-not-libre. The underlying "
                      "Platts JKM assessment is paywalled and not redistributable; "
                      "the CME-listed futures settlement to that assessment is "
                      "publicly available and is used as the daily proxy."))
    print(f"  sha256={h[:16]}...")
    summarize("jkm", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
