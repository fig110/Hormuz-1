# Flagship Phase 5 (part 1) — Structural Overlay: Calibrated Inventory Model

- **Scope**: `flagship`
- **Session date**: 2026-06-02
- **Authoring agent**: Claude Code (Opus 4.7 1M context), under CLAUDE.md §15
- **PI**: human reviewer
- **Status**: Phase 5 part 1 only. **No multi-period dynamics, no macro pass-through, no welfare, no counterfactual decomposition.** Part 2 (counterfactual decomposition of the precautionary vs physical-constraint channels) follows once the part-1 fit is endorsed.

The empirical case (Phases 3 + 4) is complete and STRONG. This document records the structural overlay: a calibrated single-period Alquist-Kilian-style inventory-demand model with a Hormuz chokepoint augmentation, used to (a) discipline interpretation of the reduced-form β and (b) back out the implied convenience yield consistent with the observed term-structure response.

---

## 1. Verdict — MATCHES TARGETS; OOS FIT MIXED

**Headline.** The single-period AK-style model with `(λ=0, θ=+0.742, η_S=+1.821)` calibrates exactly to the two empirical targets:

| Target | Empirical | Model | Match |
|---|---:|---:|:---:|
| Cross-sectional β (s_consumption) | +0.4074 | +0.4074 | by construction |
| Brent M1−M3 Δpeak spread | +$9.14 | +$9.14 | by construction |

The headline **structural object** — the model-implied event-peak convenience yield — comes out at:

| Object | Value |
|---|---:|
| Brent baseline convenience yield ψ (Considine 1997 anchor) | **+20.0 pp annualised** |
| Brent Δψ at event peak (model) | **+51.7 pp annualised** |
| **Brent total ψ at event peak** | **+71.7 pp annualised** |

**Out-of-sample-style fit on the second-moment term-structure spreads** (the WTI / TTF spreads were *not* directly targeted; only the Brent one):

| Commodity | Empirical Δpeak | Model Δpeak | Ratio model / empirical |
|---|---:|---:|---:|
| brent | +$9.14 | +$9.14 | 1.00 (target) |
| wti | +$11.68 | +$2.11 | **0.18** ⚠ |
| ttf | +$0.87 | +$1.34 | 1.54 |

The model **matches β and the Brent spread exactly by construction; the cross-sectional fit on the spot side is good (the model traces the OLS prediction line); but the OOS WTI spread is undershot by a factor of ~5.5**. This is the honest finding — it is the Phase 4 Cushing-WTI spread blow-out re-appearing in the structural overlay, and it is a real model-spec issue that Phase 5 part 2 needs to address (the single-period chokepoint shock with one common X_t cannot reproduce a US-domestic-specific Cushing premium without an additional Brent-WTI spread channel).

---

## 2. Specification (summary; full spec in code/09_structural/MODEL_SPEC.md)

The anchor is Alquist & Kilian (2010, JAE) — provenance: `docs/verification/alquist_kilian_2010_jae.md`. Borrowed components:

1. **No-arbitrage / cost-of-carry:** `F_{c,h} − S_c = (r + c̄) · h − ψ_{c,h}` (so the front-minus-deferred spread is `ψ − (r+c̄)·h`, positive = backwardation).
2. **Precautionary inventory demand:** uncertainty about future supply shortfalls raises current inventory demand and therefore the convenience yield.
3. **Chokepoint augmentation (this paper):** `ψ_{c,h} = ψ_{c,h}^{base} + θ · s_c · X_t + λ · 1{X_t > X̄} · s_c`. At the single-period event with X̄=1 the indicator equals 1, so `(θ + λ/X_t) · s_c · X_t` is what the data identify.
4. **Spot equation:** `Δlog S_c = (1/η_S) · (θ + λ/X_t) · s_c · X_t` — the structural counterpart of the reduced-form `β · s_c · X_t`.

Identification: at single period the combination `(θ + λ/X_t) / η_S` is identified by β (Target 1); θ separately is identified by the dollar magnitude of the Brent peak spread (Target 2); η_S is then derived. `θ` and `λ` are not separately identified by the cross-section alone — the **headline** fixes `λ = 0` (continuous-shifter interpretation; chokepoint enters through a precautionary multiplier on `s · X_t`). The opposite extreme `θ = 0` (purely binding-constraint shadow-price interpretation) is reported as a **sensitivity** in §4.

