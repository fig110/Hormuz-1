"""
Fetcher: Diesel (ULSD) NY Harbor daily spot via FRED.

Series: FRED `DDFUELNYH` — Ultra-Low-Sulfur No. 2 Diesel Fuel NY Harbor,
        daily, $/gal, EIA-sourced.
License: U.S. government data, public domain.

Output: data/raw/commodities/diesel_daily.parquet
"""
from _helpers import (fetch_fred_series, write_artifact, write_sidecar,
                       register_in_manifest, summarize)

SERIES = "DDFUELNYH"
DATASET_ID = "diesel_daily_fred"
ARTIFACT_ID = "diesel_daily_fred"
SOURCE_URL = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={SERIES}"


def main() -> int:
    print(f"Fetching FRED {SERIES} (ULSD NY Harbor daily)...")
    df = fetch_fred_series(SERIES)
    parquet = write_artifact(df, "diesel_daily")
    write_sidecar(parquet, ARTIFACT_ID,
                  sources=[{"source": f"fred:{SERIES}",
                            "sha256": "n/a (live FRED endpoint)",
                            "role": "ULSD NY Harbor daily spot, $/gal"}],
                  producer_script="code/01_acquire/commodities/diesel.py")
    h = register_in_manifest(parquet, DATASET_ID, SOURCE_URL,
        intended_use=("Daily ULSD No.2 Diesel NY Harbor spot (FRED DDFUELNYH); "
                      "downstream refined-product outcome for the cross-sectional "
                      "dose-response (Phase 3)."),
        license_note="U.S. government data, public domain (EIA via FRED).")
    print(f"  sha256={h[:16]}...")
    summarize("diesel", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
