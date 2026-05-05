# Daily LP-IV — model specification

Status: Family A runs complete Session 4.12 (2026-05-05); Family B implemented Session 4.14 (2026-05-06).
Authoritative spec source: PAP §3 (Headline LP-IV specification), Amendment 3 (Z_t = X_t),
Amendment 5 (X_t variant set), Amendment 7 (paper headline architecture at first submission),
Amendment 8 (Family B corrections: event-window sample + extended horizons + lagged controls).
SEED: 20260501.

---

## 1. Specification

For each (outcome y, horizon h) pair:

    y_{t+h}  =  α^(h)  +  β^(h) · X_t  +  γ^(h)' · controls_t  +  ε^(h)_{t+h}

Identifying assumption (Amendment 3 §3.4): X_t is exogenous to oil-price /
financial-volatility shocks of the kind y captures, conditional on
controls_t. Defense-1 evidence comes from the eight-chokepoint
contemporaneous placebo (Hormuz uniquely shows X_t = 3.04 in March 2026
while seven control chokepoints span -0.28 to +0.15 — Amendment 5 §5.3
Decision 3 / Amendment 7 §7.3 Decision 3, locked at commit `d30342c`).

X_t is the headline `X_PortWatch_tanker` from
`data/processed/transit_collapse_intensity_daily.parquet`. Sensitivity:
`X_PortWatch_total` per Amendment 5.

Standard errors: HAC (Newey-West) with bandwidth `h + 1` per
Stock-Watson (asymptotic refinement for LP). Heteroskedasticity-robust
under serial correlation up to lag h.

---

## 2. Outcome variables

Each outcome is regressed separately (no system-of-equations coupling).
Daily inputs from parent + this-repo:

| Outcome | Source | Daily column |
|---|---|---|
| Brent crude (USD/bbl) | parent `master_block_a_daily.parquet` | `brent_fred` |
| OVX (CBOE Oil Volatility) | parent `master_block_a_daily.parquet` | `ovx` |
| VIX (CBOE Equity Volatility) | parent `master_block_a_daily.parquet` | `vix` |
| MOVE (Treasury Volatility) | this-repo `data/raw/A/move_index.csv` | `Close` |
| STOXX 600 (broad equity) | this-repo `data/raw/B/stoxx600_daily.csv` | `Close` |
| EUR/USD reference rate | this-repo `data/raw/A/eurusd_daily.csv` | `OBS_VALUE` |

Outcome transformation: log-changes (`100 × Δlog(y)`) for prices and
indices; level changes for already-percentage volatility series (OVX,
VIX, MOVE).

---

## 3. Horizons

Two families per Amendment 8 §8.5:

| Family | Horizon set | Total regressions (2 X-variants) |
|---|---|---|
| Family A (PAP literal) | {0, 1, 2, 5, 10} | 6 outcomes × 5 horizons × 2 = 60 |
| Family B (headline per Amendment 8) | {0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30} | 6 × 11 × 2 = 132 |

**Family B horizon set rationale (PI decision 2026-05-06):** Amendment 8 §8.2
explicitly specifies {0,1,2,3,5,7,10,15,20,25,30}. PI confirmed that this
diagnostic-motivated set, rather than all integers h ∈ [0,60], captures all
empirically-observed response peaks (Brent ≈h30, VIX ≈h27, MOVE ≈h26,
OVX ≈h11) without uninformative intermediate-horizon noise. The set is
explicitly enumerated in Amendment 8 and requires no further amendment.

---

## 4. Sample windows

| Family | Pre-event start | Event start | Total trading days |
|---|---|---|---|
| Family A (robustness) | 2024-01-01 | 2026-02-28 | ≈ 575 |
| Family B (headline) | 2025-12-04 (~60 pre-event) | 2026-02-28 | ≈ 120 |

Family A pre-event sample dominates the panel with ~525 trading days of
near-zero X-variation; identification relies almost entirely on the ~50
post-event days. Diagnostic 4.13 finding #1: this 8.7× dilution is the
primary cause of the Session-4.12 weak-result pattern.

Family B restricts to 60 trading days pre-event (2025-12-04 → 2026-02-27)
providing baseline variance estimation without pre-event noise domination,
plus all post-event trading days through latest available. Per Amendment 8
§8.3 Decision 1(a) and Stock-Watson 2018 event-window LP-IV recommendation.

---

## 5. Controls

| Control set | Family A | Family B |
|---|---|---|
| Lagged y | y_{t-1} … y_{t-4} (same for both) | y_{t-1} … y_{t-4} |
| Lagged X | X_{t-1}, X_{t-2} (same for both) | X_{t-1}, X_{t-2} |
| Risk-premium controls | Δovx_t, Δvix_t, Δmove_t (same-day first-diffs) | ovx_{t-1}, vix_{t-1}, move_{t-1} (lagged levels) |

