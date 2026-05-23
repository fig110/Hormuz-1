"""
Fetcher: Brent crude daily spot (Europe Brent) via FRED.

Series: FRED `DCOILBRENTEU` — daily Brent spot, $/bbl, EIA-sourced.
License: U.S. government data, public domain.

Output: data/raw/commodities/brent_daily.parquet
Schema: date (date), value (float, USD/bbl)

Run: python3 code/01_acquire/commodities/brent.py
"""
from _helpers import (fetch_fred_series, write_artifact, write_sidecar,
                       register_in_manifest, summarize)

SERIES = "DCOILBRENTEU"
DATASET_ID = "brent_daily_fred"
ARTIFACT_ID = "brent_daily_fred"
SOURCE_URL = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={SERIES}"

def main() -> int:
    print(f"Fetching FRED {SERIES} (Brent daily spot)...")
    df = fetch_fred_series(SERIES)
    parquet = write_artifact(df, "brent_daily")
    write_sidecar(parquet, ARTIFACT_ID,
                  sources=[{"source": f"fred:{SERIES}",
                            "sha256": "n/a (live FRED endpoint)",
                            "role": "Brent daily spot, $/bbl"}],
                  producer_script="code/01_acquire/commodities/brent.py")
    h = register_in_manifest(parquet, DATASET_ID, SOURCE_URL,
        intended_use=("Daily Brent crude spot (FRED DCOILBRENTEU); outcome y_c,t "
                      "for the cross-sectional dose-response design (flagship Phase 3); "
                      "crude reference commodity for the gas placebo (Phase 3 within-"
                      "commodity geographic placebos)."),
        license_note="U.S. government data, public domain (EIA via FRED).")
    print(f"  sha256={h[:16]}...")
    summarize("brent", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
