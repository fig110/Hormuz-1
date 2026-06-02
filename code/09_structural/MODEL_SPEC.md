# Phase 5 (part 1) — Structural Spec

**Status**: documentation for the calibrated single-period model implemented in `code/09_structural/model.py`. This file is read-only on `data/processed/transit_collapse_intensity_daily.parquet` (the inherited X_t artifact) and on the Phase 3 + Phase 4 outputs under `code/08_cross_commodity/outputs/`.

## 1. Anchor

Alquist & Kilian (2010, JAE 25(4)) "What do we learn from the price of crude oil futures?" — provenance: `docs/verification/alquist_kilian_2010_jae.md`.

The AK framework links spot, futures, and convenience yield via a no-arbitrage / cost-of-carry condition, with the convenience yield itself an inventory-demand object that responds to precautionary motives under supply-shortfall risk. Our Phase 5 overlay borrows the no-arbitrage relation and the precautionary-inventory channel, adds a single notational element — a physical chokepoint constraint via Hormuz transit-collapse intensity X_t — and calibrates the smallest defensible parameter set to match the Phase 3 cross-sectional β and the Phase 4 term-structure peak spread.

## 2. Notation

| Symbol | Meaning |
|---|---|
| `s_c` | Phase 2 Hormuz exposure share of commodity c (s_consumption headline; PRIMARY) |
| `X_t` | Phase 0/1 transit-collapse intensity, event-window mean = 3.4834 |
| `S_c` | log spot price of commodity c |
| `F_{c,h}` | log h-month-deferred futures price of commodity c |
| `ψ_{c,h}` | convenience yield on holding inventory of c, h-month horizon |
| `λ` | shadow-price of the chokepoint physical constraint (CALIBRATED) |
| `η` | inventory-demand semi-elasticity to convenience yield (LITERATURE) |
| `θ` | strength of the precautionary-inventory channel under supply risk (CALIBRATED) |
| `r` | risk-free rate (LITERATURE) |
| `c̄` | per-period physical storage cost as fraction of spot (LITERATURE) |
| `Δlog S_c` | event-window log-price change of c, 2026-03-02→03-06 mean vs ≤2026-02-27 |
| `Δψ_c` | event-window change in convenience yield of c (structural object) |

## 3. Equations

### 3.1 No-arbitrage / cost-of-carry (AK eq, plus chokepoint)

The canonical AK relation between log-futures and log-spot:

> `F_{c,h} − S_c = (r + c̄) · h − ψ_{c,h}`

The Phase 4 spread variable, with our uniform sign convention "front − deferred = backwardation when positive":

> `spread_{c,h} = S_c − F_{c,h} = ψ_{c,h} − (r + c̄) · h`

Therefore a positive spread (backwardation) corresponds to a positive convenience yield net of cost-of-carry. The convenience yield is the structural object we recover from the data.

### 3.2 Precautionary inventory demand with chokepoint shock

AK's "uncertainty about future supply shortfalls raises current demand" mechanism, with the supply-shortfall risk indexed by `s_c · X_t`:

> `ψ_{c,h} = ψ_{c,h}^{base} + θ · s_c · X_t + λ · 1{X_t > X̄} · s_c`

where:
- `ψ_{c,h}^{base}` is the pre-event convenience yield (Considine 1997 calibration; see §4).
- `θ · s_c · X_t` is the continuous precautionary response to the chokepoint shock — the inventory-demand channel.
- `λ · 1{X_t > X̄} · s_c` is the discrete shadow-price-of-binding-constraint term — fires only when transit collapse exceeds the binding threshold `X̄`, scaling with exposure share. **In a single-period calibration X̄ is set so the constraint binds at the observed X_t; the indicator is therefore equal to 1 at the event.** The single calibrated parameter is `λ + θ · X_t` (their sum is what data identifies in a single period; we report them separately for interpretability, fixing the split using the Phase 4 release-day reversal as a secondary moment in §6).

### 3.3 Spot price response

The reduced-form Δlog spot price at the event date is, by no-arbitrage:

> `Δlog S_c = (1/η) · Δψ_c + Δlog (S_{c,no-shock-counterfactual})`

