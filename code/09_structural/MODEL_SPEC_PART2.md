# Phase 5 (part 2) — Two-period extension of MODEL_SPEC

**Status**: additive extension of `MODEL_SPEC.md` (part 1). Same AK-2010 inventory-demand core; one additional period; the IEA emergency-release announcement (2026-03-11) supplies the identifying moment for the (θ, λ) split that was under-identified at single period.

Read-only on the same Phase 3 / Phase 4 outputs and on `data/processed/transit_collapse_intensity_daily.parquet`. Part 1 (`model.py`) is not edited; this part is implemented in a sibling `model_part2.py`.

## 1. What changes from part 1

| Element | Part 1 (single-period) | Part 2 (two-period) |
|---|---|---|
| Time index | 1 period (closure) | 2 periods (closure peak + IEA-release) |
| Calibration targets | β (cross-section), Brent Δpeak spread | β, Brent Δpeak spread, Brent Δrelease-day spread |
| Identified | `θ + λ/X_t` (their sum) | `θ` and `λ` separately |
| Decomposition | Not possible (sum-only identification) | Continuous-channel share vs binding-constraint share |
| Mapping | X_t directly observed (event-window mean = 3.4834) | X_t at release day = expectation-weighted-future-X_t after the 400-mb release is announced |

## 2. The IEA-release X_t mapping (Task 2 deliverable)

**Empirical fact** (read from `data/processed/transit_collapse_intensity_daily.parquet`): the *contemporaneous* `X_PortWatch_tanker` series did **not** measurably reduce on or around 2026-03-11. The release was an inventory-side action (400 mb of strategic petroleum reserves), not a physical transit unblocking. Sample values around the release day:

```
date         X_PortWatch_tanker
2026-03-09   1.969    (a dip, but back up next session)
2026-03-10   3.761
2026-03-11   3.761    ← IEA release announcement
2026-03-12   2.662
2026-03-13   2.662
```

Contemporaneous X_t at the release stays at ≈3.0–3.8 (event-peak level). The partial reversal in the term-structure spread (Brent peak $10.01 → release-day $5.27) therefore **cannot** be attributed to current X_t reduction.

**What changes is expected future X_t over the contract horizon.** In the AK framework, the convenience yield prices uncertainty about *future* supply shortfalls — what enters the spread is `E[X_{t+h}]` integrated over the contract life, not `X_t` at the announcement. The 400-mb release lowers `E[X_{t+h}]` over the next ~90 days.

**Defensible mapping (central value).** Per `docs/verification/iea_omr_march_2026.md` (and the IEA OMR pdf hash committed in the manifest), the post-event production gap is "at least 10 mb/d" (Gulf-country production cut). The 400 mb release, distributed over a ~90-day delivery schedule, averages ≈ 4.44 mb/d of supply added. Restoration fraction ≈ 4.44 / 10 = **44%**. Mapped linearly to a standardised-index reduction: `X_2 / X_1 ≈ (1 − 0.44) = 0.56`, so `X_2 ≈ 3.48 · 0.56 ≈ 1.95`.

**Sensitivity range** is documented in §5 below (22% – 50% restoration; the IEA-OMR base 10 mb/d disruption is the central denominator, but 20 mb/d Hormuz pre-war crude flow gives the conservative 22% and a generous mapping over a shorter horizon gives 50%).

## 3. Two-period structural equations

Drop the per-period subscript on `(s, S^{base}, h, η_S, θ, λ)` — all time-invariant. Period 1 = closure event peak; Period 2 = post-release.

> `Δψ^(1)_c = (θ + λ/X_1) · s_c · X_1  = (θ·X_1 + λ) · s_c`
>
> `Δψ^(2)_c = (θ + λ/X_2) · s_c · X_2  = (θ·X_2 + λ) · s_c   if X_2 > X̄ ; else (θ·X_2)·s_c`
>
> `Δspread_{c,h}^{(p)} = S^{base}_c · Δψ^{(p)}_c · h_c`