Literature anchors (non-free; see MODEL_SPEC §4):
- `r` = 4.30 % p.a. (FRED DTB3, Mar-2026)
- `c̄` = 0.5 %/month physical storage (Considine 1997 via AK 2010)
- `ψ_base` = 20 % annualised (Considine 1997 via AK 2010 / BoC Review Spring 2010)
- Pre-event spot levels from Phase 3 panel (`brent=$70.75`, `wti=$65.21`, `ttf=$31.23`)
- η_S free; calibrated this session

---

## 3. Calibrated parameters

Headline (λ=0):

| Parameter | Value | Source |
|---|---:|---|
| `θ` (precautionary-channel sensitivity) | **+0.7417** | Identified by Brent peak spread (Target 2) |
| `η_S` (inverse spot-supply elasticity to inventory demand) | **+1.8206** | Identified by β (Target 1) given θ |
| `λ` (shadow-price of binding constraint) | 0.0 | Headline assumption |
| `(θ + λ/X_t) / η_S` (= β) | +0.4074 | matches Target 1 by construction |
| `S_brent^{base} · (θ+λ/X_t) · s · X_t · h` (= Brent Δpeak spread) | +$9.14 | matches Target 2 by construction |

Sensitivity (θ=0; the binding-constraint extreme):

| Parameter | Value |
|---|---:|
| `θ` | 0 |
| `λ` | +2.5837 |
| `η_S` | +1.8206 |
| β implied | +0.4074 (unchanged) |
| Brent Δpeak implied | +$9.14 (unchanged) |

Both extremes produce **identical first-moment fit** by construction; they differ in interpretation only. The (θ, λ) split is not point-identified at single period and is left for Phase 5 part 2's multi-period extension to discipline.

---

## 4. Per-commodity model output

### 4.1 Spot price Δlog (cross-section)

By construction the model traces β · s_c · X_t. Therefore the model-implied per-commodity Δlog is the OLS fitted value from PHASE3_REAL §1 — residuals across commodities are the OLS residuals.

| commodity | s_consumption | empirical Δlog | model Δlog | residual emp − model |
|---|---:|---:|---:|---:|
| brent | 0.20 | +0.1788 | +0.2838 | −0.105 |
| wti | 0.05 | +0.1573 | +0.0710 | +0.086 |
| diesel | 0.10 | +0.2242 | +0.1419 | +0.082 |
| henry_hub | 0.00 | +0.0007 | 0.0000 | +0.001 |
| ttf_jun26 | 0.20 | +0.4157 | +0.2838 | +0.132 |
| jkm | 0.25 | +0.3414 | +0.3548 | −0.013 |
| cbot_wheat | 0.00 | −0.0166 | 0.0000 | −0.017 |
| iron_ore | 0.00 | +0.0139 | 0.0000 | +0.014 |
| gold | 0.00 | −0.0162 | 0.0000 | −0.016 |

R² on the cross-section = 0.806 (= PHASE3_REAL §1, by construction). The largest single-commodity miss is **TTF** (empirical +41.6 %, model +28.4 % → residual +13.2 pp). This is the residual that drove the Phase 3 R² to 0.806 not 1.0; the model does not have a TTF-specific Europe-LNG-premium term.

### 4.2 Convenience yield Δψ (annualised, per commodity)

| commodity | s_consumption | Δψ at event peak (model) | total ψ at event peak |
|---|---:|---:|---:|
| brent | 0.20 | **+51.7 pp** | **+71.7 pp** |
| wti | 0.05 | +12.9 pp | +32.9 pp |
| diesel | 0.10 | +25.8 pp | +45.8 pp |
| ttf_jun26 | 0.20 | +51.7 pp | +71.7 pp |
| jkm | 0.25 | +64.6 pp | +84.6 pp |
| henry_hub / wheat / iron-ore / gold | 0.00 | 0 | +20 pp (baseline) |

