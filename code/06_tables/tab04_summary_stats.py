"""
Table 4 — Summary statistics: pre-event vs event-window.

Rows: 6 outcomes + 2 X_t variants.
Columns: pre-event mean ± SD, event-window mean ± SD.
Input:  results/exploratory/readiness/exp2_summary_stats.parquet
Output: results/exploratory/tables/tab4_summary_stats.tex
"""
import sys
from pathlib import Path
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

IN  = REPO / "results" / "exploratory" / "readiness" / "exp2_summary_stats.parquet"
OUT = REPO / "results" / "exploratory" / "tables" / "tab4_summary_stats.tex"

ROWS = [
    ("brent_fred",        r"Brent crude (\% change)"),
    ("ovx",               r"OVX ($\Delta$ index pts)"),
    ("vix",               r"VIX ($\Delta$ index pts)"),
    ("move_close",        r"MOVE ($\Delta$ index pts)"),
    ("stoxx600_close",    r"STOXX~600 (\% change)"),
    ("eurusd",            r"EUR/USD (\% change)"),
    ("X_PortWatch_tanker", r"$X_t^{\text{tanker}}$ (log-ratio)"),
    ("X_PortWatch_total",  r"$X_t^{\text{total}}$ (log-ratio)"),
]


def main() -> int:
    df = pd.read_parquet(IN)
    pre   = df[df["window"] == "pre_event"].set_index("variable")
    event = df[df["window"] == "event_window"].set_index("variable")

    lines = []
    lines.append(r"\begin{table}[htbp]")
    lines.append(r"\centering\small")
    lines.append(r"\begin{tabular}{lrrrr}")
    lines.append(r"\toprule")
    lines.append(r"Series & \multicolumn{2}{c}{Pre-event} & \multicolumn{2}{c}{Event window} \\")
    lines.append(r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}")
    lines.append(r" & Mean & SD & Mean & SD \\")
    lines.append(r"\midrule")

    for var, label in ROWS:
        if var not in pre.index or var not in event.index:
            continue
        pm = float(pre.loc[var, "mean"])
        ps = float(pre.loc[var, "std"])
        em = float(event.loc[var, "mean"])
        es = float(event.loc[var, "std"])
        lines.append(f"{label} & {pm:+.3f} & {ps:.3f} & {em:+.3f} & {es:.3f} \\\\")

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\caption{Summary statistics for financial outcomes and transit shock measures.")
    lines.append(r"Pre-event window: 2024-01-01 to 2026-02-27 ($N=789$ trading days).")
    lines.append(r"Event window: 2026-02-28 to 2026-05-04 ($N=64$ trading days).")
    lines.append(r"Outcomes are log-differences $\times 100$ (Brent, STOXX~600, EUR/USD) or")
    lines.append(r"level differences (OVX, VIX, MOVE). $X_t$ values are undifferenced log-ratios.}")
    lines.append(r"\label{tab:summary}")
    lines.append(r"\end{table}")

    tex = "\n".join(lines)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex)
    print(f"Wrote {OUT.relative_to(REPO)}")

    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="tab4_summary_stats",
        inputs=[{"source": "upstream_artifact_id:exp2_summary_stats",
                 "sha256": "see_lineage_sidecar",
                 "role": "pre/event window summary statistics for all outcomes and X_t"}],
        produced_by="code/06_tables/tab04_summary_stats.py",
        pap_version="exploratory",
        seed=None,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
