"""
Fetcher: WTI crude daily spot via FRED.

Series: FRED `DCOILWTICO` — daily WTI spot (Cushing, OK), $/bbl, EIA-sourced.
License: U.S. government data, public domain.

Output: data/raw/commodities/wti_daily.parquet
"""
from _helpers import (fetch_fred_series, write_artifact, write_sidecar,
                       register_in_manifest, summarize)

SERIES = "DCOILWTICO"
DATASET_ID = "wti_daily_fred"
ARTIFACT_ID = "wti_daily_fred"
SOURCE_URL = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={SERIES}"


def main() -> int:
    print(f"Fetching FRED {SERIES} (WTI daily spot)...")
    df = fetch_fred_series(SERIES)
    parquet = write_artifact(df, "wti_daily")
    write_sidecar(parquet, ARTIFACT_ID,
                  sources=[{"source": f"fred:{SERIES}",
                            "sha256": "n/a (live FRED endpoint)",
                            "role": "WTI daily spot, $/bbl"}],
                  producer_script="code/01_acquire/commodities/wti.py")
    h = register_in_manifest(parquet, DATASET_ID, SOURCE_URL,
        intended_use=("Daily WTI crude spot (FRED DCOILWTICO); paired with Brent "
                      "for the Brent-WTI spread test (Phase 0 Claim 9) and the "
                      "within-crude geographic placebo (Phase 3)."),
        license_note="U.S. government data, public domain (EIA via FRED).")
    print(f"  sha256={h[:16]}...")
    summarize("wti", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