The cross-commodity Δψ map is monotone in s_c (by construction; the model has only one channel scaled by s_c · X_t). The total event-peak ψ ≈ 70-85 pp annualised for the high-exposure commodities is plausible: it implies that, at the event peak, holders of physical Brent / TTF / JKM inventory captured a ~70 % annualised marginal return for the storage service. Considine 1997 baseline is 20 %; a 3.5× peak-to-baseline ratio at a binding-chokepoint event is consistent with industry intuition for one-month-maturity backwardation in extreme supply-disruption episodes.

### 4.3 Term-structure spread fit (OOS-style on WTI / TTF; Brent is target)

| commodity | empirical Δpeak | model Δpeak | model / empirical | comment |
|---|---:|---:|---:|---|
| brent | +$9.14/bbl | +$9.14 | 1.00 | calibration target 2 |
| wti | +$11.68/bbl | +$2.11 | **0.18** | model UNDERSHOOTS by 5.5× |
| ttf | +$0.87/$MWh | +$1.34 | 1.54 | model overshoots by 1.5× |

The WTI miss is the key model-spec finding. Possible causes:
- The Cushing-WTI delivery-point premium documented in Phase 0 (`eia_brent_wti_q1_2026.md`: Brent–WTI spread blew out $4 → $25 over Q1 2026) is a US-domestic supply-side phenomenon orthogonal to Hormuz. The reduced-form `β · s_WTI · X_t` correctly suppresses the WTI spot response (low s_WTI = 0.05); but the *spread* response includes the Cushing storage / pipeline-tightness channel that the chokepoint-supply-shock model does not capture.
- A multi-period extension with separate WTI and Brent inventory pools (Phase 5 part 2) would mechanically allow the model to fit Cushing storage tightness without distorting the spot β.

The TTF overshoot is mild and may reflect the M3-vs-M4 maturity gap being shorter than M1-vs-M3 for crude (the model uses h=1/12 yr for TTF vs h=3/12 yr for crude); the model's linear `h_eff` scaling may slightly overstate the inventory-channel persistence at the shorter horizon.

---

## 5. Fit assessment (honest)

The single-period chokepoint AK model passes the two empirical moments it was calibrated to (β and Brent peak spread, both by construction). On the cross-sectional spot side the model traces the OLS fitted line — R²=0.806 on the empirical Δlog, with the residuals concentrated in TTF (+13 pp residual). On the OOS-style term-structure side the model matches one commodity it wasn't targeted on (TTF, within ~50 %) but misses the other badly (WTI, off by 5.5×).

The honest take: **the model is a useful disciplining device for the convenience-yield interpretation (the +52 pp annualised Brent Δψ is plausible and load-bearing for the structural narrative) but it is not yet a satisfactory cross-commodity term-structure model.** Phase 5 part 2 should add a Brent-WTI-spread channel and a multi-period dynamic before counterfactual decomposition is attempted.

**The model β matches the empirical β by construction** (this is the calibration target). Saying "the model matches β" is therefore a tautology, not an empirical claim. The substantive claim is that the *structural* parameters (θ, η_S, ψ_base) plus the *empirical* targets jointly imply a sensible Δψ magnitude — a sanity check that the implied convenience yield is in a plausible range (it is). Treat this as "the model is internally consistent and the implied structural object is plausible" rather than "the model explains the data."

---

## 6. Artifacts produced

Under `code/09_structural/`:

- `MODEL_SPEC.md` — full specification (equations, calibration sources, literature anchors)
- `assemble_inputs.py` — calibration-input collation script (zero re-acquisition)
- `model.py` — AK-style single-period model + calibration + figures
- `inputs/calibration_inputs.csv` + `.lineage.yaml` — per-commodity Δlog spot, Δpeak spread, β empirical, X_t
- `outputs/calibration_parameters.csv` + `.lineage.yaml` — calibrated (θ, λ, η_S) under headline + sensitivity
- `outputs/structural_objects.csv` + `.lineage.yaml` — Δψ per commodity
- `outputs/spread_fit.csv` + `.lineage.yaml` — model vs empirical Δpeak spread (Brent + 2 OOS-style)
- `outputs/scatter_overlay.csv` + `.lineage.yaml` — scatter data for the overlay figure
- `outputs/fig_structural_scatter_overlay.pdf` + `.lineage.yaml` — Δlog scatter with model overlay
- `outputs/fig_structural_spread_fit.pdf` + `.lineage.yaml` — spread fit bar chart

