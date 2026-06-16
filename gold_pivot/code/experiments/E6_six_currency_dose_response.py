"""
E6 — Six-currency net-oil-import dose-response.

Purpose: turn the yen/euro/CAD anecdote into a small cross-section linking
event-window currency depreciation to net-oil-import intensity (J = 6). Expect
importers to depreciate, the exporter (CAD) to be the outlier. Small-J inference
is weak; present as suggestive (exact / Ibragimov-Muller), mirroring the
commodity cross-section's honesty posture.

DATA:
  - FX event-window moves: REUSED locally — the six FX parquets in this compendium
    (gold_pivot/data/raw/fx/), all FRED H.10. Moves are computed here from those
    provenance-verified copies (no fetch needed).
  - Net-oil-import intensity per economy: a NEW input the user must supply WITH
    CITATIONS in `inputs/net_oil_import_intensity.csv` (template written on first
    run). These are public IEA/EIA figures; this script does NOT fabricate them —
    if the template is still unfilled it FAILS LOUD listing what to enter.

NO value is fabricated. Fails loud if the intensity table is not populated.

Usage:
  python3 E6_six_currency_dose_response.py            # needs filled intensity csv
  python3 E6_six_currency_dose_response.py --dry-run
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

GP = Path(__file__).resolve().parents[2]
FX_DIR = GP / "data" / "raw" / "fx"
INPUTS = Path(__file__).resolve().parent / "inputs"
INTENSITY_CSV = INPUTS / "net_oil_import_intensity.csv"

# FRED H.10 convention per series: foreign-per-USD (True) vs USD-per-foreign (False)
FX_FILES = {
    "JPY": ("fx_jpy_usd_fred.parquet", True),
    "EUR": ("fx_usd_eur_fred.parquet", False),
    "CAD": ("fx_cad_usd_fred.parquet", True),
    "GBP": ("fx_usd_gbp_fred.parquet", False),
    "CHF": ("fx_chf_usd_fred.parquet", True),
    "AUD": ("fx_usd_aud_fred.parquet", False),
}


def write_template() -> None:
    INPUTS.mkdir(parents=True, exist_ok=True)
    if INTENSITY_CSV.exists():
        return
    INTENSITY_CSV.write_text(
        "currency,net_oil_import_intensity,source_citation\n"
        "# Fill net_oil_import_intensity with a cited public IEA/EIA figure per economy\n"
        "# (e.g. net oil imports as share of consumption, or net exporter = negative).\n"
        "# Do NOT guess; cite the source per row. CAD should be a net EXPORTER (negative).\n"
        "JPY,,\n"
        "EUR,,\n"
        "CAD,,\n"
        "GBP,,\n"
        "CHF,,\n"
        "AUD,,\n"
    )


def fx_event_move(fname: str, foreign_per_usd: bool) -> float:
    df = pd.read_parquet(FX_DIR / fname)
    # parquet schema: a date column + a value column
    cols = {c.lower(): c for c in df.columns}
    datecol = cols.get("date", df.columns[0])
    valcol = [c for c in df.columns if c != datecol][0]
    df[datecol] = pd.to_datetime(df[datecol])
    s = df.set_index(datecol)[valcol].astype(float)
    m = common.event_window_return(s, log=True)["move"]
    # express as USD-appreciation (currency depreciation) sign
    return m if foreign_per_usd else -m


def run() -> dict:
    write_template()
    tbl = pd.read_csv(INTENSITY_CSV, comment="#")
    if tbl["net_oil_import_intensity"].isna().any():
        raise common.fail_loud(
            "net_oil_import_intensity (per-economy, cited)",
            f"populate {INTENSITY_CSV} with cited IEA/EIA net-oil-import figures for "
            f"JPY/EUR/CAD/GBP/CHF/AUD (CAD negative = exporter). No value is guessed.",
        )
    moves = {cur: fx_event_move(f, fpu) for cur, (f, fpu) in FX_FILES.items()}
    tbl["depreciation_pct"] = tbl["currency"].map(lambda c: 100 * moves[c])
    x = tbl["net_oil_import_intensity"].astype(float).values
    y = tbl["depreciation_pct"].values
    X = np.column_stack([np.ones(len(x)), x])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return {
        "moves_usd_appreciation_pct": moves,
        "ols_intercept": float(coef[0]),
        "ols_slope_per_intensity": float(coef[1]),
        "n": int(len(x)),
        "inference_note": "J=6; use exact / Ibragimov-Muller small-sample inference; suggestive only.",
    }


def main(argv: list[str]) -> int:
    if "--help" in argv or "--dry-run" in argv:
        write_template()
        print(__doc__)
        print(f"FX moves: REUSED local parquets in {FX_DIR}")
        print(f"NEW input to populate (cited): {INTENSITY_CSV}")
        common.require_network_or_explain()
        return 0
    import json
    print(json.dumps(run(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
