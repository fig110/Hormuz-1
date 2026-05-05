# Daily HICP Inflation Imputation — Model Specification

Status: written 2026-05-05 (Session 4-resume).
Authoritative spec source: blueprint §6.2.2; PAP §9.1 (narrowed by Amendment 2).
Toolchain: pure-Python `numpy` / `scipy` (Amendment 2 §2.3 Decision 4 fallback path; `midas-pro` not on PyPI).
Seed: `SEED = 20260501` (CLAUDE.md §9).

---

## 1. Specification

### 1.1 Anchor model (training equation, monthly)

Let τ index calendar months (month-end timestamps). The training fit minimises
sum-of-squares of

    π_τ^(m)  =  α
              + β · Σ_{k=1..K} W(k; θ) · π_(τ-k)^(m)
              + γ_brent · Δlog(Brent_τ)
              + γ_eur   · Δlog(EURUSD_τ)
              + ε_τ

where:

| Symbol | Meaning |
|---|---|
| `π_τ^(m)` | Euro area HICP year-on-year inflation (%), month τ |
| `K` | Lag depth (months); default `K = 12` |
| `W(k; θ)` | Weighting function, three specs (§1.2) |
| `Δlog(Brent_τ)` | Log monthly average Brent / log lag-1 monthly average Brent |
| `Δlog(EURUSD_τ)` | Same construction for ECB EUR/USD reference rate |
| `α, β, γ_brent, γ_eur` | Linear coefficients, fit by OLS conditional on weights |
| `θ` | Weighting-function parameters, fit by Powell minimisation |

### 1.2 Weighting schemes

Three are implemented in `code/02_impute/inflation/midas.py`; Test 4 sensitivity
varies across them.

1. **Beta polynomial** (Ghysels-Santa-Clara-Valkanov 2004, eq. 4.5).
   `W(k; θ_1, θ_2) ∝ x^(θ_1−1) · (1−x)^(θ_2−1)`, `x = (k−1)/(K−1)`.
   Two parameters; default initial `(θ_1, θ_2) = (2.0, 4.0)`.

2. **Almon polynomial** (degree d=2 by default).
   `W(k; θ) = Σ_{j=0..d} θ_j · k^j`, then min-shifted to non-negative and
   normalised to sum=1.

3. **Unrestricted lag** (no shrinkage).
   K free coefficients fit by OLS directly; "weights" are the coefficient
   vector divided by its sum.

### 1.3 Daily prediction equation

For any day t belonging to month τ(t):

    π̂_t^(d)  =  α̂
              + β̂ · Σ_{k=1..K} W(k; θ̂) · π_(τ(t)-k)^(m)
              + γ̂_brent · Δlog(Brent_t / Brent_(month-end τ(t)-1))
              + γ̂_eur   · Δlog(EURUSD_t / EURUSD_(month-end τ(t)-1))

i.e., the lag structure (β̂, weights) carries forward a step-function from
the most recent monthly anchor; daily Brent and EUR/USD log-changes adjust
the level intra-month.

### 1.4 Pre / post-event split

| Window | Months | Use |
|---|---|---|
| Training | 2018-12 → 2023-12 | Fit weights, β, γ |
| Holdout | 2024-01 → 2024-12 | Test 1, Test 2, Test 3, Test 4 |
| Production imputation | 2024-01 → today | Daily output |

The post-event imputation window (2026-02-28 onward) is included in the
production output but is not separately validated against ground truth
(no ground truth exists; the validation gate runs on the 2024 hold-out).

---

## 2. §6.3 Four-test validation gate

### 2.1 Test 1 — In-sample R² > 0.85 (training)

The R² is computed on the training-period monthly fit (2018-12 to 2023-12).
Reported per spec; the headline pass is the **beta polynomial** fit. Failure
on Test 1 → no production imputation written.

### 2.2 Test 2 — RMSE / σ ≤ 0.50 on 2024 holdout

`RMSE_2024 / σ_y` where `σ_y` is the standard deviation of HICP YoY across
the full 2018+ sample. The blueprint §6.3 wording is qualitative; PAP §9.3
operationalises at 0.50.

### 2.3 Test 3 — Sign-preserving (substitute interpretation per Session 4 PI note)

No daily ground-truth HICP exists. Per Session 4 S12, the test runs on
**monthly-aggregated daily prediction vs observed monthly HICP** for the
holdout window. Pass criteria:

- Pearson correlation between aggregated and observed > 0; AND
- |mean(aggregated) − mean(observed)| / σ(observed) ≤ 0.25.

