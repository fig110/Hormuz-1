"""
Fetcher: Naphtha — frequency-mismatch series (EIA weekly spot + futures daily best-effort).

PHASE-0-FLAGGED FREQUENCY MISMATCH:
  The free EIA spot Naphtha series is published WEEKLY (US Gulf Coast,
  $/gal). ICE Brent Naphtha futures are paywalled, and Yahoo coverage of
  ICE naphtha futures (e.g., `NAH=F`) is sparse / non-existent.

  This script acquires BOTH series where available, writes them as
  separate artifacts, and explicitly DOES NOT INTERPOLATE the weekly
  EIA series to daily cadence. The cross-sectional design will either
  align everyone to the EIA weekly resolution for naphtha, or drop
  naphtha. PI direction needed (surfaced as Phase 1 finding).

Output (weekly): data/raw/commodities/naphtha_weekly.parquet
Output (daily-futures, if available): data/raw/commodities/naphtha_daily.parquet
"""
from _helpers import (fetch_eia_weekly_series, fetch_yfinance_daily,
                       fetch_stooq_daily, write_artifact, write_sidecar,
                       register_in_manifest, summarize, AcquireError)

EIA_SERIES = "RNAPHQS_NUS_DPG"  # US Gulf Coast Naphtha spot, dollars/gal, weekly
FUT_TICKERS = ["NAH=F", "NA=F"]
FUT_STOOQ = ["nap.f"]


def main() -> int:
    print("Fetching EIA US Gulf Naphtha weekly spot...")
    try:
        weekly = fetch_eia_weekly_series(EIA_SERIES)
        parq_w = write_artifact(weekly, "naphtha_weekly")
        write_sidecar(parq_w, "naphtha_weekly_eia",
                      sources=[{"source": f"eia:{EIA_SERIES}",
                                "sha256": "n/a (live EIA endpoint)",
                                "role": "EIA US Gulf Coast Naphtha weekly spot, $/gal"}],
                      producer_script="code/01_acquire/commodities/naphtha.py")
        h = register_in_manifest(parq_w, "naphtha_weekly_eia",
            source_url=f"https://api.eia.gov/v2/petroleum/pri/spt/data/?facets[series][]={EIA_SERIES}",
            intended_use=("Weekly EIA naphtha US Gulf Coast spot. NB: frequency "
                          "mismatch vs the daily cross-sectional panel; do not "
                          "interpolate. PI direction needed before naphtha enters "
                          "Phase 3 estimation."),
            license_note="EIA public-domain U.S. government data.")
        print(f"  weekly sha256={h[:16]}...")
        summarize("naphtha (weekly)", weekly, freq="weekly")
    except AcquireError as e:
        print(f"  EIA weekly fetch failed: {e}")
        weekly = None

    # Best-effort daily futures proxy
    print("\nTrying naphtha futures daily proxy...")
    df = None
    source_tag = None
    source_url = None
    for tk in FUT_TICKERS:
        try:
            print(f"  trying yfinance {tk}...")
            df = fetch_yfinance_daily(tk, start="2023-01-01")
            source_tag = f"yfinance:{tk}"
            source_url = f"https://finance.yahoo.com (via yfinance {tk}, interval=1d)"
            break
        except AcquireError:
            pass
    if df is None:
        for sy in FUT_STOOQ:
            try:
                print(f"  trying stooq {sy}...")
                df = fetch_stooq_daily(sy)
                source_tag = f"stooq:{sy}"
                source_url = f"https://stooq.com/q/d/l/?s={sy}&i=d"
                break
            except AcquireError:
                pass

    if df is None:
        print("  no daily naphtha futures proxy available.")
        print("\nFLAG-FOR-PI: naphtha is WEEKLY-only via free sources. The")
        print("cross-sectional design needs daily; either (a) align everyone")
        print("to weekly for naphtha specifically, (b) drop naphtha, or (c)")
        print("approve a paid ICE feed. NOT INTERPOLATED.")
        return 0 if weekly is not None else 1

    parq_d = write_artifact(df, "naphtha_daily")
    write_sidecar(parq_d, "naphtha_daily_futures_proxy",
                  sources=[{"source": source_tag,
                            "sha256": "n/a (live endpoint)",
                            "role": "Naphtha futures proxy daily (best-effort)"}],
                  producer_script="code/01_acquire/commodities/naphtha.py")
    h = register_in_manifest(parq_d, "naphtha_daily_futures_proxy",
        source_url=source_url,
        intended_use=("Daily naphtha futures proxy, best-effort; paired with "
                      "weekly EIA spot — PI must choose alignment before Phase 3."),
        license_note="Free third-party proxy.")
    print(f"  daily sha256={h[:16]}...")
    summarize("naphtha (daily)", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
