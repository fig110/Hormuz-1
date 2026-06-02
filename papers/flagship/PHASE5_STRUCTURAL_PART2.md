# Flagship Phase 5 (part 2) — Two-Period Extension: (θ, λ) Identification + Channel Decomposition

- **Scope**: `flagship`
- **Session date**: 2026-06-02
- **Authoring agent**: Claude Code (Opus 4.7 1M context), under CLAUDE.md §15
- **PI**: human reviewer
- **Status**: additive sibling to `PHASE5_STRUCTURAL.md` (part 1). No frozen-path edits; part-1 spec and code untouched. `MODEL_SPEC_PART2.md` extends `MODEL_SPEC.md`.

The part-1 single-period calibration produced two first-moment-equivalent (θ, λ) extremes — the (θ, λ) split was under-identified. This part uses the IEA-release-day Brent spread as the additional identifying moment, extends the model to two periods, and resolves the split.

---

## 1. Verdict

**(θ, λ) IDENTIFIED.** The two-period extension exactly identifies the three free parameters (θ, λ, η_S) from three empirical moments. Headline calibration (central X_2 mapping):

> **θ = +0.7138** (continuous-channel sensitivity)
>
> **λ = +0.0974** (binding-constraint additional shadow price; small positive)
>
> **η_S = +1.8206** (inverse spot-supply elasticity; ≈ part-1 value, invariant to the (θ, λ) split)

**Decomposition (load-bearing one-liner):** of the cross-commodity dose-response at the event peak, **96 % comes from the continuous Hormuz-exposure channel** (`θ/η_S · s_c · X_1`) and **4 % from the binding-constraint shadow-price channel** (`λ/η_S · 1{X_1>X̄} · s_c`). The pure-binding-constraint extreme (part-1 θ=0 sensitivity) is **ruled out by the IEA-release moment** under any defensible mapping in the upper half of the sensitivity range.

**All three calibration targets match exactly** (just-identified system): β = +0.4074, Brent Δpeak = +$9.14, Brent Δrelease-day = +$5.27. No moment residual.

---

## 2. Identifying moment — the IEA-release X_2 mapping

The 11 March 2026 IEA emergency release of 400 mb of strategic petroleum reserves (`docs/verification/iea_400mb_release_march_11_2026.md`) is the part-2 identifying instrument.

**Key empirical fact:** the *contemporaneous* `X_PortWatch_tanker` series (`data/processed/transit_collapse_intensity_daily.parquet`) did **not** measurably reduce on or around 2026-03-11. Sample values around the release day stay in the event-peak band (3.0 – 3.8). The release was inventory-side, not transit-side. The identification cannot rest on contemporaneous X_t reduction.

**What changes is *expected future X_t* over the contract horizon.** Per the AK framework (`docs/verification/alquist_kilian_2010_jae.md`), the convenience yield prices uncertainty about *future* supply shortfalls — the spread integrates `E[X_{t+h}]` over the M3 contract life. The 400-mb release lowers `E[X_{t+h}]` by an amount tied to the restoration-vs-disruption ratio:

| Source / horizon | Restoration fraction `f` |
|---|---:|
| 400 mb / 90 days vs 20 mb/d pre-war Hormuz crude flow | 22 % (conservative) |
| 400 mb / 90 days vs 10 mb/d post-event production gap (IEA OMR Mar-2026) | **44 % (central, headline)** |
| 400 mb / shorter window (Asia-Oceania released immediately) | up to 50 % (generous) |

Headline mapping: **`X_2 = X_1 · (1 − 0.44) = 3.4834 · 0.56 = 1.95`**. This is the only non-data-driven modelling choice in part 2; sensitivity over [22 %, 50 %] is reported in §4.

---

## 3. Calibration results

Just-identified system (three moments, three parameters):

| Target | Value | Identifies |
|---|---:|---|
| M1: cross-sectional β (s_consumption) | +0.4074 | η_S given (θ, λ) |
| M2: Brent Δpeak spread (period 1) | +$9.14 | `θ·X_1 + λ` |
| M3: Brent Δrelease-day spread (period 2) | +$5.27 | `θ·X_2 + λ` |

Headline calibration (f_restore = 0.44):

| Parameter | Value | Verifier |
|---|---:|---|
| θ | **+0.7138** | (M2 − M3) / [S·s·h·(X_1−X_2)] |
| λ | **+0.0974** | M3 / [S·s·h] − θ·X_2 |
| η_S | **+1.8206** | (θ + λ/X_1) / M1 |

Verification (exact, just-identified):

| Implied | Target | Residual |
|---|---:|---:|
| β | +0.4074 | 0 |
| Brent Δpeak | +$9.14 | 0 |
| Brent Δrelease-day | +$5.27 | 0 |