Under `docs/verification/`:

- `alquist_kilian_2010_jae.md` — primary citation provenance with the ≤15-word convenience-yield snippet, anchored to the publicly accessible Bank of Canada Review Spring 2010 corroborator (JAE publisher returned HTTP 402)

Catalog rows added (scope: `flagship`): `flagship_calibration_inputs`, `flagship_structural_calibration_parameters`, `flagship_structural_objects`, `flagship_structural_spread_fit`, `flagship_structural_scatter_overlay`, `flagship_structural_scatter_overlay_figure`, `flagship_structural_spread_fit_figure`.

---

## 7. Surface-and-stop checks

| Check | Result |
|---|---|
| Model cannot match β within 20 % under any reasonable parameterisation | PASS — model matches β exactly by construction |
| Parameter without defensible value silently chosen | PASS — `λ=0` headline + `θ=0` sensitivity both reported explicitly; η_S derived, not chosen; literature anchors documented |
| Convenience-yield implication sign-flipped or zero | PASS — Δψ_brent = +51.7 pp (positive, large, plausible); all non-zero commodities Δψ > 0 |
| Frozen-path edit required | PASS — none |

No surface-and-stop fired.

---

## 8. PI judgment items

1. **Is the part-1 fit good enough to proceed to part 2 (counterfactual decomposition of precautionary vs physical-constraint channel)?** The two targeted moments match by construction; the WTI OOS spread is off by 5×. **Recommendation: NO for a clean counterfactual decomposition without first addressing the WTI miss.** The cleanest Phase 5 part 2 sequencing is: (a) add a Brent-WTI-spread channel (or treat WTI as a derived margin off Brent rather than a separate s-indexed commodity); (b) verify the fit improves; (c) then run the (θ, λ) decomposition with multi-period identification. If the WTI miss is judged acceptable as a "documented model-spec limitation" — the cross-section and the convenience-yield interpretation stand without it — then part 2 can proceed and the WTI miss is reported as a known unfit dimension.
2. **Which calibration variant to feature in §5 of the paper?** The headline (λ=0) gives a clean precautionary-inventory interpretation; the θ=0 sensitivity gives a clean shadow-price interpretation. **Recommendation: lead with the λ=0 headline (continuous-shifter interpretation, no discrete kink at the binding threshold) and report the θ=0 alternative as a sensitivity footnote** — both are first-moment-equivalent, and the headline is more natural for the cross-commodity reading where small-s commodities show no jump but a smooth scaling.
3. **The implied convenience-yield magnitude (+52 pp peak Δψ for Brent, +72 pp total) is the load-bearing structural number.** It is *plausible* but not anchored to a specific external estimate; the Considine 1997 baseline 20 % is the only number tied to literature. **Recommendation: report as a model-implied structural object with the caveat that no out-of-model estimate of event-peak convenience yields exists for the 2026 Hormuz episode** (we are producing this number from the data + calibration, not corroborating it from an external source).
4. **The TTF residual of +13 pp** (TTF empirical 41.6 % vs model 28.4 %) is the cross-section's largest single miss. The model has one channel scaled by `s_c · X_t`; TTF's response exceeds it. This is not a model failure — it is the price the spot fit pays for not having a TTF-specific Europe-LNG-premium term. **Recommendation: mention in the body text as a known cross-section heterogeneity not captured by a single-channel model.**

---

## 9. What is NOT in this document (and where it goes)

| Item | Phase / future work |
|---|---|
| Multi-period dynamics | Phase 5 part 2 |
| Brent-WTI-spread channel | Phase 5 part 2 |
| Counterfactual decomposition (precautionary vs binding-constraint) | Phase 5 part 2 |
| Macro pass-through (oil-importer GDP / inflation) | Phase 6 |
| Welfare calculation | Phase 6 |
| Standard-error propagation on calibrated parameters | Phase 5 part 2 (multi-period over-identification) |
| Robustness across `s_seaborne` / `s_central` definitions | Phase 5 part 2/3 |
| Manuscript drafting | Phase 9 |