**Family B control rationale:** Same-day first-differences of OVX/VIX/MOVE
are themselves outcomes of the Hormuz shock — including them as contemporaneous
regressors absorbs the transmission paths the LP identifies (Diagnostic 4.13
finding #3: 3.2× attenuation vs no-controls). Per Montiel-Olea & Plagborg-Moller
2021 lag-augmentation, lagged levels are predetermined relative to X_t and
acceptable under Amendment 3 §3.4 Defense-2 partial-out. The own-series is
excluded from risk controls for volatility-index outcomes (OVX, VIX, MOVE)
to avoid collinearity.

---

## 6. Cross-event OOS replication

Same LP-IV specification re-fit on three OOS events using
`data/processed/transit_collapse_intensity_daily_other_chokepoints.parquet`
for the chokepoint-specific X_t:

| Event | Chokepoint | Event window | Chokepoint X source |
|---|---|---|---|
| Suez 2021 | Suez Canal | 2021-03-23 → 2021-04-30 | parent PortWatch |
| Bab-el-Mandeb 2024 | Bab el-Mandeb Strait | 2024-11-01 → 2025-02-28 | parent PortWatch |
| RU-UA 2022 | Bosporus Strait (gas-corridor proxy) | 2022-02-24 → 2022-09-30 | parent PortWatch |

Each event re-runs the same outcome × horizon grid with chokepoint-
specific X_t and event-specific date pinning from
`code/01_acquire/event_dates.yaml`. Cross-event consistency on β̂^(h*)
is the §4.4 Defense / Amendment 1 §1.3 OOS robustness check.

---

## 7. Output

`results/exploratory/daily_lp_iv/` will hold per-event subdirectories
(`hormuz_2026/`, `suez_2021/`, `bam_2024/`, `ruua_2022/`) each
containing:
- `lp_iv_estimates.parquet` — one row per (outcome, horizon) with
  β̂^(h), HAC SE, 95% CI, R², n_obs, sample window
- Lineage sidecar tracking all parent + this-repo inputs

Cross-event consistency table at
`results/exploratory/daily_lp_iv/cross_event_consistency.parquet`.

Promotion to `results/frozen/` follows CLAUDE.md §6 criteria after
verifier-agent review.

---

## 8. Hyperparameters

| Hyperparameter | Default | Justification |
|---|---|---|
| Pre-event window start | 2024-01-01 | 2-year training window per PAP §3.6 |
| Event start (Hormuz) | 2026-02-28 | Per `event_dates.yaml` |
| HAC bandwidth | h + 1 | Stock-Watson asymptotic refinement |
| Lag length P | 4 (auto-AIC-truncated to 1–6 if AIC supports shorter/longer) | PAP §3.4 |
| SEED | 20260501 | Project-wide (CLAUDE.md §9) |

---

## 9. References to amendments

- Amendment 1 (sparse-window methods stack, OOS elevation) — §1.3 OOS
- Amendment 3 (Z_t = X_t simplification, JWC binary dropped) — §3.4 Defense-1 reweighting
- Amendment 5 (X_t variant set finalized: PortWatch_tanker headline,
  PortWatch_total sensitivity)
- Amendment 7 (paper headline at first submission: daily LP-IV +
  eight-chokepoint placebo + cross-event OOS carry identification;
  monthly cross-method gate is Appendix C with temporal-window caveat)
- Amendment 8 (Family B: event-window sample 2025-12-04+, extended horizons
  {0,1,2,3,5,7,10,15,20,25,30}, lagged controls ovx_{t-1}/vix_{t-1}/move_{t-1})

---

## 10. Family B implementation notes (Session 4.14)

### 10.1 Horizon set

Amendment 8 §8.2 explicitly specifies `h ∈ {0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30}`.
PI confirmed 2026-05-06 that this is the diagnostic-motivated set capturing
all empirically-observed response peaks without filling intermediate horizons
uninformatively. This set is in `estimate_lp_iv.py:SPEC_CONFIGS["family_b"]["horizons"]`
and `run_event_replications.py:SPEC_CONFIGS["family_b"]["horizons"]`.

### 10.2 Control lag implementation

Family B lagged controls are implemented as `df[rc].shift(1)` — yesterday's
level of OVX, VIX, and MOVE. Column names: `ovx_lag1`, `vix_lag1`, `move_close_lag1`.
These are internal DataFrame column names; the output parquet does not expose them.

### 10.3 Event-window sample for OOS events

For OOS events, Family B restricts the pre-event window to 60 trading days
before each event's `event_start` date via `apply_event_window()` in
`run_event_replications.py`. Post-event data runs through the event's `panel_end`.
Short post-event windows (Suez 2021 ≈27 trading days) may produce ok=False
at high horizons (h≥28) due to insufficient observations after outcome shift —
this is expected and handled gracefully.

### 10.4 Output file layout

| Spec | Hormuz output | OOS output | Cross-event output |
|---|---|---|---|
| Family A | `hormuz_2026/lp_iv_estimates.parquet` (Session 4.12) | `oos_replication_results.parquet` | `cross_event_consistency.parquet` |
| Family A re-run | `hormuz_results_family_a.parquet` | `oos_replication_results_family_a.parquet` | `cross_event_consistency_family_a.parquet` |
| Family B (headline) | `hormuz_results_family_b.parquet` | `oos_replication_results_family_b.parquet` | `cross_event_consistency_family_b.parquet` |

All paths relative to `results/exploratory/daily_lp_iv/`.
