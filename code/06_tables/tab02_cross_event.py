"""
Table 2 — Cross-event consistency at h=1, LaTeX fragment.

6 outcome rows × 5 columns (Hormuz, Suez 2021, BAM 2024, RU-UA 2022, sign count).
All four events at h=1 trading day.

Mechanical caption: "LP-IV coefficient β̂_h=1 across four chokepoint
disruption events. Sign agreement count: number of events with positive
coefficient."

Inputs:
  results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet
  results/exploratory/daily_lp_iv/oos_replication_results_family_b.parquet
Output: results/exploratory/tables/tab2_cross_event_h1.tex
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

HORMUZ = REPO / "results" / "exploratory" / "daily_lp_iv" / "hormuz_results_family_b.parquet"
OOS    = REPO / "results" / "exploratory" / "daily_lp_iv" / "oos_replication_results_family_b.parquet"
OUT    = REPO / "results" / "exploratory" / "tables" / "tab2_cross_event_h1.tex"

OUTCOMES_ORDER = [
    ("brent_fred",     "Brent (\\%)"),
    ("ovx",            "OVX (pts)"),
    ("vix",            "VIX (pts)"),
    ("move_close",     "MOVE (pts)"),
    ("stoxx600_close", "STOXX 600 (\\%)"),
    ("eurusd",         "EUR/USD (\\%)"),
]
EXPECTED_SIGNS = {
    "brent_fred": 1, "ovx": 1, "vix": 1,
    "move_close": 1, "stoxx600_close": -1, "eurusd": -1,
}
EVENTS = [
    ("Hormuz 2026",  None,                       "hormuz"),
    ("Suez 2021",    "suez_2021",                "suez"),
    ("BAM 2024",     "bab_el_mandeb_2024",       "bam"),
    ("RU-UA 2022",   "russia_ukraine_gas_2022",  "ruua"),
]
Z95 = 1.960

HORIZON = 1


def fmt_beta(beta, se):
    stars = ""
    if se > 0 and abs(beta / se) >= Z95:
        stars = "**"
    sign = "+" if beta >= 0 else ""
    return f"{sign}{beta:.3f}{stars}"


def main() -> int:
    hormuz_df = pd.read_parquet(HORMUZ)
    oos_df    = pd.read_parquet(OOS)

    # Build lookup
    betas = {}
    for outcome, _ in OUTCOMES_ORDER:
        betas[outcome] = {}
        # Hormuz
        r = hormuz_df[(hormuz_df["outcome"] == outcome) &
                      (hormuz_df["horizon"] == HORIZON) &
                      (hormuz_df["x_variant"] == "X_PortWatch_tanker") &
                      hormuz_df["ok"]]
        if len(r):
            row = r.iloc[0]
            betas[outcome]["hormuz"] = (float(row["beta_hat"]), float(row["hac_se"]))
        # OOS
        for ev_label, ev_name, key in EVENTS[1:]:
            r2 = oos_df[(oos_df["event"] == ev_name) &
                        (oos_df["outcome"] == outcome) &
                        (oos_df["horizon"] == HORIZON) &
                        oos_df["ok"]]
            if len(r2):
                row2 = r2.iloc[0]
                betas[outcome][key] = (float(row2["beta_hat"]), float(row2["hac_se"]))

    lines = []
    lines.append(r"\begin{table}[htbp]")
    lines.append(r"\centering")
    lines.append(r"\small")
    lines.append(r"\begin{tabular}{lrrrrc}")
    lines.append(r"\toprule")
    ev_headers = " & ".join(ev_label for ev_label, _, _ in EVENTS)
    lines.append(r"Outcome & " + ev_headers + r" & Sign$^+$ \\" )
    lines.append(r"\midrule")

    for outcome, label in OUTCOMES_ORDER:
        exp_sign = EXPECTED_SIGNS[outcome]
        cells = [label]
        pos_count = 0
        for ev_label, ev_name, key in EVENTS:
            entry = betas[outcome].get(key)
            if entry is None:
                cells.append("---")
            else:
                b, s = entry
                cells.append(fmt_beta(b, s))
                if b > 0:
                    pos_count += 1
        # Sign count with dagger if matches expected
        exp_tag = r"$\dagger$" if (exp_sign == 1 and pos_count >= 3) or (exp_sign == -1 and pos_count <= 1) else ""
        cells.append(f"{pos_count}/4{exp_tag}")
        lines.append(" & ".join(cells) + r" \\")

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\caption{LP-IV coefficient $\hat{\beta}_{h=1}$ across four chokepoint disruption events")
    lines.append(r"(Family B, X$_t$ = PortWatch tanker transit collapse intensity).")
    lines.append(r"Sign$^+$ = count of events with positive coefficient.")
    lines.append(r"$\dagger$ = majority agrees with blueprint-expected sign.")
    lines.append(r"** $p < 0.05$ (HAC Newey-West).}")
    lines.append(r"\label{tab:cross_event_h1}")
    lines.append(r"\end{table}")

    tex = "\n".join(lines)
    OUT.write_text(tex)
    print(f"Wrote {OUT.relative_to(REPO)}")
    print(tex)

    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="tab2_cross_event_h1",
        inputs=[
            {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz_family_b",
             "sha256": "see_lineage_sidecar",
             "role": "Hormuz 2026 β̂_h=1"},
            {"source": "upstream_artifact_id:daily_lp_iv_oos_replication_results_family_b",
             "sha256": "see_lineage_sidecar",
             "role": "OOS β̂_h=1 (Suez, BAM, RU-UA)"},
        ],
        produced_by="code/06_tables/tab02_cross_event.py",
        pap_version="exploratory",
        seed=20260501,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
