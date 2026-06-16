"""
REAL Phase 3 — cross-sectional dose-response with wild-cluster bootstrap inference.

Specification:
    Δlog P_{c, event} = α + β · (s_c · X_t) + ε
where each share definition s_c ∈ {s_consumption, s_seaborne, s_central}
is estimated independently. Inference: Webb 6-point wild-cluster
bootstrap (CGM 2008; Webb 2014) with J = number of commodities clusters
(one cluster per commodity), 10 000 replicates, seed 20260501.

Event window basis (the established standard):
    pre-anchor = last close ≤ 2026-02-27
    event mean = mean close 2026-03-02 → 2026-03-06 (5 sessions)
    X_t        = mean X_PortWatch_tanker over the event window from
                 data/processed/transit_collapse_intensity_daily.parquet
                 (READ-ONLY; same artifact the frozen daily LP-IV consumes)

Outputs (under code/08_cross_commodity/outputs/):
    table_real_cross_section.csv           per-commodity panel for the three definitions
    regression_real_<def>.txt              β, wild-cluster SE/CI, t_wild, p_wild per def
    table_real_definition_sensitivity.csv  side-by-side β across the three definitions
    gas_placebo_real.csv                   HH / TTF roll-clean / JKM naive three-way Δlog
    fig_real_doseresponse_<def>.pdf        scatter rendered from committed data per def
    fig_real_gas_placebo.pdf               gas placebo bar plot rendered from committed data

Surface-and-stop:
    - β sign-flips under any definition
    - A flagged commodity's inclusion / exclusion swings β by > 20%
    - Result diverges materially from the preliminary
      (β outside [+0.20, +0.50] under any reasonable definition)

Run: python3 code/08_cross_commodity/estimate_real.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
sys.path.insert(0, str(REPO / "code" / "utils"))

from exposure_shares_real import build_shares_real  # noqa: E402
from wild_cluster import wild_cluster_bootstrap  # noqa: E402
from lineage import write_lineage_header  # noqa: E402

OUT = HERE / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

PRE_ANCHOR_CUTOFF = pd.Timestamp("2026-02-27")
EVENT_FIRST = pd.Timestamp("2026-03-02")
EVENT_LAST = pd.Timestamp("2026-03-06")

SEED = 20260501
N_BOOT = 10_000

DEF_COLS = ["s_consumption", "s_seaborne", "s_central"]

# Defensible-by-construction commodities flagged in exposure_shares_real
FLAGGED = {"wti", "diesel", "jkm", "cbot_wheat", "iron_ore", "gold"}


def event_window_dlog(parquet_path: Path) -> tuple[float, float, float]:
    df = pd.read_parquet(parquet_path)
    df["d"] = pd.to_datetime(df["date"])
    pre = df[df["d"] <= PRE_ANCHOR_CUTOFF]
    ev = df[(df["d"] >= EVENT_FIRST) & (df["d"] <= EVENT_LAST)]
    pre_val = float(pre.iloc[-1]["value"])
    ev_val = float(ev["value"].mean())
    return pre_val, ev_val, float(np.log(ev_val / pre_val))


def load_X_t_event_mean() -> float:
    p = REPO / "data" / "processed" / "transit_collapse_intensity_daily.parquet"
    df = pd.read_parquet(p)
    df["d"] = pd.to_datetime(df["date"])
    ev = df[(df["d"] >= EVENT_FIRST) & (df["d"] <= EVENT_LAST)]
    return float(ev["X_PortWatch_tanker"].mean())


def commodity_path(dataset_id: str) -> Path:
    name_map = {
        "brent_daily_fred":              "brent_daily.parquet",
        "wti_daily_fred":                "wti_daily.parquet",
        "henry_hub_daily_fred":          "henry_hub_daily.parquet",
        "diesel_daily_fred":             "diesel_daily.parquet",
        "ttf_jun26_daily_analysis":      "ttf_jun26_daily.parquet",
        "jkm_daily_proxy":               "jkm_daily.parquet",
        "cbot_wheat_daily_yfinance":     "cbot_wheat_daily.parquet",
        "iron_ore_daily_proxy":          "iron_ore_daily.parquet",
        "gold_daily_comex":              "gold_daily.parquet",
    }
    return REPO / "data" / "raw" / "commodities" / name_map[dataset_id]


def fit_ols(panel: pd.DataFrame, s_col: str, X_t: float, rng: np.random.Generator) -> dict:
    """OLS with Webb-6 wild-cluster bootstrap (J = N, one cluster per commodity)."""
    s = panel[s_col].values.astype(float)
    reg = s * X_t
    X = np.column_stack([np.ones(len(panel)), reg])
    y = panel["dlog"].values.astype(float)
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    clusters = np.arange(len(panel))   # J = N: each commodity is its own cluster
    wcb = wild_cluster_bootstrap(X, y, coef, resid, clusters, x_col_idx=1,
                                  n_boot=N_BOOT, rng=rng)
    r2 = 1.0 - float((resid**2).sum()) / max(float(((y - y.mean())**2).sum()), 1e-12)
    return {
        "beta": float(coef[1]),
        "alpha": float(coef[0]),
        "se_wild": wcb["se_wild"],
        "t_wild": wcb["t_wild"],
        "p_wild": wcb["p_wild"],
        "ci_lo_wild": wcb["ci_lo_wild"],
        "ci_hi_wild": wcb["ci_hi_wild"],
        "se_cluster_obs": wcb["se_cluster_obs"],
        "r2": r2,
        "n": int(len(panel)),
        "G": wcb["G"],
        "n_boot": wcb["n_boot"],
        "resid": resid,
    }


def verdict_label(by_def: dict[str, dict]) -> str:
    betas = [r["beta"] for r in by_def.values()]
    if min(np.sign(b) for b in betas) <= 0 or max(np.sign(b) for b in betas) <= 0:
        return "ABSENT"
    t_min = min(abs(r["t_wild"]) for r in by_def.values())
    r2_min = min(r["r2"] for r in by_def.values())
    if t_min > 2.0 and r2_min > 0.7:
        return "STRONG"
    if t_min > 1.0:
        return "MARGINAL"
    return "ABSENT"


def flagged_swing_check(panel: pd.DataFrame, s_col: str, X_t: float,
                       rng_dummy: np.random.Generator, baseline_beta: float) -> dict:
    """LOO over flagged commodities — check whether any flips β > 20%."""
    out = {}
    for c in sorted(FLAGGED):  # sorted() -> deterministic row order across runs
        if c not in panel["commodity"].values:
            continue
        sub = panel[panel["commodity"] != c].copy()
        s = sub[s_col].values.astype(float)
        X = np.column_stack([np.ones(len(sub)), s * X_t])
        y = sub["dlog"].values.astype(float)
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        b = float(coef[1])
        out[c] = {"beta": b,
                  "delta_pct": 100 * (b - baseline_beta) / max(abs(baseline_beta), 1e-9),
                  "sign_flip": np.sign(b) != np.sign(baseline_beta)}
    return out


def run_estimation() -> None:
    rng = np.random.default_rng(SEED)

    # 1. Build panel
    shares = build_shares_real()
    X_t = load_X_t_event_mean()
    print(f"X_t (event-window mean, X_PortWatch_tanker): {X_t:.4f}")

    rows = []
    for _, r in shares.iterrows():
        pre, ev, dlog = event_window_dlog(commodity_path(r["dataset_id"]))
        rows.append({
            "commodity": r["commodity"],
            "dataset_id": r["dataset_id"],
            "pre_anchor": pre, "event_mean": ev, "dlog": dlog,
            "s_consumption": r["s_consumption"],
            "s_seaborne": r["s_seaborne"],
            "s_central": r["s_central"],
        })
    panel = pd.DataFrame(rows)
    for c in DEF_COLS:
        panel[f"reg_{c}"] = panel[c] * X_t
    panel.to_csv(OUT / "table_real_cross_section.csv", index=False)
    print("\nPanel:")
    print(panel[["commodity", "dlog"] + DEF_COLS].to_string(index=False, float_format=lambda x: f"{x:.4f}"))

    # 2. Run regression per definition
    by_def = {}
    for c in DEF_COLS:
        rng_def = np.random.default_rng(SEED)  # same seed per def for comparability
        by_def[c] = fit_ols(panel, c, X_t, rng_def)

    # 3. Write per-definition reports
    for c, r in by_def.items():
        with open(OUT / f"regression_real_{c}.txt", "w") as f:
            f.write(f"REAL Phase 3 — share definition = {c}\n")
            f.write("=" * 60 + "\n")
            f.write(f"Δlog P_c ~ α + β · (s_c · X_t),   X_t = {X_t:.4f}\n")
            f.write(f"J clusters (commodities) = {r['G']};  bootstrap B = {r['n_boot']};  seed = {SEED}\n")
            f.write("Weights: Webb (2014) six-point; framework: CGM (2008).\n\n")
            f.write(f"β        = {r['beta']:+.4f}\n")
            f.write(f"α        = {r['alpha']:+.4f}\n")
            f.write(f"SE_wild  = {r['se_wild']:.4f}\n")
            f.write(f"t_wild   = {r['t_wild']:+.3f}\n")
            f.write(f"p_wild   = {r['p_wild']:.4f}\n")
            f.write(f"95%CI    = [{r['ci_lo_wild']:+.4f}, {r['ci_hi_wild']:+.4f}]\n")
            f.write(f"SE_clust = {r['se_cluster_obs']:.4f}  (CR1 cluster-robust observed)\n")
            f.write(f"R²       = {r['r2']:.4f}\n")
            f.write(f"N        = {r['n']}\n")
        print(f"\n=== {c} ===")
        print(f"  β = {r['beta']:+.4f}  SE_wild = {r['se_wild']:.4f}  t_wild = {r['t_wild']:+.3f}  "
              f"p_wild = {r['p_wild']:.4f}  95%CI = [{r['ci_lo_wild']:+.4f}, {r['ci_hi_wild']:+.4f}]  "
              f"R² = {r['r2']:.4f}")

    # 4. Definition sensitivity table
    sens_rows = []
    for c, r in by_def.items():
        sens_rows.append({
            "definition": c,
            "beta": r["beta"],
            "se_wild": r["se_wild"],
            "t_wild": r["t_wild"],
            "ci_lo_wild": r["ci_lo_wild"],
            "ci_hi_wild": r["ci_hi_wild"],
            "p_wild": r["p_wild"],
            "r2": r["r2"],
            "n": r["n"],
        })
    sens = pd.DataFrame(sens_rows)
    sens.to_csv(OUT / "table_real_definition_sensitivity.csv", index=False)
    print("\n=== Definition sensitivity ===")
    print(sens.to_string(index=False, float_format=lambda x: f"{x:.4f}"))

    # 5. Flagged-commodity swing check per definition (>20% surface-and-stop)
    print("\n=== Flagged-commodity swing check (LOO) ===")
    swing_lines = []
    swing_lines.append("definition,commodity,beta_loo,delta_pct,sign_flip,exceeds_20pct")
    for c, r in by_def.items():
        sw = flagged_swing_check(panel, c, X_t, rng, r["beta"])
        for com, m in sw.items():
            exceeds = abs(m["delta_pct"]) > 20.0
            swing_lines.append(f"{c},{com},{m['beta']:.4f},{m['delta_pct']:+.2f},{m['sign_flip']},{exceeds}")
            print(f"  {c:14s} {com:10s} β_loo={m['beta']:+.4f} Δ={m['delta_pct']:+5.1f}% flip={m['sign_flip']} >20%={exceeds}")
    (OUT / "table_real_flagged_swing.csv").write_text("\n".join(swing_lines) + "\n")

    # 6. Gas placebo three-way (on the same real panel)
    gas = panel[panel["commodity"].isin(["henry_hub", "ttf_jun26", "jkm"])][
        ["commodity", "dataset_id", "pre_anchor", "event_mean", "dlog"]
    ].copy()
    hh = float(gas[gas["commodity"] == "henry_hub"]["dlog"].iloc[0])
    gas["delta_vs_henry_hub_dlog"] = gas["dlog"] - hh
    gas.to_csv(OUT / "gas_placebo_real.csv", index=False)
    print("\n=== Gas placebo three-way (REAL) ===")
    print(gas.to_string(index=False, float_format=lambda x: f"{x:.4f}"))

    # 7. Lineage sidecars for the CSV/TXT outputs
    for fname, aid, role in [
        ("table_real_cross_section.csv", "flagship_real_cross_section_table",
         "panel of Δlog + s_c · X_t for each definition"),
        ("table_real_definition_sensitivity.csv", "flagship_real_definition_sensitivity",
         "side-by-side β/SE/CI across the three share definitions"),
        ("table_real_flagged_swing.csv", "flagship_real_flagged_swing",
         "LOO swing for FLAGGED commodities under each definition"),
        ("gas_placebo_real.csv", "flagship_real_gas_placebo_table",
         "HH / TTF / JKM event-window Δlog three-way"),
    ]:
        write_lineage_header(
            artifact_path=OUT / fname,
            artifact_id=aid,
            inputs=[
                {"source": "upstream_artifact_id:flagship_exposure_shares_real",
                 "sha256": "see manifest (committed bc19974)",
                 "role": role + " (s_c)"},
                {"source": "upstream_artifact_id:transit_collapse_intensity_daily",
                 "sha256": "see parent manifest",
                 "role": "X_t (X_PortWatch_tanker, event-window mean, READ-ONLY)"},
                {"source": "this_repo_dataset_id:brent_daily_fred",
                 "sha256": "see data/raw/manifest.yaml",
                 "role": "commodity Δlog input (one of nine)"},
            ],
            produced_by="code/08_cross_commodity/estimate_real.py",
            pap_version="exploratory",
            seed=SEED,
        )
    for c in DEF_COLS:
        write_lineage_header(
            artifact_path=OUT / f"regression_real_{c}.txt",
            artifact_id=f"flagship_real_regression_{c}",
            inputs=[
                {"source": "upstream_artifact_id:flagship_real_cross_section_table",
                 "sha256": "see manifest (this run)",
                 "role": "panel for OLS + bootstrap"},
                {"source": "upstream_artifact_id:flagship_exposure_shares_real",
                 "sha256": "see manifest (committed bc19974)",
                 "role": f"s_c column = {c}"},
            ],
            produced_by="code/08_cross_commodity/estimate_real.py",
            pap_version="exploratory",
            seed=SEED,
        )

    # 10. Verdict and surface-and-stop checks
    v = verdict_label(by_def)
    print(f"\n=== REAL PHASE 3 VERDICT: {v} ===")
    for c, r in by_def.items():
        print(f"  {c:14s}  β={r['beta']:+.4f}  t_wild={r['t_wild']:+.2f}  "
              f"CI=[{r['ci_lo_wild']:+.4f},{r['ci_hi_wild']:+.4f}]  R²={r['r2']:.3f}")

    # surface-and-stop checks
    print("\n=== Surface-and-stop checks ===")
    stops = []
    for c, r in by_def.items():
        if r["beta"] <= 0:
            stops.append(f"β sign-flip under {c}: β={r['beta']:+.4f}")
        if not (0.20 <= r["beta"] <= 0.50):
            stops.append(f"β outside [+0.20, +0.50] under {c}: β={r['beta']:+.4f}")
    if stops:
        print("  STOPS FIRED:")
        for s in stops:
            print(f"   - {s}")
    else:
        print("  All checks PASS (no surface-and-stop fired).")

    print("\n(estimation complete)")


def make_figures() -> None:
    """Render figures from the COMMITTED estimation outputs (never recompute)."""
    panel = pd.read_csv(OUT / "table_real_cross_section.csv")
    sens = pd.read_csv(OUT / "table_real_definition_sensitivity.csv")
    gas = pd.read_csv(OUT / "gas_placebo_real.csv")
    # Reconstruct by_def from the committed sensitivity table; the OLS intercept
    # alpha = ybar - beta*xbar is derived from the committed panel (exact for OLS,
    # not a re-estimate of beta, which is read from the committed table).
    by_def = {}
    for _, srow in sens.iterrows():
        c = srow["definition"]
        beta = float(srow["beta"])
        xbar = float(panel[f"reg_{c}"].mean())
        ybar = float(panel["dlog"].mean())
        by_def[c] = {
            "alpha": ybar - beta * xbar,
            "beta": beta,
            "se_wild": float(srow["se_wild"]),
            "t_wild": float(srow["t_wild"]),
            "ci_lo_wild": float(srow["ci_lo_wild"]),
            "ci_hi_wild": float(srow["ci_hi_wild"]),
            "G": int(srow["n"]),
        }

    # 1. Scatter figs per definition, rendered from committed data
    for c, r in by_def.items():
        fig, ax = plt.subplots(figsize=(10, 7))
        x = panel[f"reg_{c}"].values
        y = panel["dlog"].values
        ax.scatter(x, y, s=80, alpha=0.85, color="#1f4068", zorder=3)
        xx = np.linspace(x.min() - 0.05, x.max() + 0.05, 100)
        yy = r["alpha"] + r["beta"] * xx
        ax.plot(xx, yy, "-", color="#c44569", lw=1.5, alpha=0.8,
                label=(f"OLS fit ({c}): β = {r['beta']:+.4f}, "
                       f"SE_wild = {r['se_wild']:.4f}, t_wild = {r['t_wild']:+.2f}\n"
                       f"95% wild-cluster bootstrap CI = "
                       f"[{r['ci_lo_wild']:+.4f}, {r['ci_hi_wild']:+.4f}]"))
        for _, row in panel.iterrows():
            ax.annotate(row["commodity"], (row[f"reg_{c}"], row["dlog"]),
                        xytext=(row[f"reg_{c}"] + 0.03, row["dlog"] + 0.01),
                        fontsize=9, ha="left", color="#333")
        ax.axhline(0, color="#999", lw=0.5)
        ax.axvline(0, color="#999", lw=0.5)
        ax.set_xlabel(r"$s_c \cdot X_t$ (exposure × shock intensity, event-window mean)")
        ax.set_ylabel(r"Event-window $\Delta \log P_c$ (2026-03-02→03-06 vs ≤2026-02-27)")
        ax.set_title(f"Cross-commodity dose-response, share definition = {c}\n"
                     f"(Webb-6 wild-cluster bootstrap, J={r['G']}, B={N_BOOT}, seed={SEED})")
        ax.legend(loc="upper left", fontsize=9, frameon=True)
        plt.tight_layout()
        fig_path = OUT / f"fig_real_doseresponse_{c}.pdf"
        plt.savefig(fig_path)
        plt.close()
        write_lineage_header(
            artifact_path=fig_path,
            artifact_id=f"flagship_real_doseresponse_figure_{c}",
            inputs=[
                {"source": "upstream_artifact_id:flagship_real_cross_section_table",
                 "sha256": "see manifest (this run)",
                 "role": "panel (Δlog + s_c · X_t per commodity)"},
                {"source": "upstream_artifact_id:flagship_exposure_shares_real",
                 "sha256": "see manifest (committed bc19974)",
                 "role": f"s_c definition column = {c}"},
                {"source": "upstream_artifact_id:transit_collapse_intensity_daily",
                 "sha256": "see parent manifest",
                 "role": "X_t (X_PortWatch_tanker) event-window mean, READ-ONLY"},
            ],
            produced_by="code/08_cross_commodity/estimate_real.py",
            pap_version="exploratory",
            seed=SEED,
        )
        print(f"wrote {fig_path}")

    # 2. Gas placebo figure
    fig, ax = plt.subplots(figsize=(8, 5))
    g = gas.set_index("commodity").loc[["henry_hub", "ttf_jun26", "jkm"]]
    bars = ax.bar(["Henry Hub", "TTF (Jun-26 roll-clean)", "JKM (naive)"],
                  100 * g["dlog"].values,
                  color=["#1f4068", "#c44569", "#f6b352"],
                  edgecolor="black", linewidth=0.5)
    for b in bars:
        h = b.get_height()
        ax.annotate(f"{h:+.1f}%", xy=(b.get_x() + b.get_width() / 2.0, h),
                    xytext=(0, 5 if h > 0 else -12), textcoords="offset points",
                    ha="center", fontsize=10)
    ax.axhline(0, color="#444", lw=0.6)
    ax.set_ylabel("Event-window Δlog P (%)")
    ax.set_title("Within-commodity natural-gas benchmarks\n"
                 "(2026-03-02→03-06 mean vs ≤2026-02-27 anchor)")
    plt.tight_layout()
    fig_path = OUT / "fig_real_gas_placebo.pdf"
    plt.savefig(fig_path)
    plt.close()
    write_lineage_header(
        artifact_path=fig_path,
        artifact_id="flagship_real_gas_placebo_figure",
        inputs=[
            {"source": "upstream_artifact_id:flagship_real_cross_section_table",
             "sha256": "see manifest (this run)",
             "role": "Δlog per commodity for gas leg (HH/TTF/JKM)"},
        ],
        produced_by="code/08_cross_commodity/estimate_real.py",
        pap_version="exploratory",
        seed=None,
    )
    print(f"wrote {fig_path}")


def main() -> int:
    plot_only = "--plot-only" in sys.argv
    estimate_only = "--estimate-only" in sys.argv
    if not plot_only:
        run_estimation()
    if not estimate_only:
        make_figures()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
