"""
Flagship paper — Figure 1 generator: Hormuz event chronology.

Two-panel figure for the introduction:
  Top panel:    X_t (X_PortWatch_tanker) daily series, 2026-01-01 → 2026-04-30.
                Closure date 2026-02-28 and IEA emergency-release date
                2026-03-11 marked as vertical dashed/dotted lines.
  Bottom panel: Brent + TTF (Jun-2026 roll-clean) spot prices normalised
                to 100 at 2026-02-27 (pre-anchor date in the standard
                event-window basis). Same vertical lines marked.

All three inputs are READ-ONLY (already-committed parent / this-repo
artifacts). No re-acquisition. X_t event-window peak is cross-checked
against the Phase 3 audit value 3.4834.

Output:
  papers/flagship/latex/figures/fig_event_chronology.pdf
  papers/flagship/latex/figures/fig_event_chronology.pdf.lineage.yaml

Run: python3 code/05_figures/fig_event_chronology.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "code" / "utils"))
from lineage import write_lineage_header  # noqa: E402

X_PARQ = REPO / "data" / "processed" / "transit_collapse_intensity_daily.parquet"
BRENT_PARQ = REPO / "data" / "raw" / "commodities" / "brent_daily.parquet"
TTF_PARQ = REPO / "data" / "raw" / "commodities" / "ttf_jun26_daily.parquet"

OUT_DIR = REPO / "papers" / "flagship" / "latex" / "figures"
OUT_PDF = OUT_DIR / "fig_event_chronology.pdf"

# Plotting window + reference dates
WIN_START = pd.Timestamp("2026-01-01")
WIN_END = pd.Timestamp("2026-04-30")
PRE_ANCHOR = pd.Timestamp("2026-02-27")
CLOSURE = pd.Timestamp("2026-02-28")
IEA_RELEASE = pd.Timestamp("2026-03-11")
EVENT_FIRST = pd.Timestamp("2026-03-02")
EVENT_LAST = pd.Timestamp("2026-03-06")

# Phase 3 audit anchor (cross-check)
X_T_AUDIT_PEAK = 3.4834


def load_series(path: Path, value_col: str = "value") -> pd.DataFrame:
    df = pd.read_parquet(path)
    if value_col not in df.columns:
        raise ValueError(f"{path}: missing column {value_col!r}; have {list(df.columns)}")
    df = df[["date", value_col]].copy()
    df.columns = ["date", "value"]
    df["d"] = pd.to_datetime(df["date"])
    return df.dropna(subset=["value"]).sort_values("d").reset_index(drop=True)


def window(df: pd.DataFrame, lo: pd.Timestamp, hi: pd.Timestamp) -> pd.DataFrame:
    return df[(df["d"] >= lo) & (df["d"] <= hi)].copy()


def value_on_or_before(df: pd.DataFrame, when: pd.Timestamp) -> float:
    sub = df[df["d"] <= when]
    if sub.empty:
        return float("nan")
    return float(sub.iloc[-1]["value"])


def normalize_to_100(df: pd.DataFrame, anchor: pd.Timestamp) -> pd.DataFrame:
    base = value_on_or_before(df, anchor)
    if base == 0 or pd.isna(base):
        raise ValueError(f"anchor value invalid: base={base}")
    out = df.copy()
    out["norm"] = 100.0 * out["value"] / base
    return out


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Load inputs (READ-ONLY)
    x_df = pd.read_parquet(X_PARQ)
    if "X_PortWatch_tanker" not in x_df.columns:
        raise ValueError(
            f"{X_PARQ}: missing X_PortWatch_tanker column; have {list(x_df.columns)}"
        )
    x_df = x_df[["date", "X_PortWatch_tanker"]].rename(columns={"X_PortWatch_tanker": "value"}).copy()
    x_df["d"] = pd.to_datetime(x_df["date"])
    x_df = x_df.dropna(subset=["value"]).sort_values("d").reset_index(drop=True)
    x_df = window(x_df, WIN_START, WIN_END)

    brent_df = load_series(BRENT_PARQ)
    brent_df = window(brent_df, WIN_START, WIN_END)
    ttf_df = load_series(TTF_PARQ)
    ttf_df = window(ttf_df, WIN_START, WIN_END)

    # Cross-check: X_t event-window mean must match the Phase 3 audit value 3.4834
    ev = x_df[(x_df["d"] >= EVENT_FIRST) & (x_df["d"] <= EVENT_LAST)]
    x_event_mean = float(ev["value"].mean())
    if abs(x_event_mean - X_T_AUDIT_PEAK) > 0.001:
        raise ValueError(
            f"X_t event-window mean ({x_event_mean:.4f}) does not match Phase 3 audit "
            f"value ({X_T_AUDIT_PEAK:.4f}). Stale artifact or wrong column. "
            f"SURFACE-AND-STOP."
        )
    print(f"X_t event-window mean   : {x_event_mean:.4f}  (Phase 3 audit: {X_T_AUDIT_PEAK:.4f})  PASS")

    # Reference levels for the bottom panel
    brent_base = value_on_or_before(brent_df, PRE_ANCHOR)
    ttf_base = value_on_or_before(ttf_df, PRE_ANCHOR)
    print(f"Brent pre-anchor (2026-02-27): ${brent_base:.2f}")
    print(f"TTF pre-anchor (2026-02-27):  ${ttf_base:.2f}")
    brent_n = normalize_to_100(brent_df, PRE_ANCHOR)
    ttf_n = normalize_to_100(ttf_df, PRE_ANCHOR)

    # Sanity print of normalized levels at key dates
    def norm_on_or_before(df, when):
        sub = df[df["d"] <= when]
        return float(sub.iloc[-1]["norm"]) if len(sub) else float("nan")
    print("Normalised levels (= 100 at 2026-02-27):")
    for d_label, d in [("2026-02-27 pre-anchor", PRE_ANCHOR),
                        ("2026-03-02 event-first", EVENT_FIRST),
                        ("2026-03-11 IEA release", IEA_RELEASE)]:
        b = norm_on_or_before(brent_n, d)
        t = norm_on_or_before(ttf_n, d)
        print(f"  {d_label:25s}: Brent {b:6.1f}  TTF {t:6.1f}")

    # ---------------- Figure ----------------
    plt.rcParams.update({
        "font.family": "sans-serif",
        "pdf.fonttype": 42,      # TrueType, not Type3 — embedded fonts
        "ps.fonttype": 42,
        "axes.spines.right": False,
        "axes.spines.top": False,
    })

    fig, (ax_x, ax_p) = plt.subplots(
        2, 1, figsize=(11, 6.5), sharex=True,
        gridspec_kw={"height_ratios": [1, 1.3], "hspace": 0.18},
    )

    # ----- Top panel: X_t -----
    ax_x.plot(x_df["d"], x_df["value"], color="#1f4068", lw=1.4, zorder=3,
              label=r"$X_t$ (PortWatch tanker, transit-collapse intensity)")
    ax_x.axhline(0, color="#888", lw=0.5)
    ax_x.axvline(CLOSURE, color="#222", lw=0.7, ls="--",
                 label="Closure (2026-02-28)")
    ax_x.axvline(IEA_RELEASE, color="#444", lw=0.7, ls=":",
                 label="IEA emergency release (2026-03-11)")
    ax_x.axhspan(0, 0, alpha=0)   # spacer
    ax_x.set_ylabel(r"$X_t$ (SD units)")
    ax_x.set_title("Top: Transit-collapse intensity $X_t$ (PortWatch tanker, daily)",
                   loc="left", fontsize=10)
    ax_x.legend(loc="upper left", fontsize=8, frameon=True, framealpha=0.9)
    # Annotate peak
    ax_x.annotate(f"event-window mean = {x_event_mean:.2f}",
                  xy=(EVENT_LAST, x_event_mean),
                  xytext=(EVENT_LAST + pd.Timedelta(days=6), x_event_mean + 0.4),
                  fontsize=8.5, color="#333",
                  arrowprops=dict(arrowstyle="-", color="#666", lw=0.5))

    # ----- Bottom panel: normalized prices -----
    ax_p.plot(brent_n["d"], brent_n["norm"], color="#1f4068", lw=1.4, zorder=3,
              label=f"Brent (DCOILBRENTEU; base = ${brent_base:.2f}/bbl on 2026-02-27)")
    ax_p.plot(ttf_n["d"], ttf_n["norm"], color="#c44569", lw=1.4, zorder=3,
              label=f"TTF Jun-2026 roll-clean (base = ${ttf_base:.2f}/MWh on 2026-02-27)")
    ax_p.axhline(100, color="#888", lw=0.5)
    ax_p.axvline(CLOSURE, color="#222", lw=0.7, ls="--")
    ax_p.axvline(IEA_RELEASE, color="#444", lw=0.7, ls=":")
    ax_p.set_ylabel("Price (index, 2026-02-27 = 100)")
    ax_p.set_xlabel("Date")
    ax_p.set_title("Bottom: Brent and TTF spot prices, normalised to 100 at the pre-anchor date",
                   loc="left", fontsize=10)
    ax_p.legend(loc="upper left", fontsize=8, frameon=True, framealpha=0.9)

    # Date formatting
    ax_p.xaxis.set_major_locator(mdates.MonthLocator())
    ax_p.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax_p.xaxis.set_minor_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
    for ax in (ax_x, ax_p):
        ax.set_xlim(WIN_START, WIN_END)

    fig.suptitle("Hormuz 2026 event chronology: transit-collapse intensity and spot prices",
                 fontsize=12, y=0.985)
    plt.tight_layout(rect=[0, 0, 1, 0.96])

    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(OUT_PDF)
    plt.close()
    print(f"wrote {OUT_PDF}")

    # Lineage sidecar
    write_lineage_header(
        artifact_path=OUT_PDF,
        artifact_id="flagship_fig_event_chronology",
        inputs=[
            {"source": "upstream_artifact_id:transit_collapse_intensity_daily",
             "sha256": "see parent manifest",
             "role": "X_t daily series (X_PortWatch_tanker), READ-ONLY"},
            {"source": "this_repo_dataset_id:brent_daily_fred",
             "sha256": "see data/raw/manifest.yaml",
             "role": "Brent spot daily ($/bbl, normalised to 100 at 2026-02-27)"},
            {"source": "this_repo_dataset_id:ttf_jun26_daily_analysis",
             "sha256": "see data/raw/manifest.yaml",
             "role": "TTF Jun-2026 roll-clean daily ($/MWh, normalised to 100 at 2026-02-27)"},
        ],
        produced_by="code/05_figures/fig_event_chronology.py",
        pap_version="exploratory",
        seed=None,
    )
    print(f"wrote {OUT_PDF}.lineage.yaml")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
