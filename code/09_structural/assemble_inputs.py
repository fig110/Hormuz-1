"""
Phase 5 part 1 — Calibration-inputs assembly.

Reads from already-committed artifacts (zero re-acquisition); writes a
single table at code/09_structural/inputs/calibration_inputs.csv with a
lineage sidecar naming every upstream artifact_id.

Inputs (READ-ONLY):
  - code/08_cross_commodity/outputs/exposure_shares_real.csv           (s_consumption per commodity)
  - code/08_cross_commodity/outputs/table_real_cross_section.csv       (event-window Δlog per commodity)
  - code/08_cross_commodity/outputs/table_phase4_term_structure_event_study.csv (Δpeak spread per qualifying commodity)
  - code/08_cross_commodity/outputs/regression_real_s_consumption.txt  (β headline)
  - data/processed/transit_collapse_intensity_daily.parquet            (X_t event-window mean)

Output: code/09_structural/inputs/calibration_inputs.csv + .lineage.yaml

Run: python3 code/09_structural/assemble_inputs.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "code" / "utils"))
from lineage import write_lineage_header  # noqa: E402

OUT = HERE / "inputs"
OUT.mkdir(parents=True, exist_ok=True)

XC = REPO / "code" / "08_cross_commodity" / "outputs"
SHARES = XC / "exposure_shares_real.csv"
CROSS = XC / "table_real_cross_section.csv"
TS = XC / "table_phase4_term_structure_event_study.csv"
REG = XC / "regression_real_s_consumption.txt"
X_PARQ = REPO / "data" / "processed" / "transit_collapse_intensity_daily.parquet"


def load_X_t_event_mean() -> float:
    df = pd.read_parquet(X_PARQ)
    df["d"] = pd.to_datetime(df["date"])
    ev = df[(df["d"] >= pd.Timestamp("2026-03-02"))
            & (df["d"] <= pd.Timestamp("2026-03-06"))]
    return float(ev["X_PortWatch_tanker"].mean())


def parse_beta_from_regression(reg_path: Path) -> tuple[float, float, float]:
    text = reg_path.read_text()
    beta = se = ci_lo = ci_hi = float("nan")
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("β"):
            beta = float(s.split("=")[1].strip())
        elif s.startswith("SE_wild"):
            se = float(s.split("=")[1].strip())
        elif s.startswith("95%CI"):
            inside = s.split("=")[1].strip().strip("[]")
            lo, hi = [x.strip() for x in inside.split(",")]
            ci_lo = float(lo); ci_hi = float(hi)
    return beta, se, (ci_lo, ci_hi)


def main() -> int:
    shares = pd.read_csv(SHARES)
    cross = pd.read_csv(CROSS)
    ts = pd.read_csv(TS)
    X_t = load_X_t_event_mean()
    beta, se, ci = parse_beta_from_regression(REG)

    # Build per-commodity table (9 spot rows + 3 term-structure rows)
    rows = []
    for _, r in cross.iterrows():
        c = r["commodity"]
        s = shares[shares["commodity"] == c]
        s_cons = float(s["s_consumption"].iloc[0]) if len(s) else float("nan")
        rows.append({
            "commodity": c,
            "object": "spot_dlog_event",
            "value": float(r["dlog"]),
            "s_consumption": s_cons,
            "X_t_event": X_t,
            "regressor_s_times_X": s_cons * X_t,
            "source_artifact_id": "flagship_real_cross_section_table",
        })

    name_to_share = {"brent": "brent", "wti": "wti", "ttf": "ttf_jun26"}
    for _, r in ts.iterrows():
        c = r["commodity"]
        share_name = name_to_share[c]
        s = shares[shares["commodity"] == share_name]
        s_cons = float(s["s_consumption"].iloc[0]) if len(s) else float("nan")
        rows.append({
            "commodity": c,
            "object": "spread_delta_peak_vs_pre",
            "value": float(r["delta_peak_vs_pre"]),
            "s_consumption": s_cons,
            "X_t_event": X_t,
            "regressor_s_times_X": s_cons * X_t,
            "source_artifact_id": "flagship_phase4_term_structure_event_study",
        })

    # Headline calibration targets
    rows.append({
        "commodity": "cross_section_headline",
        "object": "beta_empirical_s_consumption",
        "value": beta,
        "s_consumption": float("nan"),
        "X_t_event": X_t,
        "regressor_s_times_X": float("nan"),
        "source_artifact_id": "flagship_real_regression_s_consumption",
    })
    rows.append({
        "commodity": "cross_section_headline",
        "object": "beta_se_wild_s_consumption",
        "value": se,
        "s_consumption": float("nan"),
        "X_t_event": X_t,
        "regressor_s_times_X": float("nan"),
        "source_artifact_id": "flagship_real_regression_s_consumption",
    })
    rows.append({
        "commodity": "cross_section_headline",
        "object": "beta_95ci_lo_s_consumption",
        "value": ci[0],
        "s_consumption": float("nan"),
        "X_t_event": X_t,
        "regressor_s_times_X": float("nan"),
        "source_artifact_id": "flagship_real_regression_s_consumption",
    })
    rows.append({
        "commodity": "cross_section_headline",
        "object": "beta_95ci_hi_s_consumption",
        "value": ci[1],
        "s_consumption": float("nan"),
        "X_t_event": X_t,
        "regressor_s_times_X": float("nan"),
        "source_artifact_id": "flagship_real_regression_s_consumption",
    })

    df = pd.DataFrame(rows)
    out_csv = OUT / "calibration_inputs.csv"
    df.to_csv(out_csv, index=False)
    print(f"X_t (event-window mean) = {X_t:.4f}")
    print(f"β empirical (s_consumption) = {beta:+.4f}; SE_wild = {se:.4f}; 95% CI = [{ci[0]:+.4f}, {ci[1]:+.4f}]")
    print(df.to_string(index=False, float_format=lambda x: f"{x:+.4f}" if pd.notna(x) else "nan"))

    write_lineage_header(
        artifact_path=out_csv,
        artifact_id="flagship_calibration_inputs",
        inputs=[
            {"source": "upstream_artifact_id:flagship_exposure_shares_real",
             "sha256": "see manifest (committed bc19974)",
             "role": "s_consumption per commodity"},
            {"source": "upstream_artifact_id:flagship_real_cross_section_table",
             "sha256": "see manifest (committed caa933f)",
             "role": "event-window Δlog spot price per commodity"},
            {"source": "upstream_artifact_id:flagship_phase4_term_structure_event_study",
             "sha256": "see manifest (committed 5da0c63)",
             "role": "Δpeak spread per qualifying commodity"},
            {"source": "upstream_artifact_id:flagship_real_regression_s_consumption",
             "sha256": "see manifest (committed caa933f)",
             "role": "β empirical headline (s_consumption)"},
            {"source": "upstream_artifact_id:transit_collapse_intensity_daily",
             "sha256": "see parent manifest",
             "role": "X_PortWatch_tanker, event-window mean READ-ONLY"},
        ],
        produced_by="code/09_structural/assemble_inputs.py",
        pap_version="exploratory",
        seed=None,
    )
    print(f"\nwrote {out_csv} + .lineage.yaml")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
