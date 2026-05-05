# Control Structure Audit — Session 4.13 Diagnostic 2

Source: `code/03_estimate/daily_lp_iv/estimate_lp_iv.py` (commit `7c57f13`).

## Spec recovered from code

For each (outcome y, horizon h) regression, the right-hand-side variables are:

| Position | Variable | Construction |
|---|---|---|
| 0 | intercept | constant |
| 1 | `X_t` | X_PortWatch_tanker (or X_PortWatch_total for sensitivity) |
| 2-5 | `y_lag_1..4` | 1-4 trading-day lags of the (transformed) outcome itself |
| 6-7 | `x_lag_1..2` | 1-2 trading-day lags of X_t |
| 8-9 (or 10) | `{rc}_t` for `rc` in `RISK_CONTROLS_BASE \ {y_name}` | first-differences of OVX / VIX / MOVE excluding own series |

`RISK_CONTROLS_BASE = ["ovx", "vix", "move_close"]`. The `y_name`-equals-an-rc check excludes the contemporaneous own-series; lagged own (via `y_lag_*`) is retained.

## Per-outcome control set

| Outcome (y) | Risk controls included (`{rc}_t`) | Notes |
|---|---|---|
| `brent_fred` | ovx_t, vix_t, move_close_t | All three risk-vol series enter contemporaneously |
| `ovx` | vix_t, move_close_t | Excludes own (ovx_t) |
| `vix` | ovx_t, move_close_t | Excludes own (vix_t) |
| `move_close` | ovx_t, vix_t | Excludes own (move_close_t) |
| `stoxx600_close` | ovx_t, vix_t, move_close_t | All three risk-vol series enter contemporaneously |
| `eurusd` | ovx_t, vix_t, move_close_t | All three risk-vol series enter contemporaneously |

## Bad-controls flags (Stock-Watson / PMOLA)

A "bad control" is a variable that is itself an outcome of the treatment (X_t) — including it in the regression absorbs the very channel the LP-IV is trying to identify. Per Stock-Watson (2018) and the post-modern outcomes literature, controls must be **predetermined** (realised before X_t had any effect) to avoid bias from blocked transmission paths.

### Flagged instances

1. **`vix` regression with `ovx_t` and `move_close_t` as contemporaneous controls.**
   - Same-day OVX and MOVE are themselves market responses to chokepoint stress (oil-vol and Treasury-vol responding within the same trading session). If OVX and MOVE are part of the chokepoint-stress transmission to VIX, including them contemporaneously absorbs that channel and biases β̂_vix toward zero.

2. **`ovx` regression with `vix_t` and `move_close_t` as contemporaneous controls.**
   - Symmetric to (1). VIX and MOVE same-day are market responses; controlling for them blocks transmission paths from chokepoint stress through equity/Treasury vol.

3. **`move_close` regression with `ovx_t` and `vix_t` as contemporaneous controls.**
   - Same as (1) and (2) for MOVE.

4. **`brent_fred` regression with `ovx_t`, `vix_t`, `move_close_t` as contemporaneous controls.**
   - Brent is the price; OVX is the implied volatility OF Brent. Same-day OVX is mechanically tied to same-day Brent (volatility is a transformation of squared returns). Including OVX as a contemporaneous control absorbs the price-volatility coupling. Plus: VIX/MOVE same-day responses are market reactions to the Brent move and chokepoint event — bad controls in the same sense as (1)–(3).

5. **`stoxx600_close` and `eurusd` regressions with all three vol series as same-day controls.**
   - Same logic — STOXX/FX response on day t is contemporaneous with the same-day vol-series response. Including the vol series absorbs transmission to equity / FX.

### Predetermined / acceptable controls

- `y_lag_1..4` (own lagged outcome): predetermined by construction. Acceptable.
- `x_lag_1..2` (lagged X): predetermined by construction. Acceptable.

### Risk controls that ARE predetermined under a different spec

If the risk controls were constructed as **lagged** values (e.g., `ovx_{t-1}`, `vix_{t-1}`, `move_{t-1}`), they would be predetermined and acceptable. The current spec uses `transform_outcome(s, "level_diff")` which yields `s.diff()` — that is `s_t − s_{t-1}`, a contemporaneous first-difference at time t. Same-day, not lagged.

## Surface for PI

Six of six headline outcome regressions include same-day risk-vol controls that are themselves outcomes of the chokepoint event. This is the strongest single candidate for the Session 4.12 weak-result pattern: the controls absorb the transmission paths the LP-IV is meant to identify, biasing β̂ toward zero and inflating standard errors.

The two PAP-spec-permitted resolutions are:

A. **Drop same-day risk controls** entirely — the LP-IV becomes y on X_t + lagged-y + lagged-X. Lagged-X handles short-run dynamics; lagged-y handles persistence. No bad controls, but no risk-premium partial-out either.

B. **Replace same-day risk controls with their lagged values** — `ovx_{t-1}`, `vix_{t-1}`, `move_{t-1}`. These are predetermined and acceptable as Defense-2 partial-out per PAP §3.5 / Amendment 3 §3.4. A small PAP follow-up amendment may be needed to clarify that the risk-premium partial-out uses lagged values, not contemporaneous.

Both resolutions are consistent with the PAP / Amendment 3 §3.4 Defense-2 reweighting language ("partial out risk-premium proxies"). The current implementation reads PAP §3.5 controls literally without specifying lag structure.

PI input awaited on resolution choice. Diagnostic 4 (no-controls Brent/OVX) provides a separate test of whether removing the controls entirely produces stronger results.
