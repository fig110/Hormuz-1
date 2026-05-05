# Daily LP-IV — model specification

Status: scaffolding written Session 4.11 (2026-05-05); estimation deferred to Session 6.
Authoritative spec source: PAP §3 (Headline LP-IV specification), Amendment 3 (Z_t = X_t),
Amendment 5 (X_t variant set), Amendment 7 (paper headline architecture at first submission).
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

Per blueprint §4 daily LP-IV spec:
- h ∈ {0, 1, 2, 5, 10} trading days

Total 6 outcomes × 5 horizons = 30 (outcome, horizon) regressions.

---

## 4. Sample windows

| Window | Dates | Trading days |
|---|---|---|
| Pre-event training | 2024-01-01 → 2026-02-27 | ≈ 525 |
| Event window | 2026-02-28 → latest available | ≈ 50 |
| Total daily LP-IV sample | 2024-01-01 → latest available | ≈ 575 |

The pre-event sample provides the bulk of the regression sample; the
event-window observations are the identification core (where X_t > 0).

---

## 5. Controls

Per PAP §3.5 control set:
- Lagged y (1–4 trading-day lags)
- Lagged X (1–2 trading-day lags)
- OVX, VIX, MOVE as risk-premium controls (per Amendment 3 §3.4 Defense-2
  partial-out requirement; included for non-OVX outcomes)

For the four-volatility-index outcomes (OVX, VIX, MOVE, EUR/USD), the
controls subset excludes the contemporaneous own-series to avoid
endogeneity.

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
