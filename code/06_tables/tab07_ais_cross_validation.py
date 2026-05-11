"""
Table 7 (Appendix) — AIS cross-validation: PortWatch vs Global Fishing Watch.

Three event-time milestones (rows) × three measurement columns:
  Rows = pre-event baseline (2026-01-15 to 2026-02-27),
         event week (2026-02-28 to 2026-03-06),
         post-event final week (2026-04-25 to 2026-05-01).
  Cols = PortWatch daily tanker transit count (mean over window);
         GFW unique-MMSI count (cargo-only, mean over window);
         Percent change from baseline.

The two sources are methodologically independent: PortWatch measures
gate-line crossings at the Strait of Hormuz transit gate; GFW measures
unique vessel MMSIs within a 50 nm Hormuz polygon (presence, not
transit). The ~27pp magnitude gap (-96% gate vs -73% presence) is the
trapped-vessel signature also visible in GFW SAR detections (dashboard
claim D3 reports -57% SAR good-pass vs -96% gate).

Inputs:
  ../../Data/raw/block_a_chokepoint/portwatch/portwatch_chokepoints_daily.csv
    (parent-inherited PortWatch daily counts; filtered to "Strait of Hormuz")
  data/processed/gfw_hormuz_daily_unique_mmsi.parquet
    (this-repo derived from GFW jsonl; CC BY 4.0)

Output: results/exploratory/tables/tab7_ais_cross_validation.tex
"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PORTWATCH_CSV = REPO / ".." / ".." / "Data" / "raw" / "block_a_chokepoint" / "portwatch" / "portwatch_chokepoints_daily.csv"
GFW_PARQUET = REPO / "data" / "processed" / "gfw_hormuz_daily_unique_mmsi.parquet"
OUT = REPO / "results" / "exploratory" / "tables" / "tab7_ais_cross_validation.tex"

WINDOWS = [
    ("Pre-event baseline", "2026-01-15", "2026-02-27"),
    ("Event week",         "2026-02-28", "2026-03-06"),
    ("Post-event final week", "2026-04-25", "2026-05-01"),
]


def window_mean(df: pd.DataFrame, date_col: str, value_col: str,
                start: str, end: str) -> tuple[float, int]:
    """Return (mean, n_days) of `value_col` over the inclusive date window."""
    s = pd.Timestamp(start)
    e = pd.Timestamp(end)
    sub = df[(df[date_col] >= s) & (df[date_col] <= e)]
    if len(sub) == 0:
        return float("nan"), 0
    return float(sub[value_col].mean()), len(sub)


def main() -> int:
    # PortWatch — daily tanker transit count at Strait of Hormuz
    pw = pd.read_csv(PORTWATCH_CSV)
    pw = pw[pw["portname"] == "Strait of Hormuz"][["date", "n_tanker"]].copy()
    pw["date"] = pd.to_datetime(pw["date"])
    pw = pw.sort_values("date").reset_index(drop=True)

    # GFW — daily unique-MMSI counts (cargo-only filter)
    gfw = pd.read_parquet(GFW_PARQUET)
    gfw["date"] = pd.to_datetime(gfw["date"])

    # Compute baseline values once (for percent-change column)
    base_pw, _ = window_mean(pw, "date", "n_tanker",
                             WINDOWS[0][1], WINDOWS[0][2])
    base_gfw, _ = window_mean(gfw, "date", "unique_mmsi_cargo",
                              WINDOWS[0][1], WINDOWS[0][2])

    rows = []
    for label, s, e in WINDOWS:
        pw_mean, pw_n = window_mean(pw, "date", "n_tanker", s, e)
        gfw_mean, gfw_n = window_mean(gfw, "date", "unique_mmsi_cargo", s, e)
        if label == "Pre-event baseline":
            pw_pct = ""  # baseline row — no comparison
            gfw_pct = ""
        else:
            pw_pct = f"${100*(pw_mean - base_pw)/base_pw:+.1f}\\%$"
            gfw_pct = f"${100*(gfw_mean - base_gfw)/base_gfw:+.1f}\\%$"
        rows.append({
            "label": label,
            "window": f"{s} to {e} ({pw_n} days)",
            "pw_mean": pw_mean,
            "pw_pct": pw_pct,
            "gfw_mean": gfw_mean,
            "gfw_pct": gfw_pct,
        })

    # LaTeX table
    lines: list[str] = []
    lines.append(r"\begin{table}[htbp]")
    lines.append(r"\centering\small")
    lines.append(r"\begin{tabular}{lrrrr}")
    lines.append(r"\toprule")
    lines.append(r"Window & PortWatch & $\Delta$ & GFW & $\Delta$ \\")
    lines.append(r"       & (tanker transits/day) & & (unique-MMSI/day) & \\")
    lines.append(r"\midrule")
    for r in rows:
        pw_str = f"${r['pw_mean']:.2f}$"
        gfw_str = f"${r['gfw_mean']:.2f}$"
        pw_pct_str = r["pw_pct"] if r["pw_pct"] else "---"
        gfw_pct_str = r["gfw_pct"] if r["gfw_pct"] else "---"
        lines.append(f"{r['label']} & {pw_str} & {pw_pct_str} & {gfw_str} & {gfw_pct_str} \\\\")
    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    # Compute the post-event-final-week gap (the headline -96% comparison)
    pw_post = next(r["pw_mean"] for r in rows if r["label"].startswith("Post-event"))
    gfw_post = next(r["gfw_mean"] for r in rows if r["label"].startswith("Post-event"))
    pw_post_drop = 100 * (pw_post - base_pw) / base_pw
    gfw_post_drop = 100 * (gfw_post - base_gfw) / base_gfw
    gap_pp = abs(pw_post_drop) - abs(gfw_post_drop)

    lines.append(r"\caption{AIS cross-validation at three event-time milestones.")
    lines.append(r"PortWatch reports daily tanker transit counts at the Strait of Hormuz")
    lines.append(r"gate-line \citep{portwatch_methodology_page}; Global Fishing Watch")
    lines.append(r"reports daily unique-MMSI counts (cargo-only) within a 50 nm Hormuz")
    lines.append(r"polygon (26.20--27.00$^\circ$N, 56.05--56.95$^\circ$E) under the")
    lines.append(r"4Wings v3 vessel-presence API \citep{global_fishing_watch_2026}.")
    lines.append(r"The two measurements are methodologically independent: PortWatch")
    lines.append(r"requires gate crossing; GFW captures any AIS-broadcasting vessel")
    lines.append(r"within the polygon, including vessels at anchor.")
    lines.append(rf"In the post-event final week, the PortWatch drop is ${pw_post_drop:+.1f}\%$")
    lines.append(rf"while the GFW drop is ${gfw_post_drop:+.1f}\%$ --- a {gap_pp:.0f}pp gap that")
    lines.append(r"reflects vessels present in the polygon but no longer crossing the")
    lines.append(r"gate, the trapped-vessel signature also visible in GFW SAR detections.")
    lines.append(r"GFW data licensed CC BY 4.0; attribution to Global Fishing Watch.}")
    lines.append(r"\label{tab:ais_cross_validation}")
    lines.append(r"\end{table}")

    tex = "\n".join(lines)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex)
    print(f"Wrote {OUT.relative_to(REPO)}")
    print(tex)

    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="tab7_ais_cross_validation",
        inputs=[
            {"source": "parent_dataset_id:imf_portwatch_chokepoints_daily",
             "sha256": "see ../../Data/manifest.json imf_portwatch_chokepoints_daily entry",
             "role": "PortWatch daily tanker transit count at Strait of Hormuz gate"},
            {"source": "upstream_artifact_id:gfw_hormuz_daily_unique_mmsi",
             "sha256": "see data/processed/gfw_hormuz_daily_unique_mmsi.parquet.lineage.yaml",
             "role": "GFW daily unique-MMSI count (cargo-only) in Hormuz polygon"},
        ],
        produced_by="code/06_tables/tab07_ais_cross_validation.py",
        pap_version="exploratory",
        seed=None,  # Deterministic aggregation; no RNG.
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