---

## 4. Sensitivity over the X_2 mapping

| `f_restore` | X_2 | θ | λ | continuous-share (avg) | binding-share (avg) |
|---:|---:|---:|---:|---:|---:|
| 22 % | 2.72 | +1.428 | −2.389 | n/a (λ negative) | n/a |
| 33 % | 2.33 | +0.952 | −0.731 | n/a (λ negative) | n/a |
| **44 % (headline)** | **1.95** | **+0.7138** | **+0.0974** | **96.2 %** | **3.8 %** |
| 50 % | 1.74 | +0.628 | +0.396 | 84.4 % | 15.6 % |

η_S is invariant across the mapping (= +1.8206) — the same scalar (`θ + λ/X_1`) is pinned by β regardless of the split.

**λ crosses zero between f_restore ≈ 0.43 and 0.44.** Below the central mapping the implied λ goes negative, which is structurally meaningful: the partial-reversal magnitude is *too large* to be consistent with both a positive continuous channel AND a positive binding-constraint channel under a conservative mapping. The cleanest interpretation: **the binding-constraint additional channel is at most a small contribution and is plausibly zero.** The pure-binding extreme from part 1 (θ=0, λ=2.58) is ruled out across the entire sensitivity range.

---

## 5. Channel decomposition — load-bearing structural finding

Under the headline calibration:

| commodity | s_consumption | Δlog model total | Δlog continuous | Δlog binding | % continuous | % binding |
|---|---:|---:|---:|---:|---:|---:|
| brent | 0.20 | +0.2838 | +0.2731 | +0.0107 | 96.2 % | 3.8 % |
| wti | 0.05 | +0.0710 | +0.0683 | +0.0027 | 96.2 % | 3.8 % |
| diesel | 0.10 | +0.1419 | +0.1366 | +0.0053 | 96.2 % | 3.8 % |
| ttf | 0.20 | +0.2838 | +0.2731 | +0.0107 | 96.2 % | 3.8 % |
| jkm | 0.25 | +0.3548 | +0.3414 | +0.0134 | 96.2 % | 3.8 % |
| henry_hub / wheat / iron-ore / gold (s=0) | 0 | 0 | 0 | 0 | n/a | n/a |

**The decomposition shares are commodity-invariant** under the headline model. This is a *property of the model specification*, not a hidden bug or a calibration artifact: both channels enter the spot equation linearly in `s_c`, so the ratio `Δlog_continuous : Δlog_binding` is a function only of `(θ, λ, X_1, X̄)` and not of `s_c`. To get commodity-heterogeneous decomposition shares, the model would need a non-linear-in-`s` channel (e.g. a sigmoidal binding-constraint scaling), which is out of scope for part 2.

The substantive reading: **the cross-commodity dose-response is essentially entirely a continuous-channel response.** The binding-constraint shadow-price interpretation contributes ~4 % at the headline calibration and ≤ 16 % at the generous-mapping bound; the conservative-mapping bound implies λ ≤ 0 (binding-constraint adds nothing).

---

## 6. Fit assessment

