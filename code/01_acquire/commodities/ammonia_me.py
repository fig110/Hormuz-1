"""
Fetcher: SGX Argus Ammonia FOB Middle East (`AMMF`) futures daily.

PROXY DOCUMENTATION (Phase 0 Decision B):
  SGX-listed AMMF settles to the Argus Middle East FOB Ammonia weekly
  assessment. Underlying Argus assessment paywalled; SGX settlement
  publicly available.

Primary access: yfinance proxy / stooq. Coverage may be sparse.

Output (if successful): data/raw/commodities/ammonia_me_daily.parquet
"""
from _helpers import (fetch_yfinance_daily, fetch_stooq_daily, write_artifact,
                       write_sidecar, register_in_manifest, summarize,
                       AcquireError)

CANDIDATE_TICKERS = ["AMMF=F", "AMM=F"]
CANDIDATE_STOOQ = ["ammf.f"]
DATASET_ID = "ammonia_me_daily_proxy"
ARTIFACT_ID = "ammonia_me_daily_proxy"


def main() -> int:
    print("Fetching SGX AMMF (Argus Ammonia FOB Middle East) futures proxy...")
    df = None
    source_tag = None
    source_url = None
    last_err = None
    for tk in CANDIDATE_TICKERS:
        try:
            print(f"  trying yfinance {tk}...")
            df = fetch_yfinance_daily(tk, start="2023-01-01")
            source_tag = f"yfinance:{tk}"
            source_url = f"https://finance.yahoo.com (via yfinance {tk}, interval=1d)"
            break
        except AcquireError as e:
            last_err = e
    if df is None:
        for sy in CANDIDATE_STOOQ:
            try:
                print(f"  trying stooq {sy}...")
                df = fetch_stooq_daily(sy)
                source_tag = f"stooq:{sy}"
                source_url = f"https://stooq.com/q/d/l/?s={sy}&i=d"
                break
            except AcquireError as e:
                last_err = e
    if df is None:
        print(f"\nSURFACE-AND-STOP: no free SGX AMMF daily proxy reachable.")
        print(f"  Last error: {last_err}")
        print("PI direction needed: (a) approve SGX/CME paid feed, (b) substitute")
        print("with Argus-published-anchor-points (Argus 2803312: 27 Feb $495 → 18 Mar $600),")
        print("or (c) drop ammonia from the cross-sectional set.")
        return 1
    parquet = write_artifact(df, "ammonia_me_daily")
    write_sidecar(parquet, ARTIFACT_ID,
                  sources=[{"source": source_tag,
                            "sha256": "n/a (live endpoint)",
                            "role": "SGX AMMF futures settlement "
                                    "(proxy for Argus ME FOB Ammonia)"}],
                  producer_script="code/01_acquire/commodities/ammonia_me.py")
    h = register_in_manifest(parquet, DATASET_ID, source_url,
        intended_use=("Daily SGX AMMF (Argus ammonia FOB Middle East) futures "
                      "settlement; very-high-Hormuz-exposure commodity for "
                      "cross-sectional dose-response (Phase 3); Phase 0 Claim 6 "
                      "anchored at Argus 27 Feb $495 → 18 Mar $600."),
        license_note=("SGX settlements publicly listed; Argus underlying paywalled. "
                      "Proxy use ratified per Phase 0 Decision B."))
    print(f"  sha256={h[:16]}...")
    summarize("ammonia_me", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
