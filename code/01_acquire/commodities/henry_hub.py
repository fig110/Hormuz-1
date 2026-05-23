"""
Fetcher: Henry Hub natural gas daily spot via FRED.

Series: FRED `DHHNGSP` — Henry Hub daily spot, $/MMBtu, EIA-sourced.
License: U.S. government data, public domain.

Output: data/raw/commodities/henry_hub_daily.parquet
"""
from _helpers import (fetch_fred_series, write_artifact, write_sidecar,
                       register_in_manifest, summarize)

SERIES = "DHHNGSP"
DATASET_ID = "henry_hub_daily_fred"
ARTIFACT_ID = "henry_hub_daily_fred"
SOURCE_URL = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={SERIES}"


def main() -> int:
    print(f"Fetching FRED {SERIES} (Henry Hub daily spot)...")
    df = fetch_fred_series(SERIES)
    parquet = write_artifact(df, "henry_hub_daily")
    write_sidecar(parquet, ARTIFACT_ID,
                  sources=[{"source": f"fred:{SERIES}",
                            "sha256": "n/a (live FRED endpoint)",
                            "role": "Henry Hub daily spot, $/MMBtu"}],
                  producer_script="code/01_acquire/commodities/henry_hub.py")
    h = register_in_manifest(parquet, DATASET_ID, SOURCE_URL,
        intended_use=("Daily Henry Hub natural gas spot (FRED DHHNGSP); the U.S. "
                      "domestic leg of the within-commodity gas placebo (Henry Hub "
                      "vs JKM vs TTF, Phase 3); Phase 0 Claim 2 backing dataset."),
        license_note="U.S. government data, public domain (EIA via FRED).")
    print(f"  sha256={h[:16]}...")
    summarize("henry_hub", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