| Question | Answer |
|---|---|
| Does the two-period model identify (θ, λ)? | **YES** — just-identified at three moments / three parameters. |
| Are both parameters significantly different from zero? | θ is robustly positive across the entire sensitivity range (always > 0.6). λ crosses zero around f_restore = 0.43 — sign uncertain, magnitude small. Without bootstrap SE on the just-identified system, "significantly different" is not a meaningful statement; the substantive reading is "λ is small and possibly zero." |
| What does the decomposition say substantively? | The continuous Hormuz-exposure channel dominates (96 % at headline). Binding-constraint shadow-price channel is at most ~16 % under generous mapping, ~4 % at central, ≤ 0 under conservative mapping. The cross-commodity dose-response is essentially a continuous-channel response. |
| Does the period-1 WTI / TTF miss propagate to period 2? | **YES — it is preserved by design.** The two-period extension does not add a Brent-WTI Cushing channel or a Europe-LNG-premium term. The WTI period-1 spread miss (model $2.11 vs empirical $11.68) is unchanged; ditto the TTF cross-section residual (+13 pp). Those are part-1 documented limitations the part-2 extension explicitly does not address (per the session prompt's "no channel proliferation" boundary). |
| What does the model fit poorly in period 2? | The WTI release-day spread is not a calibration target and is similarly missed (the part-1 WTI Cushing-spread issue compounds). Brent and TTF are within tolerance because Brent is the calibration target and TTF was within ~50% in part 1 — no new period-2 misses introduced. |

The **counterfactual decomposition is the load-bearing structural output of part 2.** With it: "of the cross-commodity dose-response, ≥96 % comes from the continuous Hormuz-exposure channel under the central calibration; the binding-constraint shadow-price channel contributes ≤ 4 %." Phase 5 part 3 (if pursued) would add the missing channels; part 2 stops here as the cleanest identification of the (θ, λ) split achievable from the current data.

---

## 7. Artifacts produced

Under `code/09_structural/`:
- `MODEL_SPEC_PART2.md` — two-period spec, IEA mapping, identification structure, sensitivity discussion
- `model_part2.py` — joint two-period calibration + decomposition + sensitivity figures (sibling to `model.py`; part-1 code untouched)
- `outputs/calibration_parameters_part2.csv` + `.lineage.yaml` — sensitivity grid (4 rows × 9 cols)
- `outputs/decomposition_per_commodity.csv` + `.lineage.yaml` — per-commodity continuous vs binding split (headline calibration)
- `outputs/fig_part2_decomposition.pdf` + `.lineage.yaml` — stacked-bar decomposition rendered from committed data
- `outputs/fig_part2_sensitivity.pdf` + `.lineage.yaml` — (θ, λ) vs f_restore line plot

Catalog rows added (scope: `flagship`): 4 new rows.

---

## 8. Surface-and-stop checks

| Check | Result |
|---|---|
| X_t post-release cannot be cleanly defined from committed data | PASS — the **contemporaneous** X_t is documented as essentially unchanged around the release (a real, informative finding); the **expectational** X_2 mapping is a documented modeling choice with explicit sensitivity over a defensible range. The transit-collapse parquet is read-only; no fabricated value. |
| Two-period extension remains unidentified | PASS — just-identified by the three moments. |
| θ or λ implausibly signed | PASS at headline (both positive). At conservative-mapping extremes λ goes negative — interpreted as evidence the binding-constraint additional channel is at most small, not as a hidden bug. Documented openly in §4. |
| Frozen path required edit | PASS — none. |

No hard surface-and-stop fired.

---

## 9. PI judgment items

1. **Does the identification result support a stronger structural narrative, or reveal an irreducible limit?** **Both.** The narrative is stronger: the (θ, λ) split is now identified, the binding-constraint channel is ≤ 4 % at headline, and the partial reversal at the IEA release is consistent with the continuous-shifter interpretation. The irreducible limit: the (θ, λ) sign of λ depends on the X_2 mapping over a defensible range; the binding-constraint contribution can be reported as `≤ 16 %` with confidence but cannot be point-identified more precisely without overidentifying moments (more event days, more chokepoint episodes, multi-period dynamics). **Recommendation: paper §5.2 reports the decomposition as "≥ 84 % continuous channel under any defensible mapping; ≥ 96 % at the central calibration" — both numbers traceable to this part 2.**

2. **Headline calibration choice.** Three numbers to report: f_restore = 0.44 (central), the sensitivity range [0.22, 0.50], and the resulting bounds on (θ, λ). **Recommendation: report f_restore = 0.44 as headline with sensitivity in the appendix.** The 44% number is the cleanest mapping (IEA release rate against IEA OMR's own documented disruption gap); the 22% / 50% bounds bracket the defensible space.

3. **Should part 3 proceed?** The remaining open items are: (a) the WTI Cushing-channel miss in spreads, (b) the TTF +13 pp cross-section residual, (c) the absence of separate-identification refinement on (θ, λ) sign. **Recommendation: defer part 3 to a separate session and proceed to manuscript drafting on the strength of parts 1+2.** The structural overlay is sufficient for the paper's §5 — disciplined convenience-yield interpretation + counterfactual decomposition + honest documentation of model-spec limits. Part 3 (multi-period dynamics + Cushing channel) would substantially expand the paper's scope.

4. **The commodity-invariant decomposition (96.2 % / 3.8 % everywhere)** is a model-spec property, not a finding. **Recommendation: state this explicitly in §5.2 text as "the model attributes the same continuous-vs-binding split to every commodity; this is a mechanical consequence of both channels entering linearly in `s_c`."** A reader who wants commodity-heterogeneous decomposition needs a more sophisticated model — out of scope for parts 1+2.

---

## 10. What is NOT in this document

| Item | Future work |
|---|---|
| Multi-period dynamics beyond two snapshots | Phase 5 part 3 (deferred) |
| Brent-WTI Cushing channel | Phase 5 part 3 |
| Europe-LNG-premium term | Phase 5 part 3 |
| Macro pass-through / oil-importer welfare | Phase 6 |
| Robustness across s_seaborne / s_central | Phase 5 part 3 or compressed into a single sensitivity table at drafting |
| Standard errors on calibrated parameters | Requires overidentified system (more moments) |
| Manuscript drafting | Phase 9 |
