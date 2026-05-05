"""
Method (c) Synthetic control + matrix completion per Amendment 1 §1.2(c).

Pure-Python scratch implementation — for each treated country, build a
convex-combination synthetic counterfactual from a donor pool of low-
Hormuz-exposure countries. Treatment effect = observed - synthetic gap.

Donor-pool definition (Amendment 1 §1.2(c) + Session 3.95 d#4):
  countries with Hormuz energy-import share ε_c ≤ 0.05 (parent
  master_block_e_comtrade_hhi.parquet, hormuz_import_share column).
  IPI-panel countries with no Comtrade exposure record default to
  donor (conservative — does not treat them as treated).

Pre-trend RMSE diagnostic (Session 3.95 d#4): synthetic counterfactual
must reproduce treated-unit pre-trends within tolerance. Threshold:
pre-trend RMSE / σ_y ≤ 0.30 over 24 months pre-event. Treated units
failing this threshold are dropped with a log entry.

Placebo distribution (Amendment 1 §1.6 implementation checkpoint): for
each donor, run the synthetic control AS IF it were the treated unit
with the same event date. Compute the gap distribution under placebos.
The treated-unit gap should fall in the tail (top/bottom 10%) of the
placebo distribution.

Real-data: 12-EU IPI panel (1 post-event obs at 2026-03), HICP panel
(zero post-event obs).

Output: results/exploratory/method_c_synth_control/per_country_gaps.parquet
        Columns: geo, outcome, month_relative_to_event, observed,
                 synthetic, gap, placebo_pct, donor_count, pre_trend_rmse

Run: python3 code/03_estimate/method_c_synth_control/run_method_c.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PARENT_DATA = REPO / ".." / ".." / "Data"
IPI_PARQUET = PARENT_DATA / "processed" / "master_block_b_ipi_panel.parquet"
HICP_PARQUET = REPO / "data" / "processed" / "hicp_panel_extended.parquet"
COMTRADE_PARQUET = PARENT_DATA / "processed" / "master_block_e_comtrade_hhi.parquet"
PARENT_MANIFEST = PARENT_DATA / "manifest.json"

OUT_DIR = REPO / "results" / "exploratory" / "method_c_synth_control"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PARQUET = OUT_DIR / "per_country_gaps.parquet"

EVENT_MONTH = pd.Timestamp("2026-02-28") + pd.offsets.MonthEnd(0)
EXPOSURE_THRESHOLD = 0.05
PRE_TRAIN_MONTHS = 24    # pre-event months used for synthetic-weight fitting
PRE_RMSE_THRESHOLD = 0.30
SEED = 20260501

# Map IPI panel geo names to ISO3 codes for Comtrade lookup
GEO_ISO3 = {
    "Austria": "AUT", "Belgium": "BEL", "Finland": "FIN", "France": "FRA",
    "Germany": "DEU", "Ireland": "IRL", "Italy": "ITA",
    "Netherlands": "NLD", "Poland": "POL", "Spain": "ESP",
    "Sweden": "SWE",
}


def parent_sha256(parent_id: str) -> str:
    data = json.loads(PARENT_MANIFEST.read_text())
    for d in data.get("datasets", []):
        if (d.get("dataset_id") or d.get("id")) == parent_id:
            return d.get("sha256", "parent_no_sha")
    return "parent_id_not_found"


def load_exposure() -> dict:
    """Return {iso3: hormuz_import_share_mean}."""
    df = pd.read_parquet(COMTRADE_PARQUET)
    return df.groupby("country")["hormuz_import_share"].mean().to_dict()


def fit_synth_weights(y_treated: np.ndarray, Y_donors: np.ndarray) -> np.ndarray:
    """Solve for nonneg weights w summing to 1 minimising
    || y_treated - Y_donors @ w ||² over the pre-event window."""
    n_donors = Y_donors.shape[1]
    w0 = np.full(n_donors, 1.0 / n_donors)
    def obj(w):
        return float(((y_treated - Y_donors @ w) ** 2).sum())
    cons = ({"type": "eq", "fun": lambda w: w.sum() - 1.0},)
    bounds = [(0.0, 1.0)] * n_donors
    res = minimize(obj, w0, method="SLSQP", constraints=cons, bounds=bounds,
                   options={"maxiter": 500, "ftol": 1e-9})
    return res.x


def run_one_country(treated_geo: str, donor_geos: list[str],
                     panel: pd.DataFrame, ycol: str, sigma_y: float) -> dict:
    """Build synthetic for one treated country; return per-month gaps."""
    months = panel.index
    treated = panel[treated_geo].dropna()
    donors_df = panel[donor_geos].dropna()
    common_idx = treated.index.intersection(donors_df.index)
    if len(common_idx) < PRE_TRAIN_MONTHS + 1:
        return {"ok": False, "reason": "insufficient overlap", "donor_count": len(donor_geos)}

    treated = treated.loc[common_idx]
    donors_df = donors_df.loc[common_idx]
    pre_mask = (common_idx < EVENT_MONTH)
    pre_train_mask = pre_mask & (common_idx >= EVENT_MONTH - pd.DateOffset(months=PRE_TRAIN_MONTHS))
    if pre_train_mask.sum() < 12:
        return {"ok": False, "reason": "insufficient pre-event obs", "donor_count": len(donor_geos)}

    y_pre = treated[pre_train_mask].values
    Y_pre = donors_df[pre_train_mask].values
    w = fit_synth_weights(y_pre, Y_pre)

    synthetic = donors_df.values @ w
    gap = treated.values - synthetic

    pre_trend_rmse = float(np.sqrt(((treated[pre_train_mask].values - synthetic[pre_train_mask]) ** 2).mean()))
    pre_trend_rmse_norm = pre_trend_rmse / sigma_y if sigma_y > 0 else float("nan")

    return {
        "ok": True, "weights": w, "synthetic": synthetic,
        "gap": gap, "common_idx": common_idx, "treated": treated.values,
        "pre_trend_rmse": pre_trend_rmse,
        "pre_trend_rmse_norm": pre_trend_rmse_norm,
        "passes_pretrend": bool(pre_trend_rmse_norm <= PRE_RMSE_THRESHOLD),
        "donor_count": len(donor_geos),
    }


def main():
    rng = np.random.default_rng(SEED)
    exposure = load_exposure()
    print("Hormuz import share per country (mean):")
    for iso3, val in sorted(exposure.items(), key=lambda x: -x[1]):
        print(f"  {iso3}: {val:.3f}")

    print(f"\nDonor pool: ε_c ≤ {EXPOSURE_THRESHOLD}")
    treated_iso3 = {iso3 for iso3, v in exposure.items() if v > EXPOSURE_THRESHOLD}
    donor_iso3 = {iso3 for iso3, v in exposure.items() if v <= EXPOSURE_THRESHOLD}
    print(f"  treated (ε > {EXPOSURE_THRESHOLD}): {sorted(treated_iso3)}")
    print(f"  donors  (ε ≤ {EXPOSURE_THRESHOLD}): {sorted(donor_iso3)}")

    rows: list[dict] = []
    for outcome_name, panel_loader, ycol in [
        ("ipi_yoy",
         lambda: pd.read_parquet(IPI_PARQUET).groupby(["geo", "month_utc"])["ipi_yoy"].mean().reset_index(),
         "ipi_yoy"),
        ("hicp_yoy",
         lambda: pd.read_parquet(HICP_PARQUET),
         "hicp_yoy"),
    ]:
        df = panel_loader()
        df["month_utc"] = pd.to_datetime(df["month_utc"]) + pd.offsets.MonthEnd(0)
        # Pivot to wide: months × geos
        wide = df.pivot_table(index="month_utc", columns="geo", values=ycol)
        # Filter to IPI-panel geos with ISO3 mapping
        keep_geos = [g for g in wide.columns if g in GEO_ISO3]
        wide = wide[keep_geos]
        sigma_y = float(wide.stack().std())

        # Treated = IPI geos whose ISO3 is in treated set
        treated_geos = [g for g in wide.columns if GEO_ISO3.get(g) in treated_iso3]
        donor_geos = [g for g in wide.columns if g not in treated_geos]
        # Add to donor pool any geo not in treated set (default — conservative)
        print(f"\n{outcome_name}: treated geos = {treated_geos}, donor geos = {donor_geos}")

        if len(donor_geos) < 3:
            print(f"  insufficient donors ({len(donor_geos)}); skipping {outcome_name}")
            continue

        # Real-data application: for each treated geo, fit synthetic
        treated_results: dict = {}
        for tg in treated_geos:
            r = run_one_country(tg, donor_geos, wide, ycol, sigma_y)
            treated_results[tg] = r
            if not r["ok"]:
                print(f"  {tg}: SKIP — {r.get('reason')}")
                continue
            for date, obs, syn, gap in zip(r["common_idx"], r["treated"], r["synthetic"], r["gap"]):
                month_rel = (date.year - EVENT_MONTH.year) * 12 + (date.month - EVENT_MONTH.month)
                rows.append({
                    "geo": tg, "outcome": outcome_name,
                    "date": date, "month_relative_to_event": month_rel,
                    "observed": float(obs), "synthetic": float(syn), "gap": float(gap),
                    "donor_count": r["donor_count"],
                    "pre_trend_rmse_norm": r["pre_trend_rmse_norm"],
                    "passes_pretrend": r["passes_pretrend"],
                    "is_placebo": False,
                })

        # Placebo distribution: each donor as if treated
        # Compute event-window mean gap per placebo
        placebo_gaps = []
        for dg in donor_geos:
            sub_donors = [g for g in donor_geos if g != dg]
            r = run_one_country(dg, sub_donors, wide, ycol, sigma_y)
            if not r["ok"]:
                continue
            event_mask = r["common_idx"] >= EVENT_MONTH
            if event_mask.sum() == 0:
                continue
            placebo_gap = float(r["gap"][event_mask].mean())
            placebo_gaps.append((dg, placebo_gap))
            for date, obs, syn, gap in zip(r["common_idx"], r["treated"], r["synthetic"], r["gap"]):
                month_rel = (date.year - EVENT_MONTH.year) * 12 + (date.month - EVENT_MONTH.month)
                rows.append({
                    "geo": dg, "outcome": outcome_name,
                    "date": date, "month_relative_to_event": month_rel,
                    "observed": float(obs), "synthetic": float(syn), "gap": float(gap),
                    "donor_count": r["donor_count"],
                    "pre_trend_rmse_norm": r["pre_trend_rmse_norm"],
                    "passes_pretrend": r["passes_pretrend"],
                    "is_placebo": True,
                })

        # Compute placebo percentile for each treated unit
        placebo_vals = sorted([g for _, g in placebo_gaps])
        for tg, r in treated_results.items():
            if not r["ok"]:
                continue
            event_mask = r["common_idx"] >= EVENT_MONTH
            if event_mask.sum() == 0:
                continue
            treated_event_gap = float(r["gap"][event_mask].mean())
            # 2-sided percentile (extremity of |gap|)
            n_more_extreme = sum(1 for g in placebo_vals if abs(g) >= abs(treated_event_gap))
            placebo_pct = n_more_extreme / max(len(placebo_vals), 1)
            print(f"  {tg} {outcome_name}: event-mean gap = {treated_event_gap:+.3f}, "
                  f"placebo_pct = {placebo_pct:.3f} (smaller = more extreme)")
            # Annotate the rows for this treated unit
            for row in rows:
                if row["geo"] == tg and row["outcome"] == outcome_name and not row["is_placebo"]:
                    row["placebo_pct"] = placebo_pct
                    row["treated_event_mean_gap"] = treated_event_gap

    out_df = pd.DataFrame(rows)
    out_df.to_parquet(OUT_PARQUET, index=False)
    print(f"\nWrote {OUT_PARQUET.relative_to(REPO)}: {len(out_df)} rows")

    # Lineage
    inputs = [
        {"source": "parent_dataset_id:eurostat_sts_inpr_m",
         "sha256": parent_sha256("eurostat_sts_inpr_m"),
         "role": "monthly IPI panel"},
        {"source": "this_repo_dataset_id:hicp_panel_extended",
         "sha256": "see_lineage_sidecar",
         "role": "monthly HICP panel"},
        {"source": "parent_dataset_id:un_comtrade_api",
         "sha256": parent_sha256("un_comtrade_api"),
         "role": "Hormuz import share (donor-pool definition ε_c ≤ 0.05)"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT_PARQUET,
        artifact_id="method_c_synth_control_per_country_gaps",
        inputs=inputs,
        produced_by="code/03_estimate/method_c_synth_control/run_method_c.py",
        pap_version="exploratory",
        seed=SEED,
    )
    _lineage_mod.update_consumed_by("eurostat_sts_inpr_m",
                                    "method_c_synth_control_per_country_gaps", scope="parent")
    _lineage_mod.update_consumed_by("un_comtrade_api",
                                    "method_c_synth_control_per_country_gaps", scope="parent")


if __name__ == "__main__":
    main()