With `X̄ = 1` (the part-1 binding-constraint threshold) and `X_2 ≈ 1.95 > 1`, the binding indicator stays on across both periods → `λ` enters both. The structural identification of the split (θ vs λ) is then via the *response of the spread to the X-change*: with both periods binding, the λ contribution is fixed, and the θ contribution scales with X.

Subtracting period-2 spread from period-1:

> `Δspread^(1) − Δspread^(2) = S^{base} · θ · (X_1 − X_2) · s · h`

This gives a clean one-parameter equation for **θ**. Then from period 2 (or equivalently period 1):

> `λ = Δspread^(2) / (S^{base} · s · h) − θ · X_2`

So with the additional moment (Brent release-day spread), `θ` and `λ` are exactly identified.

## 4. Identification source — what disciplines which parameter

| Moment | Disciplines |
|---|---|
| Cross-sectional β | The combination `(θ + λ/X_1) / η_S` (after the other two pin θ and λ, η_S is determined) |
| Brent Δpeak spread | `θ · X_1 + λ` (combination at period 1) |
| Brent Δrelease-day spread | `θ · X_2 + λ` (combination at period 2) |

Three moments, three parameters (θ, λ, η_S) — **just-identified**.

The (Brent-peak, Brent-release-day) pair identifies θ via the *X-spread of the moments*: this is exactly the IV-style "instrument" the IEA release provides — a near-experimental change in expected future supply that does NOT change s_c (commodity exposure) and does NOT change current X_t (contemporaneous physical transit). The structural elasticity recovered is therefore an X-channel response uncontaminated by simultaneity in s_c or by direct macro co-movement (Henry Hub still ≈ 0 in both periods).

## 5. Sensitivity of (θ, λ) to the X_2 mapping

The X_2 mapping is the only non-data-driven choice (the rest are upstream-committed artifacts). Sensitivity range:

| restoration fraction | X_2 | implied θ | implied λ | continuous-channel % share at peak | binding-constraint % share |
|---:|---:|---:|---:|---:|---:|
| 22 % (vs 20 mb/d Hormuz pre-war flow) | 2.72 | +1.345 | −1.467 | n/a (λ negative) | n/a |
| 33 % (geometric mean) | 2.33 | +0.951 | −0.727 | n/a | n/a |
| **44 % (central; vs 10 mb/d disruption — IEA OMR)** | **1.95** | **+0.7152** | **+0.0950** | **96.3 %** | **3.7 %** |
| 50 % (generous) | 1.74 | +0.629 | +0.396 | 84.4 % | 15.6 % |

θ is always positive across the range and sits in [0.63, 1.35]. λ crosses zero around 43% restoration; below that it goes negative, above it is positive but small. The substantive reading is robust across the upper half of the mapping range: **the binding-constraint channel contributes at most 15.6 % of the cross-commodity dose-response, and at the central calibration it contributes 3.7 %.**

## 6. Counterfactual decomposition formulas (Task 4)

Given calibrated `(θ, λ, η_S)`, the per-commodity model spot response at period 1 decomposes as:

> `Δlog S_c = Δlog_continuous_c + Δlog_binding_c`
> 
> `Δlog_continuous_c = (θ / η_S) · s_c · X_1`
> 
> `Δlog_binding_c    = (λ / η_S) · 1{X_1 > X̄} · s_c`

Percent shares: `pct_continuous_c = Δlog_continuous_c / Δlog_total_c`; `pct_binding_c = 1 − pct_continuous_c`.

For zero-exposure commodities (`s_c = 0`) both channels are mechanically zero and the shares are undefined.

## 7. What this part 2 does not extend

- No multi-period dynamics beyond two snapshot windows (no inventory transition equation across periods).
- No Brent-WTI Cushing channel (the Phase 5 part 1 WTI miss is preserved as a documented limitation).
- No Europe-LNG-premium term (the Phase 5 part 1 TTF +13pp residual is preserved).
- No robustness across `s_seaborne` / `s_central` definitions (PRIMARY headline only this session; deferred per session prompt).
- No standard errors (just-identified system; SE only sensible with overidentification).
- No macro pass-through / welfare (Phase 6).