### 2.4 Test 4 — Specification sensitivity (Amendment 4 redefinition)

Refit with all three specs (beta, Almon, unrestricted). Pass if **at least
2 of the 3 pairwise comparisons** between the specs' monthly-aggregated
2024 holdout predictions satisfy both:

- pairwise Pearson correlation > 0; AND
- pairwise RMSE / σ_y ≤ 0.50.

The single dissenting spec (if any) is documented in the imputation
appendix as a sensitivity footnote, not as a Test 4 failure. This rule
was redefined per `docs/pap_amendments.md` Amendment 4 (2026-05-05) to
align with the cross-method-agreement pattern from Amendment 1 §1.4
(Predictions 1 & 2 sparse-window methods stack).

Almon optimisation history is recorded in `MidasFit.optimizer_trace` per
fit; with the Session 4-final exponential-Almon parametrisation and
LM-first tier, Almon converges identically to beta in this dataset, and
the unrestricted spec dissents (well-converged but K=12 free coefficients
overfit lag structure relative to the smooth 2-parameter beta).

### 2.5 Failure rule

Per PAP §9.6: any of the four tests failing drops the daily-inflation
imputation from headline; surfaces diagnostic plots in
`results/exploratory/inflation_diagnostic/` and stops without writing
`data/processed/imputed_daily_inflation.parquet`.

---

## 3. Inputs — provenance

| Input | Source | dataset_id |
|---|---|---|
| Monthly HICP YoY | parent `master_block_b_monthly.parquet`, column `ecb_hicp_rate_ea` | parent: derived from `ecb_icp_hicp_csv` / `eurostat_hicp_prc_hicp_manr` |
| Daily Brent (USD/bbl) | parent `master_block_a_daily.parquet`, column `brent_fred` | parent: `fred_brent_dcoilbrenteu` |
| Daily EUR/USD | this-repo `data/raw/A/eurusd_daily.csv` | this-repo: `eurostat_eurusd_daily` (Session 4-resume Stage 3a) |

Lineage is recorded in the produced artefact's `*.lineage.yaml` sidecar
per CLAUDE.md §13.1, listing each parent_dataset_id / this_repo_dataset_id
with role and the manifest sha256 at production time.

---

## 4. Hyperparameters

| Hyperparameter | Default | Justification |
|---|---|---|
| K (lag depth, months) | 12 | One year of monthly history; covers seasonality |
| Almon degree | 2 | Quadratic polynomial; 3 free parameters |
| Optimizer | Powell | Derivative-free; robust on non-smooth weight functions |
| Seed | 20260501 | Project-wide seed (CLAUDE.md §9) |

No hyperparameter search is performed in this version. If gate fails,
the diagnostic plots include a K-grid sensitivity for K ∈ {6, 9, 12, 18}.

---

## 5. Internal model uncertainty — dual-imputation robustness requirement

The Amendment 4 redefined Test 4 records that the constrained pair
(beta = Almon, R² 0.976) and the unrestricted spec (R² 0.986) disagree
at corr 0.50 / RMSE-σ 0.23 on monthly-aggregated 2024 holdout
predictions. Both pairs satisfy the 2-of-3 gate (corr > 0 AND
RMSE/σ ≤ 0.50), but the disagreement is non-trivial.

**Forward-pointing requirement (Session 5 +).** When this imputed daily
inflation series enters any estimation specification (Method (a) MIDAS
reverse-direction, Method (b) Bayesian LP, Method (c) synthetic control
in Session 5; daily LP-IV in Session 6+), the spec must run under a
**robustness pair**:

  - Variant 1 (headline): beta-spec imputed daily inflation
  - Variant 2 (sensitivity): unrestricted-spec imputed daily inflation

Reporting rule: headline uses beta-imputed series; the unrestricted-imputed
series enters Family E robustness (PAP §10) with sign + factor-of-2
magnitude consistency vs. headline as the pass criterion.

Operationally, this means `fit_midas.py` should produce TWO production
parquets — one per spec — when downstream estimation actually consumes
the daily inflation series. As of Session 4-final, only the beta-spec
imputation is written (`data/processed/imputed_daily_inflation.parquet`).
The second production run (`imputed_daily_inflation_unrestricted.parquet`)
is deferred until first downstream estimation consumption requires it.

This requirement is project policy as of Session 5 prelim (commit pending
on the .gitignore lineage-sidecar change), per the operational note in
the Session 5 PI brief.
