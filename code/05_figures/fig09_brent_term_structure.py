"""
Figure 9 — Brent term-structure around the 2026-02-28 Hormuz event.

Two-panel time-series plot:
  Top:    Daily closes (USD/bbl) for BZ=F (front-month continuous),
          BZN26.NYM (July 2026 deferred), BZX26.NYM (November 2026
          deferred). Vertical reference line at 2026-02-28.
  Bottom: Spread M3-M1 (deferred minus front-month, USD/bbl). Negative
          values indicate backwardation. Same vertical reference line.

Input:  data/raw/brent_term_structure_daily.parquet
Output: results/exploratory/figures/fig9_brent_term_structure.pdf
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

IN = REPO / "data" / "raw" / "brent_term_structure_daily.parquet"
OUT = REPO / "results" / "exploratory" / "figures" / "fig9_brent_term_structure.pdf"

EVENT_DATE = pd.Timestamp("2026-02-28")


def main() -> int:
    df = pd.read_parquet(IN)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    print(f"Read {IN.relative_to(REPO)}: {len(df)} rows")
    m3_ticker = df["contract_id_m3"].dropna().iloc[0] if df["contract_id_m3"].notna().any() else "M3"
    m6_ticker = df["contract_id_m6"].dropna().iloc[0] if df["contract_id_m6"].notna().any() else None

    fig, axes = plt.subplots(2, 1, figsize=(8.0, 6.0), sharex=True,
                             gridspec_kw={"height_ratios": [2.2, 1.0]})

    ax = axes[0]
    ax.plot(df["date"], df["brent_m1_close"], label="Front-month (BZ=F)",
            color="black", linewidth=1.2)
    ax.plot(df["date"], df["brent_m3_close"],
            label=f"~July 2026 deferred ({m3_ticker})",
            color="tab:blue", linewidth=1.2, linestyle="-")
    if m6_ticker is not None and df["brent_m6_close"].notna().any():
        ax.plot(df["date"], df["brent_m6_close"],
                label=f"~Nov 2026 deferred ({m6_ticker})",
                color="tab:orange", linewidth=1.0, linestyle="--")
    ax.axvline(EVENT_DATE, color="red", linestyle=":", linewidth=1.0,
               alpha=0.7, label="2026-02-28 event")
    ax.set_ylabel("USD/bbl")
    ax.set_title("Brent crude futures: front-month vs deferred-contract closes")
    ax.legend(loc="best", fontsize=8, frameon=True)
    ax.grid(True, alpha=0.3)

    ax2 = axes[1]
    ax2.plot(df["date"], df["m3_minus_m1"], color="tab:blue", linewidth=1.2,
             label=f"{m3_ticker} − BZ=F")
    if m6_ticker is not None and df["m6_minus_m1"].notna().any():
        ax2.plot(df["date"], df["m6_minus_m1"], color="tab:orange",
                 linewidth=1.0, linestyle="--", label=f"{m6_ticker} − BZ=F")
    ax2.axhline(0.0, color="grey", linewidth=0.7, alpha=0.6)
    ax2.axvline(EVENT_DATE, color="red", linestyle=":", linewidth=1.0,
                alpha=0.7)
    ax2.set_ylabel("Spread (USD/bbl)")
    ax2.set_xlabel("Date")
    ax2.set_title("Deferred-minus-front spread: negative = backwardation")
    ax2.legend(loc="best", fontsize=8, frameon=True)
    ax2.grid(True, alpha=0.3)

    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {OUT.relative_to(REPO)}")

    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="fig9_brent_term_structure",
        inputs=[
            {"source": "this_repo_dataset_id:brent_term_structure_daily",
             "sha256": "see data/raw/brent_term_structure_daily.parquet.lineage.yaml",
             "role": "Daily M1/M3/M6 Brent futures closes and spreads"},
        ],
        produced_by="code/05_figures/fig09_brent_term_structure.py",
        pap_version="exploratory",
        seed=None,  # Deterministic plot; no RNG.
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