with `Δlog (S_{c,no-shock-counterfactual}) = 0` by construction at the event-window mean (the alternative would be macro-co-movement, which we test via the gas placebo's Henry Hub ≈ 0 in PHASE3_REAL §1). Substituting §3.2:

> `Δlog S_c = (1/η) · (θ + λ/X_t) · s_c · X_t`

This is the **structural counterpart of the Phase 3 reduced-form regression** `Δlog P_c = α + β · (s_c · X_t)`. By matching:

> `β = (θ + λ/X_t) / η`

so the calibrated parameters (`θ`, `λ`, `η`) imply a single linear coefficient that is the empirical β. Conversely, the empirical β = +0.4074 (Phase 3 headline, s_consumption) disciplines the combination `(θ + λ/X_t) / η`.

### 3.4 Term-structure spread response

Substituting §3.2 into §3.1 spread form, the Δspread at the event:

> `Δspread_{c,h} = Δψ_{c,h} = (θ + λ/X_t) · s_c · X_t · h_eff`

where `h_eff` is the effective horizon adjustment for the front-vs-deferred maturity gap (this is the chokepoint-shock-specific factor that does not enter the spot equation because both contracts move; only the differential matters). For Brent M1−M3, h_eff is the 3-month horizon discount (`exp(-r·3/12)·spread_ratio` reduced to its first-order linear form ≈ `3/12 · π_persistence`, where `π_persistence` ≈ 1 if the disruption is expected to persist over the contract life). The calibration fixes `π_persistence` to match the Brent peak spread (+$9.14/bbl), implying an expected disruption persistence at the event date.

## 4. Calibration sources

| Parameter | Source | Value |
|---|---|---|
| `r` (annual risk-free rate) | 3-month US T-bill yield, Mar 2026, FRED DTB3 (already in repo) | 4.30 % p.a. (≈ 0.36 %/mo) |
| `c̄` (physical storage, per month, fraction of spot) | Considine 1997 via AK 2010 (the convenience-yield-net residual is ~20%/year; physical storage component ≈ 0.5%/month per industry surveys) | 0.005 / month |
| `ψ_{c,h}^{base}` | Considine 1997 via AK 2010: ~20% of spot annually net of interest + storage, per Bank of Canada Review Spring 2010 | 0.017 / month per dollar of spot |
| `η` (inventory-demand semi-elasticity) | Kilian-Murphy (2014) JAE structural-VAR estimate of oil-supply elasticity 0.025–0.057; inverted | 25.0 (using the lower-end SE 0.04) |
| `X̄` (binding-constraint threshold) | Set such that the constraint binds at the observed X_t = 3.48; pre-event X_t < 0.5 | 1.0 (centered between pre-event noise floor and event peak) |

Free parameters calibrated this session:
| Free parameter | Calibration target | Identifying restriction |
|---|---|---|
| `(θ + λ/X_t) / η` | Phase 3 β = +0.4074 (s_consumption) | §3.3 |
| `π_persistence` | Phase 4 Brent peak Δspread = +$9.14 | §3.4 |

The split between `θ` and `λ` is not identified by the cross-section alone (only their sum scaled by `1/X_t` identifies β); we report `λ ≡ 0` as the headline (interpreting the chokepoint as a continuous shifter with no discrete binding) and `θ > 0` exhaust as a default identifying assumption, and report the alternative `θ ≡ 0` (purely shadow-price interpretation) as a sensitivity in `PHASE5_STRUCTURAL.md` §4.

## 5. Data-to-parameter mapping

| Input | Source artifact | role |
|---|---|---|
| `s_c` (per commodity) | code/08_cross_commodity/outputs/exposure_shares_real.csv (`flagship_exposure_shares_real`) | Phase 2 PRIMARY headline column `s_consumption` |
| `X_t` event-window mean | data/processed/transit_collapse_intensity_daily.parquet (parent-repo upstream) | READ-ONLY |
| `Δlog S_c` empirical (per commodity) | code/08_cross_commodity/outputs/table_real_cross_section.csv (`flagship_real_cross_section_table`) | Phase 3 panel column `dlog` |
| Δspread empirical (per commodity) | code/08_cross_commodity/outputs/table_phase4_term_structure_event_study.csv (`flagship_phase4_term_structure_event_study`) | Phase 4 `delta_peak_vs_pre` |
| β empirical headline | code/08_cross_commodity/outputs/regression_real_s_consumption.txt | s_consumption β = +0.4074 |

Every input is from a committed artifact; nothing is re-acquired this session. Lineage sidecars on the new outputs reference these by `upstream_artifact_id`.

## 6. Identification at single period

The model is identified at the single period by:
- Target 1 (β): identifies `(θ + λ/X_t) / η` — a *scalar combination*. With `η` fixed at the AK / Kilian-Murphy literature value (25), this identifies `θ + λ/X_t`.
- Target 2 (Brent peak Δspread): identifies `π_persistence` — the disruption-persistence-discount on the spread response.

Therefore `θ` and `λ` are **separately under-identified** at single period; the headline reports `λ = 0` (continuous interpretation) and discusses the sensitivity. The convenience-yield level implied by the calibration `Δψ_c` is **identified** by `Δspread_c` (via §3.1) — this is the structural object we recover regardless of the θ-vs-λ split.

## 7. What this spec does not do

- No multi-period dynamics; no transition equations on inventory stocks.
- No macro pass-through (oil-importer output / inflation).
- No counterfactual decomposition (Phase 5 part 2 work).
- No standard-error propagation on the calibrated parameters — single-period exact-identification with literature priors on non-free parameters; SE only sensible at part 2.
- No robustness across the three share definitions — `s_consumption` headline this session; `s_seaborne` / `s_central` re-run in Phase 5 part 2 / 3.
