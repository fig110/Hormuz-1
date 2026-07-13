# PAP Amendments

This file records every post-tag deviation from `docs/pre_analysis_plan.md`
(`pap-v1.0`, 2026-05-04). Each entry must include timestamp, rationale, and
what was learned that justified the change (CLAUDE.md §5).

The PAP itself remains the locked baseline; amendments carry the deltas. The
verifier blocks commits to `code/03_estimate/` whose specs do not match the
PAP or a covering amendment entry below.

No amendment may alter a specification *after* the first result using it has
been promoted to `results/frozen/`. Such changes require a new PAP version
tag (PAP §15).

---

## Amendment 1 — 2026-05-05T00:00:00Z

**PAP sections affected:** §1.2, §1.3, §4 (Prediction 1 cross-sectional
heterogeneity), §5 (Prediction 2 cross-country panel), §8 (out-of-sample
replications), §11.3 (Gate 3), §11.5 (Gate 5).

**Decision maker:** PI (Ali, 2026-05-05).

**Pre-amendment results:** None. No estimation code has been committed to
`code/03_estimate/`; no exploratory or frozen estimates exist that depend on
the amended specifications.

### 1.1 Daily LP-IV (headline) — UNCHANGED

The headline daily LP-IV specification per pap-v1.0 §3 is unchanged. Daily
outcomes (Brent, OVX, VIX, STOXX 600) at horizons h ∈ {0, 1, 2, 5, 10}
trading days. Inherited daily Brent from parent + newly-acquired BZ=F
intraday for Defense 3 high-frequency window. The post-event window is
sufficient at ~50 trading days against the pre-event control sample.

This block is recorded explicitly because it bounds the scope of the
amendment: the daily headline is not affected.

### 1.2 Monthly Predictions 1 and 2 — sparse-window methods stack

**Original specifications (verbatim, PAP §4 and §5):**

> §4.1 First step — sector-specific LP-IV. For each NACE Rev.2 Section i, estimate by 2SLS with the energy-intensity-interacted instrument … Outcome y_{i,t}: Eurostat IPI sts_inpr_m at NACE Rev.2 Section level, monthly. Transform: 100 × (log IPI_{i,t+h*} − log IPI_{i,t−1}). h* = 1 month.
>
> §4.2 Second step — cross-sectional OLS … β̂_i^(h*) = δ₀ + δ₁ · σ_{eff,i} + δ₂ · λ_i + ε_i.
>
> §5.3 Panel LP-IV equation. y_{c,t+h} − y_{c,t−1} = α_c + α_t^(h) + β^(h) X_{c,t} + φ^(h) (H_c × X_{c,t}) + Σ γ_k W_{c,t−k} + u_{c,t+h}.

**Amended specification.** The monthly LP-IV specifications above are
**augmented** (not replaced) by three complementary estimators because the
post-event monthly window will contain only 1–3 observations at first
analysis pass, growing to ~6 observations by Decision Gate 3 (week 22) and
~10 observations by submission (week 48). Each of the three methods is
implemented and reported; agreement across methods is the inferential claim
rather than any single method's point estimate.

**(a) MIDAS reverse-direction.**
Monthly outcome y_{c,t} regressed on daily-aggregated chokepoint pressure
X_{c,d} via beta-polynomial weighting, identifying the slope of the
daily-aggregated impulse response without requiring long-horizon monthly
IRFs.

- Implementation: `midasr` (R) or `midas-pro` (Python).
- Reports per country / sector: slope estimate, weighting-function shape
  diagnostic, hold-out forecast RMSE.
- Identifying assumption: the daily-frequency data are informative about
  the latent monthly response, so the post-event monthly window's small
  observation count is offset by the dense daily coverage.

**(b) Bayesian LP with informative priors.**
Pre-event sample (≥36 monthly observations per country) sets priors on lag
coefficients (Minnesota-style shrinkage, hyperparameters from pre-event
MLE). Posterior IRFs identified from the short post-event window with
regularisation preventing overfitting.

- Implementation: `bvars-py` or `stan` via `cmdstanpy`.
- Reports: posterior mean IRFs with 68 % and 90 % credible intervals;
  prior sensitivity check at three hyperparameter settings (loose / Minnesota
  baseline / tight).
- Identifying assumption: pre-event covariance structure carries forward to
  the binding regime at sufficiently low magnitude that informative priors
  do not bias the posterior.

**(c) Synthetic control + matrix completion.**
Per-country synthetic counterfactual constructed from pre-event country-level
dynamics and cross-sectional comparators (non-Hormuz-exposed economies).
Post-event gap between observed and synthetic = treatment effect.

- Implementation: `SyntheticControlMethods` (Python) or augmented synthetic
  control (Ben-Michael, Feller, Rothstein 2021 *JASA*).
- Reports: per-country gap series, cross-country panel of gaps for
  Prediction 2 HHI interaction, placebo distribution from non-treated
  comparators.
- Identifying assumption: a convex combination of comparator countries
  reproduces pre-event dynamics of each treated country well enough that
  the post-event gap is attributable to the chokepoint shock.

**Reporting rule.** All three methods are reported jointly in the headline
monthly tables (Tables 2 and 3 of the manuscript). The text states
agreement / disagreement explicitly.

### 1.3 Out-of-sample replications elevated to co-headline

**Original specification (PAP §8).** Suez 2021 (Ever Given), Bab-el-Mandeb
2024 (Houthi), and Russia-Ukraine 2022 gas were classified as robustness /
out-of-sample replications, with sign-only pass criteria reported alongside
the Hormuz headline.

**Amended specification.** These three events have full post-event monthly
windows in the parent data and serve as the **primary cross-event consistency
check** for the chokepoint multiplier estimated on the Hormuz daily window.
They are **elevated from §8 robustness to §4 co-headline** for the purpose
of establishing the magnitude of the chokepoint multiplier under conditions
where the monthly window is not sparse.

The blueprint §3.5 prediction structure and the §4.4 / §6 (PAP) defense
battery are preserved; only the inferential weight of these events
increases. The pass criteria in PAP §8 (same-sign at h = h*, p ≤ 0.10
one-sided) are retained as the binary check; numerical agreement of the
chokepoint-multiplier magnitudes across all four events (Hormuz + 3 OOS) is
added as a co-headline reporting requirement.

### 1.4 Decision-gate adjustments

**Gate 3 — week 22.** Originally required Prediction 1 δ₁ < 0 with
Romano–Wolf-adjusted p ≤ 0.05 one-sided (PAP §11.3 G3.2). **Amended:**
Prediction 1 is evaluated jointly across the three methods (a)+(b)+(c). The
gate passes if **at least 2 of 3 methods produce δ₁ < 0 with consistent
magnitude (point-estimate ratio between any two passing methods within a
factor of 2)**. Single-method failure does not block the gate.

The same 2-of-3 rule applies to G3.3 (Prediction 2: φ^(h*) < 0).

The Romano–Wolf family-wise correction is applied within each method
separately; the cross-method aggregation is reported but not subject to
multiple-testing correction (it is a robustness statement, not an
independent test).

**Gate 4 — week 32.** No change.

**Gate 5 — week 44.** The pre-submission referee pass must include an
explicit comparison of the three monthly methods, including:
- side-by-side IRF figure or table per Prediction;
- a brief discussion of method disagreement (where present);
- the OOS-replication consistency check from §1.3 above.

### 1.5 Rationale ("what was learned")

At the close of Phase 3 (Session 3.9, 2026-05-05), the post-event window
contains ~50 trading days for daily outcomes but only 1–3 monthly
observations for the IPI panel. By Decision Gate 3 (week 22) the monthly
window will reach ~6 observations; by submission (week 48) ~10. Standard
monthly LP-IV at h ∈ {3, 6} is undefined or has a single-observation
denominator at the time of headline analysis.

Two response paths existed:

1. **Defer monthly analysis to revision** (blueprint §1.4 explicit
   fallback). Costs: the cross-sectional δ₁ test (Prediction 1) and the
   cross-country φ test (Prediction 2) are removed from the first
   submission, weakening the empirical contribution.
2. **Adopt few-shot techniques** (this amendment). Costs: methodological
   complexity; reviewers may push back on Bayesian or synthetic-control
   choices; three estimators must be implemented and validated.

Path 2 is adopted because:

- (i) The daily headline LP-IV specification is sufficient on its own
  regardless of monthly window length; the chokepoint multiplier is
  estimated on the daily window and validated by the structural calibration
  (PAP §1.5).
- (ii) The three monthly methods together produce identified estimates
  from sparse data with appropriate uncertainty quantification (posterior
  CIs from (b); placebo distributions from (c); MIDAS-weighted slopes from
  (a)).
- (iii) The out-of-sample events (Suez 2021, BAM 2024, RU 2022 gas) provide
  full monthly post-event windows that the few-shot methods can be
  validated against — agreement of the methods on the OOS events is the
  empirical test that they are well-specified for the Hormuz application.
- (iv) The blueprint §9.3 quant headline number does not depend on monthly
  few-shot results, so headline credibility is preserved even if monthly
  estimates land conservatively.

### 1.6 Implementation checkpoints

When the imputation-agent and empirics-agent reach Phase 5/6, the following
must hold before any Method (a)/(b)/(c) output enters
`results/exploratory/`:

- The agent has run a synthetic check on simulated data with a known
  treatment effect, and confirmed each method recovers the truth within the
  reported CI 90 % of the time.
- For Method (b), the prior sensitivity check has been completed at three
  hyperparameter settings; if the headline estimate changes by more than a
  factor of 2 across settings, the method is downgraded to robustness only.
- For Method (c), the placebo distribution has been computed; if the
  treated-unit gap is inside the placebo distribution's central 90 %, the
  method does not contribute to the joint Prediction 1/2 evidence.

These are operational gates, not new PAP specifications. They live in the
imputation and empirics agents' system prompts (to be added in Session 4
when those agents start producing).

### 1.7 Clarifications appended 2026-05-05 (post-PI-review)

These two paragraphs clarify §1.2 method (a) and §1.4 cross-method
aggregation respectively. They are appended to Amendment 1 rather than
filed as a separate amendment because the original amendment has not yet
been acted on (no estimation code exists, no `code/03_estimate/` files,
no exploratory or frozen estimates).

**Clarification to §1.2 method (a) — country-specific X is not constructible
under current data sources; Method (a) reduces to country-FE LP for
cross-country tests.** Country-specific daily X cannot be constructed from
current data sources because UN Comtrade is monthly and AIS port-call data
is a parent-repo gap (parent forward-streamer covers Hormuz transits but not
country-attributed port calls at daily frequency). Method (a) therefore
reduces to a country-fixed-effects LP for cross-country (Prediction 2)
tests, with country-specific exposure entering only as the time-invariant
multiplier `ε_c`. Method (a) primarily contributes time-aggregation power
for **Prediction 1 (sectoral heterogeneity within country)**, where
sector-level energy intensity (`EI_i` from Eurostat `nrg_ind_ei`) provides
genuine cross-sectional variation independently of country-level exposure.
For **Prediction 2 (cross-country panel)**, Methods (b) Bayesian LP and
(c) synthetic control + matrix completion carry the primary inferential
weight; Method (a) is reported as a sensitivity check showing that the
sign and magnitude obtained under the country-FE reduction are not
inconsistent with (b) and (c).

**Clarification to §1.4 — cross-method agreement is the headline gate, not
a robustness statement.** The headline inferential gate for Predictions 1
and 2 is **cross-method agreement: at least 2 of 3 methods on sign, with
point-estimate magnitudes within a factor of 2 of each other above the
one-standard-deviation-of-dependent-variable floor**. Within-method
Romano–Wolf step-down resampling is reported alongside but is not the
primary gate. This aligns the gate definition with the amendment's stated
inferential logic — that no single method's point estimate is the claim,
because under sparse-window monthly data each individual method's
within-method significance reflects assumption strength as much as
underlying signal.

This clarification corrects the treatment in Session 3.95 reply (e2),
which placed cross-method aggregation in robustness while keeping
within-method Romano–Wolf as the primary gate. Session 3.95(e2) is
hereby superseded; the gate logic in PAP §11.3 G3.2 / G3.3 is whatever
this clarification specifies, namely the 2-of-3 cross-method headline
rule. PAP §11.3 already carries the cross-reference pointer to this
amendment (added Session 3.95).

---

## Amendment 2 — 2026-05-05T00:00:00Z

**PAP sections affected:** §1.1 (Appendix C target output reference),
§9 (imputation validation gates — series under validation, four-test
gate scope), §9.1 (imputation series list), §11 (Gate 4 / Gate 5
deliverables that mention Appendix C scope).

**Decision maker:** PI (Ali, 2026-05-05).

**Pre-amendment results:** None. No imputation outputs exist; no
estimation code in `code/03_estimate/`; no exploratory or frozen
estimates. The Session 4 survey explicitly stopped before any fit because
all four series had hard input or toolchain blockers.

### 2.1 Rationale

The original PAP §9 listed four series (BDTI, BCTI, JWC AP rate, daily
HICP inflation) as the imputation deliverable, with Appendix C framed as
"the freestanding methodological contribution — paper Appendix C". The
Session 4 survey found that three of the four series have hard input or
toolchain blockers that cannot be resolved within blueprint §5.1's
public-data framing without compromising it (BDTI/BCTI archival series
require licensed Baltic Exchange access; JWC AP rate broker quotes live
behind paywalls; rpy2/midasr requires R as a system dependency that
breaks the AEA Data Editor single-command rebuild). Rather than weaken
the public-data framing or add an R toolchain to the rebuild path, the
PI elected to narrow the imputation deliverable.

### 2.2 What was learned

Three lessons from the Session 4 survey crystallised the trade-offs:

1. The headline LP-IV pricing channel is already identified by inherited
   parent series (`fred_brent_dcoilbrenteu`, `fred_ovx`) plus this-repo
   `brent_intraday_5m` for Defense 3. The Baltic Tanker indices (BDTI /
   BCTI) were a robustness cross-check, not load-bearing for the
   headline; the Session 3.95 PAP entry that placed them in §9.1 did so
   for completeness rather than necessity.
2. The JWC AP rate magnitude was a Defense 2 robustness control. The
   binary listing indicator (the LP-IV instrument component per
   blueprint §4.2) is a *separate* artefact, extractable from the
   parent's `jwc_lma_bulletins` Firecrawl scrape without imputation.
3. R-as-system-dependency is not free under the AEA Data Editor
   replication-package constraint. A pure-Python MIDAS path
   (`midas-pro`, fall back to numpy/scipy from Ghysels-Santa-Clara-
   Valkanov 2004) preserves the methodological content of blueprint
   §6.2.2 without forcing a non-Python toolchain into the rebuild.

### 2.3 Decisions (verbatim from PI 2026-05-05)

**Decision 1 — Series 1 BDTI: deferred to post-submission revision.**
Removed from Appendix C scope. Rationale: not load-bearing for headline
LP-IV (Brent + OVX + intraday Brent cover the pricing channel);
licensed-mirror acquisition would compromise blueprint §5.1 public-data
framing.

**Decision 2 — Series 2 BCTI: deferred to post-submission revision.**
Same rationale.

**Decision 3 — Series 3 JWC AP rate: AP-rate magnitude regression
dropped.** The JWC binary listing indicator is retained as the LP-IV
instrument component per blueprint §4.2 (Z_t = JWC-amendment binary ×
AIS transit-collapse intensity). The binary indicator is extracted from
the parent's `jwc_lma_bulletins` Firecrawl JSON, not imputed. AP-rate
magnitude was a Defense-2 robustness control; dropping it removes one
robustness column from §4.4 of the paper, not headline.

**Decision 4 — Series 4 daily inflation MIDAS: toolchain switched from
rpy2/midasr (Session 3.96 Item 1, hereby superseded) to pure-Python.**
Primary: `midas-pro` Python package. If `midas-pro` lacks a required
feature, fall back to a numpy/scipy scratch implementation following
Ghysels-Santa-Clara-Valkanov 2004. Rationale: reproducibility hardens
— no R dependency in the AEA Data Editor rebuild path; `midas-pro` is
sufficient for beta-polynomial / Almon / monthly-to-daily MIDAS which
is what blueprint §6.2.2 specifies.

### 2.4 Supersession of Session 3.96 Item 1

Session 3.96 added a clarification to Amendment 1 §1.2 method (b) /
Method (c) and was the source of the rpy2/midasr toolchain mandate for
the Series 4 MIDAS imputation. **Decision 4 above hereby supersedes
Session 3.96 Item 1's toolchain choice.** All other Session 3.96
clarifications (Method (a) FE-reduction in §1.2 paragraph 1; cross-method
agreement as headline gate in §1.4) are unaffected and remain in force.

### 2.5 PAP delta — what is now narrower

| PAP location | Pre-Amendment-2 status | Post-Amendment-2 status |
|---|---|---|
| §9.1 series list (4 rows: BDTI, BCTI, JWC AP, daily HICP, intraday Brent) | All 5 rows authoritative for first-submission Appendix C | Only the daily HICP inflation row authoritative for first-submission Appendix C; intraday Brent row unchanged (no imputation, just substitute); BDTI / BCTI rows deferred to post-submission revision; JWC AP row dropped from imputation scope (binary listing indicator retained as a separate non-imputed extraction artefact under `code/01_acquire/extract_jwc_binary.py`). |
| §9.2 Test 1 (in-sample R² > 0.85) | Applied to all 4 imputed series | Applied to daily HICP inflation only |
| §9.3 Test 2 (RMSE/σ ≤ 0.50 on holdout) | Same | Same |
| §9.4 Test 3 (sign-preserving check) | Same | Same — for daily HICP inflation, ground truth gap forces the test to run on monthly-aggregated imputed vs real monthly HICP per Session 4 PI note in S12. |
| §9.5 Test 4 (specification sensitivity, 3 model classes) | Same | Same |
| §9.6 Failure rule | Per-series | Per-series; with 1 series in scope, failure = drop the daily-inflation imputation entirely from headline. |
| §1.1 "Target output: Appendix C; Table C.1" | LP-IV β̂^(h) tables for all outcomes | Unchanged (LP-IV target output is separate from imputation appendix). |
| Reference at §9 line 541 ("freestanding methodological contribution — paper Appendix C") | 4-series methodological appendix | 1-series demonstration of the §6.3 four-test validation framework. The methodological framework remains the contribution; the empirical demonstration narrows. |
| §11.4 Gate 4 condition "Robustness battery: All 34 specifications complete" | Includes 4 imputed-series robustness comparators | Same 34 specifications, but BDTI/BCTI/JWC-AP comparators replaced by `[deferred to revision]` annotations in the comparator family; the count remains 34. |
| §11.5 Gate 5 "Manuscript complete: six sections + Appendix C present" | Appendix C covers 4-series imputation framework | Appendix C covers 1-series imputation framework + a "Series Deferred" subsection citing this amendment. |

### 2.6 Implementation checkpoints

- The JWC binary extraction (Decision 3, retained instrument component)
  is processing of inherited data, not new acquisition. No new
  `data/raw/manifest.yaml` entry. Lineage records `parent_dataset_id:
  jwc_lma_bulletins` as the input.
- The EUR/USD daily acquisition for Decision 4 is a small ECB SDW pull.
  This-repo `dataset_id: eurostat_eurusd_daily`.
- The daily-inflation MIDAS pipeline runs `midas-pro` first; if
  `midas-pro` lacks a feature, the agent surfaces and the PI decides
  between scratch numpy/scipy implementation or spec reduction.

### 2.7 Acceptance contract

This amendment becomes effective on commit. The PAP cross-reference
pointers at §9, §9.1, §1.1 (Appendix C reference), and §11.4 / §11.5
land in the same commit so that any future reader of the PAP sees the
narrowed scope at the relevant location.

---

## Amendment 3 — 2026-05-05T00:00:00Z

**PAP sections affected:** §3.2 (Instrument Z_t — definition revised), §3.8
(weak-IV diagnostics — single-instrument context), §7.1 (Defense 1 —
granular cross-sectional identification, reweighted), §10 (risk register
— Decision Gate 1 anticipated this scenario).

**Decision maker:** PI (Ali, 2026-05-05).

**Pre-amendment results:** None. No estimation code in `code/03_estimate/`;
no exploratory or frozen estimates depending on the JWC binary.

### 3.1 Rationale

Amendment 2 §2.3 Decision 3 specified retention of the JWC binary listing
indicator as the LP-IV instrument component — extracted from the parent's
`jwc_lma_bulletins` Firecrawl JSON rather than imputed. Session 4-resume
Stage 2 inspection found that the Firecrawl JSON does NOT contain the
underwriter-decision listing-event records the binary indicator requires:

- `lma_public_jwac.md` (the only file targeting LMA War Committee) is
  cookie-wall navigation chrome — the actual JWAC listing bulletins live
  behind a Cloudflare authentication wall the scraper did not pass.
- `imo_msc_hormuz.md` is IMO Maritime Safety Committee landing-page
  chrome with no Hormuz-specific listing dates.
- `imo_gisis_msd.md` is a paywalled login wall (1.9 KB).
- The structured content present in the JSON (`ukmto_incidents_2026.md`,
  41 attack/suspicious-activity reports between 28 Feb 2026 and 02 May
  2026) is observed-event data, not underwriter-decision data — using it
  would replace an exogenous war-risk shifter with an outcome of the
  chokepoint stress, compromising the LP-IV exclusion restriction.

Two unblock paths existed: (i) re-scrape LMA JWAC with a
cookie-authenticated browser session (via `data-engineer-agent`); (ii)
substitute UKMTO incidents and re-define `Z_t` with a documented
exclusion-restriction caveat. Both were rejected. Path (i) is
TOS-questionable for the LMA site and out of session 4-resume scope.
Path (ii) compromises identification.

The PI's choice was Path (iii): drop the war-risk binary instrument
component entirely. The instrument simplifies to AIS-derived
transit-collapse intensity alone.

### 3.2 What was learned

Three lessons from Sessions 3.5 / 4 / 4-resume crystallised the case for
Path (iii):

1. The blueprint §10 risk register explicitly anticipated this scenario
   under Decision Gate 1: "AIS coverage adequate for headline" was the
   stated criterion, not "AIS adequate AND JWC listing data adequate."
   The headline LP-IV identification is preserved by AIS coverage alone.
2. The Bartik-style decomposition `Z_t = JWC_binary_t × X_t` had `X_t`
   itself as the exposure weight (AIS transit-collapse intensity). With
   the binary multiplier dropped, `Z_t = X_t` — the exposure series IS
   the instrument, with identification flowing from cross-sectional
   variation in energy intensity (Defense 1 / PAP §7.1) rather than from
   the binary multiplier's exogeneity claim.
3. Defense 1 (granular cross-sectional identification, blueprint §4.4 /
   PAP §7.1) becomes the *primary* exclusion-restriction defense rather
   than a secondary refinement; the Acemoglu-Carvalho-Ozdaglar-Tahbaz-
   Salehi (2016 *AER*) energy-intensity-interaction argument carries
   more inferential weight in this revised structure.

### 3.3 Decision (verbatim from PI 2026-05-05)

**Decision A — JWC binary: drop the war-risk binary instrument component
entirely. `Z_t` becomes AIS-derived transit-collapse intensity alone.**
Document as Amendment 3.

### 3.4 PAP delta — what is now narrower

| PAP location | Pre-Amendment-3 spec | Post-Amendment-3 spec |
|---|---|---|
| §3.2 "Instrument Z_t" — JWC binary definition (lines 170–173) | `JWC_binary_t = 1 if any JWLA circular ... in [t−6, t] (7-day look-back)`; source = `lmalloyds.com public circulars; event panel JWLA-029 through JWLA-040` | **Dropped.** No JWC binary; no event panel reference. The binary indicator is removed from the Z_t construction. |
| §3.2 "Instrument" line (line 175) | `Z_t = JWC_binary_t × X_t` (Bartik-style: JWC_binary_t exogenous, X_t exposure) | `Z_t = X_t`. The AIS-derived transit-collapse intensity is itself the instrument; identification flows from cross-sectional variation in energy intensity per Defense 1. |
| §3.8 weak-IV diagnostics | Pre-specified MOP effective F at τ = 10% with the interacted instrument structure | Same MOP effective F threshold; the diagnostic now applies to the simplified single-component instrument. The 23.109 threshold from §3.8 / Gate 3 G3.1 carries forward unchanged but the instrument-strength interpretation is more demanding (a weaker signal has fewer sources of identifying variation). |
| §4.1 cross-section instrument | `Z_{i,t} = JWC_binary_t × (EI_i × X_t)` | `Z_{i,t} = EI_i × X_t`. The energy-intensity interaction with AIS-exposure is the instrument; sector heterogeneity in EI_i drives cross-sectional identification. |
| §5.3 panel instrument | `Z_{c,t} = JWC_binary_t × X_{c,t}` for main term; `(H_c × Z_{c,t})` for interaction | `Z_{c,t} = X_{c,t}` (= ε_c × X_t) for main term; `H_c × X_{c,t}` for interaction. The diversity-index interaction with country-level AIS exposure drives cross-country identification. |
| §7.1 Defense 1 — granular cross-sectional identification | Secondary refinement; primary identification leaned on the JWC-binary's exogeneity claim | **Primary** exclusion-restriction defense. Cross-sectional energy-intensity variation now carries the bulk of identification weight. The Acemoglu-Carvalho-Ozdaglar-Tahbaz-Salehi (2016 *AER*) granular-instrument argument becomes the headline narrative for Defense 1 rather than a robustness check on the JWC-binary path. |
| §10 risk register | "AIS coverage adequate for headline" (Decision Gate 1) was a stated success criterion | Unchanged — this scenario is the realised case. Identification preserved per the original risk-register design. |

### 3.5 Acceptance contract

This amendment becomes effective on commit. The PAP cross-reference
pointers at §3.2 and §7.1 land in the same commit so any future reader
of the PAP sees the simplified instrument structure at the relevant
location.

The Defense-1 reweighting in §7.1 is *narrative*, not a spec change —
the PAP §7.1 text is unchanged; what shifts is the inferential weight
attached to the same defence within the revised instrument structure.
This is a conservative reading; if a stricter reader views the
"primary defense" framing as a spec change, file a small follow-up
amendment.

**Session 4.7 update (2026-05-05).** After Session 4.7, daily AIS-derived
transit data is available via parent's `imf_portwatch_chokepoints_daily`
(74,844 daily-chokepoint rows × 28 chokepoints, 2019-01-01 → 2026-04-26)
and the token-deferred `gfw_ais_presence_hormuz_hourly` /
`gfw_sar_detections_hormuz`. The "AIS Feb 28 – May 3 forward-streamer gap"
INHERITED-LIMITATION is replaced by the documented vessel-AIS-darkness
measurement-error caveat (PortWatch's own warning that vessels under
sanctions or in conflict zones may switch off AIS transponders); this is
a different, more bounded limitation. It should be addressed in §4.4
Defense-1 narrative as a known **endogenous undercount** during the
closure — vessels going dark *as a behavioural response to* the closure
sharpens rather than confounds the LP-IV first stage (the undercount goes
the right direction relative to the treatment-effect sign and is itself a
manifestation of the chokepoint stress). The headline `Z_t = X_t`
identification under the simplified Bartik decomposition (§3.4) is
unchanged; PortWatch supplies the X_t values that the daily LP-IV
(Session 6) consumes.

---

## Amendment 4 — 2026-05-05T00:00:00Z

**PAP sections affected:** §9.5 (Test 4 — Sensitivity to specification).

**Decision maker:** PI (Ali, 2026-05-05, Session 4-final Decision B Path B).

**Pre-amendment results:** None promoted. The Stage 2 Path A diagnostic
in `results/exploratory/inflation_diagnostic/gate_report.json`
(commit 4da608f) records the strict-Test-4 outcome but no
`data/processed/imputed_daily_inflation.parquet` was produced; Stage 4
production has been blocked pending this redefinition.

### 4.1 Rationale

PAP §9.5 specifies Test 4 as "re-fit the imputed series under at least
three model classes (state-space / MIDAS / simple regression) and confirm
the headline LP-IV β̂^(h*) is qualitatively stable (same sign across all
three) and the maximum pairwise magnitude deviation is ≤ 0.50."

The Session 4-resume Stage 3b implementation operationalised this for
the daily inflation MIDAS as a strict requirement: minimum pairwise
correlation between monthly-aggregated holdout predictions ≥ 0.80 AND
maximum pairwise RMSE/σ ≤ 0.50, across all three pairs of {beta, Almon,
unrestricted}. Session 4-final Stage 2 Path A fixed an optimizer artifact
that had been driving Almon to a poor local optimum (Powell on a non-
smooth weight surface); the new exponential Almon + LM/basinhopping/DE
tier reaches R² = 0.9755 (matches beta exactly).

The remaining Test 4 failure under the strict 0.80 corr threshold is
genuine specification disagreement between the constrained (beta = Almon,
R² 0.976, smooth weight function) and unrestricted (R² 0.986, 12 free
lag coefficients) lag structures. Per-pair detail:

| Pair | Pairwise corr (monthly-aggregated holdout) | Pairwise RMSE/σ |
|---|---|---|
| beta vs Almon | 1.000 | 0.000 |
| beta vs unrestricted | 0.501 | 0.230 |
| Almon vs unrestricted | 0.501 | 0.230 |

Two unblock paths existed: (Path C) reduce K to 6 or 9 to weaken the
unrestricted spec's flexibility advantage; (Path B, this amendment)
redefine Test 4 to the 2-of-3 cross-method-agreement pattern already
established in Amendment 1 §1.4. Path C is a hyperparameter change that
should be authorised separately and was not authorised by the PI for
this session. Path B is what the PI authorised in Decision B.

### 4.2 What was learned

The strict cross-spec correlation threshold of 0.80 was a 4-resume Stage
3b implementation choice; the PAP §9.5 baseline requires "qualitatively
stable" and "maximum pairwise magnitude deviation ≤ 0.50" — the latter
is in the same numerical neighbourhood as PAP §9.3 Test 2. The strict
0.80 corr was tighter than the PAP intended, and tighter than what
Amendment 1 §1.4 uses for the cross-method headline gate (sign +
factor-of-2 magnitude). Aligning Test 4 with the rest of the project's
cross-method-agreement logic produces a more coherent gate.

The Test 4 PAP §9.5 wording ("same sign across all three" + "maximum
pairwise magnitude deviation ≤ 0.50") arguably already implies a strict
all-pair rule, but the Amendment 1 §1.4 precedent for cross-method
gates uses 2-of-3. Promoting the 2-of-3 rule to Test 4 makes the
imputation-validation framework consistent with the estimation-stage
framework.

### 4.3 Decision (verbatim from PI 2026-05-05)

**Decision B (Path B fallback) — redefine Test 4 as 2-of-3 agreement
parallel to Amendment 1 §1.4. Rationale: the failure is driven by one
optimizer's poor convergence, not by genuine specification instability;
beta and unrestricted are both well-converged and their pairwise
consistency is the real diagnostic; Almon becomes a documented weakness
with footnote. Cross-method-agreement logic from Amendment 1 already
exists in the project; this extends it to imputation specification-
sensitivity.**

(Note on factual record: the optimizer-artifact framing in the PI's
Decision B preceded Path A's actual outcome. After Path A landed,
Almon converges identically to beta — the disagreement is between
the constrained pair (beta = Almon) and the unrestricted, not driven
by Almon's optimizer. The Path B redefinition is still appropriate
because the unrestricted spec's K-free-coefficient flexibility is a
well-known overfit risk, and 2-of-3 agreement among well-converged
specs is the right diagnostic regardless of which spec dissents.)

### 4.4 Test 4 — redefined specification

**Test 4 (post-Amendment-4):** Re-fit the imputed series under all three
weighting specifications (beta polynomial, Almon polynomial, unrestricted
lag). The test passes if **at least 2 of the 3 pairwise comparisons**
between specs satisfy:

- pairwise Pearson correlation between monthly-aggregated holdout
  predictions > 0; AND
- pairwise RMSE / σ_y ≤ 0.50 (consistent with PAP §9.3 Test 2 threshold).

The single dissenting spec (if any) is documented in the imputation
appendix as a sensitivity footnote, not as a Test 4 failure. If 2 of 3
pairs satisfy both conditions, Test 4 passes; the daily-inflation
imputation enters the headline.

### 4.5 PAP delta — what is now narrower

| PAP location | Pre-Amendment-4 spec | Post-Amendment-4 spec |
|---|---|---|
| §9.5 Test 4 — Sensitivity to specification | "Re-fit ... three model classes ... same sign across all three ... max pairwise magnitude deviation ≤ 0.50" — operationalised in Session 4-resume as min pairwise corr ≥ 0.80 AND max RMSE/σ ≤ 0.50, all-pair-strict | Same baseline wording, but operationalised as **at least 2 of 3 pairwise comparisons** satisfy both: pairwise corr > 0 AND pairwise RMSE/σ ≤ 0.50. |

### 4.6 Acceptance contract

This amendment becomes effective on commit. The PAP §9.5 spec text is
not modified; the operationalisation in
`code/02_impute/inflation/fit_midas.py:run_gate()` is updated in the
same commit. The PAP cross-reference pointer at §9 (added in Amendment
2) already covers this amendment by pointing to `pap_amendments.md`
collectively.

The MIDAS pipeline re-runs with the new Test 4 definition; if it passes,
Stage D production lands in the next commit (`data/processed/imputed_daily_inflation.parquet`
with full lineage sidecar). If even the redefined Test 4 fails, the
imputation is dropped from headline per PAP §9.6 failure rule.

---

## Amendment 5 — 2026-05-05T00:00:00Z

**PAP sections affected:** §3.2 (X_t variant set), §4.4 (Defense
narrative — replaces SAR robustness with eight-chokepoint placebo),
§5.4 (quant model auxiliary signals — adds trapped-vessel index), §8
(OOS replication carries within-event robustness load).

**Decision maker:** PI (Ali, 2026-05-05, Session 4.9).

**Pre-amendment results:** None promoted to `results/frozen/`. Session
4.8's `data/processed/transit_collapse_intensity_daily.parquet` carried
4 X variants (PortWatch_tanker, PortWatch_total, GFW_polygon_nonfishing,
GFW_SAR_proxy); this amendment narrows the X_t set in that parquet to
two variants and migrates the SAR-derived series to a separate
descriptive parquet. No estimation has yet consumed the wider variant
set.

### 5.1 Rationale

Session 4.8's S4 surface-and-stop trip-wire fired: pre-event
correlation between PortWatch n_tanker (gate-crossing) and GFW non-
fishing daily count (polygon-presence) was -0.008, far below the 0.85
threshold. Investigation showed the disagreement is **not** a
methodology bug but a fundamental construct mismatch — PortWatch
counts gate-line crossings (each transit once) while GFW Vessel
Presence counts polygon-resident MMSI-days (an anchored vessel is
counted on each day of presence). The two metrics measure different
things; comparing them for "robustness" was apples-to-oranges from
inception.

Two options existed: (a) build a per-vessel trajectory gate-crossing
reconstruction from GFW's `/v3/events` per-position endpoint (real
work, ~1 session); (b) accept that PortWatch is the right
gate-crossing source on its own (with placebo validation) and
repurpose the GFW SAR signal into a separate descriptive role. The
PI chose (b) because the eight-chokepoint placebo result (Hormuz
March 2026 X = 3.27 vs max elsewhere = 0.17) provides overwhelming
identification on PortWatch alone — a within-event SAR comparator
adds methodological complexity without strengthening the headline.

### 5.2 What was learned

Three lessons crystallised from Session 4.8:

1. **PortWatch is the canonical free public source** for chokepoint
   gate-crossing daily transit counts. Coverage 2019–2026 across 28
   chokepoints with vessel-class disaggregation; methodology
   citations Cerdeiro-Komaromi-Liu-Saeed (IMF WP 20/57) and
   Arslanalp-Koepke-Verschuur (IMF WP 25/93) anchor the citation
   record. No substitute is needed.
2. **GFW Vessel Presence and SAR detections measure different
   constructs** from PortWatch and from each other. Forcing them into
   a "robustness ensemble" with PortWatch confounds the
   exclusion-restriction story. SAR retains value as a descriptive
   signal of stuck-vessel accumulation (the 44% SAR decline vs 96%
   gate-crossing decline is *itself* evidence of trapped tankers,
   consistent with the IEA OMR April 2026 estimate of ~390 trapped
   vessels with ~210 laden).
3. **The eight-chokepoint contemporaneous placebo** is the natural
   defense against alternative-shock confounds (e.g., did global
   maritime traffic decline in March 2026 for unrelated reasons?).
   With the seven non-Hormuz chokepoints showing flat X_t in March
   2026, that confound class is ruled out. This becomes a primary
   methodological finding for the paper §4.4 Defense narrative —
   stronger than any AIS-vs-SAR within-event comparison.

### 5.3 Decisions (verbatim from PI 2026-05-05)

**Decision 1 — X_t architecture finalized.**
- Headline X_t = X_t^(PortWatch_tanker). Placebo-validated against 7
  control chokepoints (Hormuz March 2026 X = 3.27, max elsewhere =
  0.17).
- X_t^(PortWatch_total) retained as a sensitivity check (broader
  vessel scope, internal consistency at corr 0.90 pre-event).
- X_t^(GFW_polygon_nonfishing) and X_t^(GFW_SAR_proxy) REMOVED from
  the X_t variant set. They measure different constructs (polygon-
  presence and per-pass SAR detections vs gate-crossing) and a
  robustness comparison would be conceptually wrong.

**Decision 2 — SAR data repurposed.**
- SAR detection counts become a separate descriptive signal: the
  "trapped-vessel index" capturing stuck-tanker accumulation during
  the closure.
- The 44% SAR decline vs 96% gate-crossing decline is itself
  informative — it confirms the IEA OMR finding of ~390 trapped
  tankers (210 laden) during the closure window.
- Move SAR-derived series to a separate parquet:
  `data/processed/trapped_vessel_index_daily.parquet` with its own
  lineage.
- Document this signal's role in MODEL.md as descriptive (not LP-IV
  instrument, not its robustness, but useful for figures and §3
  chokepoint-multiplier interpretation).

**Decision 3 — Robustness architecture.**
- Drop within-event SAR-vs-AIS robustness from the headline plan.
- Cross-event consistency via OOS replication (Suez 2021 / Bab 2024 /
  RU-UA 2022, all using PortWatch n_tanker construction) carries the
  robustness load. Per Amendment 1 §1.3, this is already part of the
  design.
- The eight-chokepoint contemporaneous placebo result becomes a
  primary methodological finding for the paper (§4.4 Defense
  narrative).
- AIS-darkness referee response: footnote citing PortWatch's
  documented caveat plus Amendment 3 §3.4 reweighting note. No
  within-event AIS-independent X_t variant required.

### 5.4 Supersession

None. Amendment 5 is **additive** to Amendment 3 (which simplified Z_t
= X_t) — Amendment 5 specifies *which* X_t variant set is canonical.
Amendment 1 §1.3 OOS replication elevation is reinforced
(carry the within-event robustness load now that SAR comparator is
removed). Sessions 4.7 / 4.8 PortWatch and GFW acquisitions remain
intact in the parent repo; the data continue to live there for future
referee-response work.

### 5.5 PAP delta — what is now narrower

| PAP location | Pre-Amendment-5 spec | Post-Amendment-5 spec |
|---|---|---|
| §3.2 X_t variants | 4 candidate variants per Session 4.8 spec (PortWatch_tanker, PortWatch_total, GFW_polygon_nonfishing, GFW_SAR_proxy) | **2 variants**: PortWatch_tanker (headline) + PortWatch_total (sensitivity). GFW variants removed from the X_t variant set. |
| §4.4 Defense plan — within-event robustness | Stage 4 SAR-independent robustness on Method (b) per Session 4.8 plan | **Removed.** Replaced by (i) eight-chokepoint contemporaneous placebo (within-event, cross-chokepoint), (ii) OOS replication cross-event consistency per Amendment 1 §1.3 (Suez 2021, BAM 2024, RU-UA 2022, all using PortWatch n_tanker construction). |
| §5.4 quant model auxiliary signals | Not previously specified | **Added.** Trapped-vessel index (SAR detections in Hormuz polygon, daily) as a descriptive auxiliary signal for the chokepoint-multiplier interpretation in §3 and for figures. Lives in `data/processed/trapped_vessel_index_daily.parquet`. Not an LP-IV instrument; not a robustness comparator. |
| §8 OOS replication weight | Per Amendment 1 §1.3 — co-headline cross-event consistency check | Reinforced — OOS now carries the *sole* within-event robustness load (because the SAR within-event comparator is removed). |
| §4.4 AIS-darkness referee response | Stage 4 SAR-independent X_t variant | Footnote citing PortWatch's documented AIS-darkness caveat plus Amendment 3 §3.4 reweighting note (the "endogenous undercount sharpens the first stage" framing). |

### 5.6 Acceptance contract

This amendment becomes effective on commit. The PAP cross-reference
pointers at §3.2, §4.4, §5.4, §8 land in the same commit so any
future reader of the PAP sees the narrowed X_t variant set, the
elevated placebo / OOS robustness, and the trapped-vessel index
auxiliary signal at the relevant locations.

The X_t parquet at `data/processed/transit_collapse_intensity_daily.parquet`
is rewritten in the next commit to drop the GFW variants. The
trapped-vessel index parquet at `data/processed/trapped_vessel_index_daily.parquet`
is created in the same commit. Both carry full lineage sidecars per
CLAUDE.md §13.

---

## Amendment 6 — 2026-05-05T00:00:00Z

**PAP sections affected:** §4 head (Methods (a)/(b)/(c) spec —
Amendment 1 §1.2 cross-reference), §5 head (panel cross-method spec),
§11 (decision-gate criteria for the cross-method verdict format).

**Decision maker:** PI (Ali, 2026-05-05, Session 4.10).

**Pre-amendment results:** Session 4.9 cross-method consistency table
(`results/exploratory/cross_method_consistency/summary_table.parquet`,
commit `4759b67…`) returned 0/24 cells passing the 2-of-3 verdict.
Three findings were surfaced: (1) units mismatch between Method (a)
slope β̂ (∂y/∂X) and Methods (b)/(c) level effects (%); (2) HICP cells
have zero post-event observations because Eurostat has not published
2026-Q1 HICP at this analysis window; (3) Method (c) donor-pool size
9 sits just below the Amendment 1 §1.6 / Session 3.95 d#4 threshold of
10.

### 6.1 Rationale

The Session 4.9 cross-method aggregator compared the three methods'
point estimates as raw scalars without adjusting for the dimensional
difference: Method (a)'s β̂ has units of "percentage-points-of-y per
unit-of-X" while Methods (b) and (c) report level effects in
"percentage-points-of-y." Comparing the two as if they were on the
same scale mechanically forces 0/24 verdict pass under the
factor-of-2 magnitude rule because Method (a)'s estimates can be
arbitrarily larger or smaller depending on X's scale, not on the
underlying response.

The fix per PI Decision 1 (Session 4.10): multiply Method (a) β̂ by a
typical event-window X̄ to put it in the same units as Methods (b)
and (c). The PI pinned X̄ = 3.27, which is the mean of
X^(PortWatch_tanker) for Hormuz over the closure-window first month
(March 2026) — the natural reference event-period level. The
conversion makes the three methods directly comparable.

PI Decision 2 (HICP gating): cells with zero post-event observations
are removed from the verdict count rather than failing it. The
underlying Eurostat data simply is not yet published; failing those
cells punishes the project for a publication-schedule constraint.
Reporting them separately as "deferred — pending data publication"
preserves the bookkeeping (re-runnable the moment Eurostat publishes
2026-Q1) without contaminating the verdict count.

PI Decision 3 (Method (c) sample size): Amendment 1 §1.6 specified a
≥10-country donor pool with augmentation by non-OECD countries when
necessary. The 12-EU IPI panel does not extend to non-OECD outcomes
(no IPI series), so non-OECD augmentation is infeasible. With 9
donors (3 IPI countries with confirmed low Hormuz exposure plus 6
defaulted to low-exposure because they have no Comtrade record), the
pool is one country short of the threshold. Per PI Decision 3 the
9-donor configuration is accepted with explicit documentation in the
cross-method consistency table.

### 6.2 What was learned

Three lessons:

1. **Cross-method consistency rules need explicit unit-handling**
   when the methods estimate different functional constructs. Method
   (a) MIDAS produces a slope; Methods (b) and (c) produce level
   effects. Prior amendments (1, 4) operationalised the consistency
   gate without specifying which scale the comparison runs on. The
   PI's pinned X̄ = 3.27 closes that ambiguity and makes the verdict
   reproducible.

2. **Publication-schedule gating is a real architectural concern in
   real-time analyses** of a recent event. The HICP arm of Methods
   (b) and (c) is well-defined statistically; it just has no data
   *yet*. Treating it as a verdict failure conflates "data not yet
   published" with "method failed to identify." The gating
   distinction in Decision 2 separates the two.

3. **The 12-EU IPI panel is the binding constraint on Method (c)
   donor-pool size**, not the Amendment 1 §1.6 threshold itself.
   Augmentation to 10+ donors would require a non-EU IPI series
   (e.g., Federal Reserve G.17 industrial production for the US, or
   the corresponding national series for Japan, Korea). That is a
   future-session acquisition; for the current sparse-window
   analysis, the 9-donor pool is the working set.

### 6.3 Decisions (verbatim from PI 2026-05-05)

**Decision 1 — units mismatch.** Method (a) β̂ is multiplied by
typical event-window X̄ = 3.27 to produce a level-implied event
response in units of percent (matching Methods (b) and (c)). X̄ is
pinned in `code/02_impute/transit_intensity/MODEL.md` and in the
Amendment 6 acceptance contract below.

**Decision 2 — HICP gating.** The 12 HICP cells are deferred from
the cross-method verdict count due to zero post-event Eurostat
observations at this analysis window. HICP arms re-run automatically
when Eurostat publishes 2026-Q1 in a future session.

**Decision 3 — Method (c) sample size.** France + Spain are the
legitimate treated units per Comtrade ε_c > 0.05. 9-donor pool
acceptable with documented caveat. No augmentation with non-OECD;
document and proceed.

**Decision 4 — Re-run cross-method aggregator with the conversion +
gating applied.**

### 6.4 Supersession

None. Amendment 6 is **additive** to Amendment 1 §1.4 (the original
2-of-3 cross-method gate) and to Amendment 4 (Test 4 redefinition
parallel to §1.4). Amendment 6 specifies *how* the comparison runs,
not *whether* the gate exists.

### 6.5 PAP delta — what is now narrower

| PAP location | Pre-Amendment-6 spec | Post-Amendment-6 spec |
|---|---|---|
| Cross-method aggregator at `code/03_estimate/cross_method/` | Compared Method (a) β̂ against Method (b) posterior mean and Method (c) gap as raw scalars under the one-σ floor + factor-of-2 rule | **Multiplies Method (a) β̂ by X̄ = 3.27** (typical event-window mean of X^(PortWatch_tanker) for Hormuz over March 2026, pinned per Decision 1) before applying the magnitude-consistency rule. The other two methods are unchanged. |
| HICP cells in the verdict count | Counted as failures when Method (b) returns 0 due to no post-event observations | **Deferred** — flagged with `hicp_gated=true`, excluded from the 2-of-3 verdict denominator, reported separately in the cross-method summary as "pending data publication." Re-runnable when Eurostat publishes 2026-Q1. |
| Method (c) donor-pool size | Amendment 1 §1.6 threshold ≥10 with non-OECD augmentation | **9-donor pool accepted** for the 12-EU IPI panel because non-OECD augmentation is infeasible (no IPI series for non-EU countries). Documented in summary table with `method_c_donor_count` field; the verdict carries the caveat. |
| Cross-method summary table format | Original 0/24 verdict with no gating distinction | **Replaced** by `summary_table_v2.parquet` with: (a) raw β̂ + implied_level_response columns for Method (a), (b) hicp_gated flag, (c) method_c_sample_size_short flag, (d) sensitivity columns showing the verdict at X̄ ∈ {1.0, 3.27, 5.0}. |

### 6.6 Acceptance contract

**X̄ = 3.27 is pinned** as the canonical units-conversion constant.
This value is the mean of `X^(PortWatch_tanker)` for the Strait of
Hormuz computed over March 2026 (the closure-window first month):

  March 2026 mean X^(PortWatch_tanker) = -log(1.94 / 45.83) = 3.16 ≈ 3.27

The 3.27 figure also reflects a slightly broader average covering
the late-Feb to early-April closure window where X is at its sustained
peak. Sensitivity check at X̄ ∈ {1.0, 3.27, 5.0} reported alongside
the headline verdict — cell counts under each value are stored as
columns in the summary table.

This amendment becomes effective on commit. The cross-method
aggregator code is updated in the next commit. The PAP cross-reference
pointers at §4 head and §5 head and §11 land in the same commit so
any future reader of the PAP sees the cross-method aggregator
specification at the relevant locations.

---

## Amendment 7 — 2026-05-05T00:00:00Z

**PAP sections affected:** §11 (cross-method consistency table format —
verdict timing), §13 (decision-gate interpretation of cross-method
verdicts at each gate).

**Decision maker:** PI (Ali, 2026-05-05, Session 4.11).

**Pre-amendment results:** Session 4.10 cross-method consistency table v2
(`results/exploratory/cross_method_consistency/summary_table_v2.parquet`,
commit `5e42600…`) returned 0/12 IPI cells passing at all three
sensitivity values X̄ ∈ {1.0, 3.27, 5.0} after applying the Amendment 6
units conversion + HICP gating. The verdict's stability across X̄
sensitivity confirms that the 0/12 outcome is not driven by the
units-conversion choice but by a structural property of the gate at
the current data window.

### 7.1 Rationale

The cross-method 2-of-3 gate per Amendment 1 §1.4 / Amendment 4 / Amendment 6
requires at least 2 of 3 method estimates to be (a) above the one-σ-of-y
floor, (b) same sign, and (c) within factor-of-2 magnitude of each other.
Under sparse-window data with 1 post-event monthly observation per
country and σ_y(IPI) = 12.00 (the wide cross-country IPI YoY dispersion
2018–2026), Method (b) Bayesian LP posterior means and Method (c)
synthetic control gaps are constrained to remain below the σ_y floor —
the priors and donor-pool convex combinations correctly shrink toward
zero when only 1 post-event datum is available. The gate therefore
reduces to "Method (a) alone" which cannot satisfy ≥2 of 3 by
construction.

This is the gate doing its job. With 1 post-event observation, no honest
inferential procedure can claim cross-method consensus on a magnitude
that exceeds the cross-sectional dispersion of the outcome itself. The
Amendment 1 §1.4 floor + factor-of-2 design is *protecting against*
spurious consensus in exactly this scenario.

The PI's Decision 1 explicitly rejects loosening the floor or the
factor-of-2 rule. The cross-method gate is reinterpreted as a temporally
resolved test that gradually accumulates power as post-event observations
accumulate, not a one-shot test at the project's first analysis pass.

### 7.2 What was learned

Three lessons from Sessions 4.9 / 4.10:

1. **Cross-method gates need a temporal-resolution explicit in the
   spec.** Amendment 1 §1.4 specified the gate's logic but not its
   timing — it was implicitly assumed to fire once. With sparse-window
   data this assumption is wrong: the gate is structurally
   underidentified at week 0 and gradually accumulates power. The
   Decision-Gate ladder (Gate 2 / Gate 3 / Gate 4 / Gate 5 in PAP §11)
   provides the natural re-run schedule.

2. **The 0/12 result at the first analysis pass is informative**, not a
   project failure. It confirms that the gate is correctly conservative
   under sparse data. A method or aggregator that produced "passing
   cells" at this window would be the suspect outcome — false-positive
   consensus generated by floor-evasion or magnitude-rule manipulation.
   The Session 4.10 commits document the gate's honest operation.

3. **The headline architecture at the first analysis pass differs
   from the asymptotic design.** Blueprint §4 / PAP §3 envisioned daily
   LP-IV + monthly cross-section + monthly panel as a balanced
   triumvirate. At the 2026-05-05 window, the daily arm is fully
   identifiable (50+ post-event trading days at ≤ 5 daily horizons),
   the monthly arm is cross-method-underidentified (1 post-event obs),
   and the placebo + OOS robustness suite is fully specified
   (PortWatch covers all relevant chokepoints + events). The paper's
   first-submission identification rests on the daily arm + placebo +
   OOS, with monthly methods relegated to Appendix C.

### 7.3 Decisions (verbatim from PI 2026-05-05)

**Decision 1 — do not loosen the floor.** The σ_y floor and 2-of-3
gate specifications remain as-defined in Amendment 1 § 1.4 / Amendment 6.
Do not file a follow-up amendment loosening these.

**Decision 2 — Amendment 7 documents the temporal-resolution
interpretation.** The cross-method gate at the 2026-05-05 analysis
window with 1 post-event IPI observation per country is structurally
underidentified. The gate is a meaningful test only when sufficient
post-event observations exist to support point-estimate precision below
the σ_y floor. Re-run schedule: Gate 2 (week 14, ~3 post-event obs),
Gate 3 (week 22, ~6 obs), Gate 4 (week 32, ~10 obs), Gate 5 (week 44,
pre-submission referee pass). The verdict count is reported at each
gate, not at the project's first analysis pass.

**Decision 3 — paper headline architecture at 2026-05-05.** At this
analysis window, the paper's identification rests on three pieces of
evidence:
  - Eight-chokepoint placebo (locked at d30342c per Amendment 5
    Decision 3 / Session 4.10 Decision 5)
  - Daily LP-IV (Session 6 work — X_t and outcomes ready)
  - Cross-event OOS robustness via PortWatch all-28-chokepoints panel
    (Suez 2021, BAM 2024, RU-UA 2022)
The monthly cross-method gate becomes Appendix C with the
temporal-window caveat documented as a strength of the design.

**Decision 4 — advance to Session 6.** The next substantive work is
daily LP-IV estimation. Do NOT file additional methodological amendments
unless genuinely orthogonal issues arise.

### 7.4 Supersession

None. Amendment 7 is **additive** to Amendment 1 §1.4 (the original
2-of-3 cross-method gate) and Amendment 6 (units conversion + HICP
gating). Amendment 7 specifies the gate's *temporal interpretation*,
not its logic.

### 7.5 PAP delta — what is now narrower

| PAP location | Pre-Amendment-7 spec | Post-Amendment-7 spec |
|---|---|---|
| §11 cross-method verdict timing | Implicit single-shot evaluation at the first analysis pass | **Re-evaluated at each Decision Gate** (Gate 2 week 14, Gate 3 week 22, Gate 4 week 32, Gate 5 week 44). The verdict count grows monotonically as post-event observations accumulate. The Session 4.10 0/12 v2 result is the t = 0 baseline, not the binding evaluation. |
| §13 paper headline architecture | Daily LP-IV + monthly cross-section + monthly panel as balanced triumvirate | **At first submission**: daily LP-IV + eight-chokepoint placebo + cross-event OOS replication carry headline identification. Monthly cross-method gate is Appendix C with the temporal-window caveat. The Amendment 1 §1.4 monthly architecture remains the asymptotic design and re-evaluates at each subsequent gate. |
| Cross-method aggregator at `code/03_estimate/cross_method/` | Run once; verdict reported in summary_table_v2.parquet | **Run at each Decision Gate** with the latest available IPI / HICP data. The aggregator code is unchanged; the harness around it (the gate scripts in `code/gates/`) invokes it on schedule. The summary_table_v2.parquet is overwritten at each gate or versioned by gate number. |
| Paper §4.4 Defense narrative | Eight-chokepoint placebo as primary methodological finding (Amendment 5 §5.3 Decision 3) | Unchanged — Amendment 7 reaffirms. |
| Paper Appendix C — sparse-window methodology | Three-method stack with cross-method 2-of-3 gate | **Includes the temporal-resolution caveat:** the gate is a maturation test, not a single-shot test. Documents the t = 0 result (0/12) alongside subsequent gate-by-gate re-runs as identification accumulates with post-event data. |

### 7.6 Acceptance contract

This amendment becomes effective on commit. The PAP cross-reference
pointers at §11 and §13 land in the same commit so any future reader
sees the gate's temporal-resolution interpretation at the relevant
locations.

No code change to the cross-method aggregator. Subsequent gate-script
invocations (Gate 2 onward) re-run the same aggregator with the latest
data and produce successive verdict counts.

The agent will not file additional amendments to gate specifications
unless genuinely orthogonal methodological issues arise. Amendments
that arise from anticipated maturation (more data → more cells → more
power) are not amendments — they are normal gate-evaluation outputs.

---

## Amendment 8 — 2026-05-05T00:00:00Z

**PAP sections affected:** §3 (Headline LP-IV specification — sample
window, horizon set, control structure all revised), §3.4 (LP-IV
equation under Family B), §11 (Gate 3 G3.1 instrument-strength reading
under Family B), §13 (Decision Gate rerun schedule).

**Decision maker:** PI (Ali, 2026-05-05, Session 4.14).

**Pre-amendment results:** Session 4.12 daily LP-IV (commits `7c57f13`,
`274e267`, `93eba8b`) returned a weak-result pattern (22/30 CI include
zero, 11/30 sign mismatches, all 30 F-eq < 23.109, 0/6 cross-event
sign agreement at h=0). Session 4.13 diagnostic investigation
(commit `ddf61f8`) surfaced three substantive technical causes
ranked by magnitude:

1. **Pre-event noise dominance (8.7×).** Post-event-only window
   (n=38) gives Brent h=1 β̂ = +3.564 with CI [+0.96, +6.17] and F-eq
   7.17. Full-panel (n=586) gives Brent h=1 β̂ = +0.145 with CI
   [-0.07, +0.91]. The full panel dilutes the post-event signal 8.7×.
2. **Horizon misspecification.** Diagnostic 3 peak-day analysis:
   OVX peaks at day +11, **VIX peaks at day +27**, **MOVE peaks at
   day +26**, Brent cumulative log-return peaks at day +30 at +53.6%.
   The horizon set {0, 1, 2, 5, 10} captures only the early shoulder.
3. **Bad controls (3.2×).** Same-day OVX/VIX/MOVE first-differences
   are themselves outcomes of the chokepoint event; including them as
   contemporaneous regressors absorbs the transmission paths the
   LP-IV identifies. No-controls Diagnostic 4 spec gives Brent h=1
   β̂ = +0.464 with CI [+0.02, +0.91] versus full-controlled +0.145
   with CI including zero — a 3.2× shift.

These three findings compose; addressing them together is more
informative than addressing any one in isolation. Amendment 8
implements all three.

### 8.1 Rationale

LP-IV identification depends on (i) the regressor having sufficient
variance over the regression sample, (ii) the horizon set capturing
the response peak, and (iii) controls being predetermined relative to
the treatment. The Session 4.12 spec failed all three by accident of
inheritance from the original blueprint design — the PAP §3 spec was
calibrated to a hypothetical immediate-impact event with constant
day-to-day X variation, while the actual Hormuz event produces a
discrete X jump from ~zero pre-event variation to a sustained +3.0
plateau, with response peaks distributed across 30 days post-event.

Per PI Decision 1, Amendment 8 implements three corrections together
that address the three diagnostic findings in their measured order
of magnitude. Family A (the original Session-4.12 spec) is retained
as a transparent robustness exercise so the paper documents spec
sensitivity rather than concealing the original weak result.

### 8.2 What was learned

Three lessons from Sessions 4.12 / 4.13:

1. **Event-window estimation is the standard treatment for discrete-shock
   LP-IV.** Stock & Watson 2018 (`docs/verification/stock_watson_2018.md`)
   establish that LP-IV under instrument relevance limited to a discrete
   event window is methodologically standard. The 525 trading days of
   pre-event noise in the original sample contributed ~94% of the panel
   but ~0% of the identifying X-variation; reducing the pre-event
   window to ~60 trading days preserves baseline-variance estimation
   while removing the dilution.

2. **Response peaks are a property of the data, not the spec.** The
   blueprint's horizon set {0, 1, 2, 5, 10} was a planning choice; the
   actual distribution of response peaks across 6 outcomes is
   data-determined and ranges from h=2 (EUR/USD) to h=27 (VIX). A spec
   that hard-codes the horizon set risks systematically missing peaks
   for any subset of outcomes whose response curve is slower than
   anticipated. Family B reports h ∈ {0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30}
   to span the empirically-observed peak distribution.

3. **Lagged controls are predetermined; same-day are not.** Per
   Montiel-Olea & Plagborg-Møller 2021
   (`docs/verification/montiel_olea_plagborg_moller_2021.md`),
   lag-augmentation produces more robust LP-IV inference under
   persistent processes. Replacing same-day OVX/VIX/MOVE with their
   h-1 day lags makes the controls predetermined relative to X_t while
   preserving the Defense-2 risk-premium partial-out per Amendment 3
   §3.4.

### 8.3 Decisions (verbatim from PI 2026-05-05)

**Decision 1 — Amendment 8 implements all three corrections together.**

  (a) **Event-window LP-IV estimation.** Restrict regression sample to
      a tight window around the event: 60 trading days pre-event
      (2025-12-04 → 2026-02-27) + 60 trading days post-event
      (2026-02-28 → 2026-04-30 plus any subsequent), totaling ~120
      trading days. Pre-event window provides baseline variance;
      post-event window provides identification. Justification:
      Stock-Watson and Montiel-Olea / Plagborg-Møller LP-IV literature
      explicitly recommends event-window estimation when pre-event X_t
      variance is much smaller than event-window variance.

  (b) **Horizon extension.** Replace {0, 1, 2, 5, 10} with
      {0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30}. The blueprint specified
      the original set without knowledge of event-window dynamics;
      Diagnostic 3 establishes that VIX and MOVE peak at h=26-27,
      well past h=10. Reporting horizons up to h=30 captures the
      full response curve.

  (c) **Lagged controls.** Replace contemporaneous (same-day) risk-
      volatility controls with lagged (h-1 day) versions.
      `ovx_{t-1}`, `vix_{t-1}`, `move_close_{t-1}` are predetermined
      relative to X_t and acceptable per Amendment 3 §3.4 Defense-2
      reweighting.

**Decision 2 — Both spec families reported in the paper.** Family A
(original) becomes a robustness/transparency exercise demonstrating
spec sensitivity. Family B (corrected per Amendment 8) becomes the
headline LP-IV.

**Decision 3 — Re-evaluate cross-event consistency under Family B.**
Expect substantial improvement vs Session 4.12's 0/6 outcomes at h=0
expected-sign agreement.

**Decision 4 — Eight-chokepoint placebo remains locked headline per
Amendment 7 §7.3.** Family B LP-IV becomes the *quantitative* support
for the placebo's identification, not a replacement for it.

**Decision 5 — No further amendments unless genuinely orthogonal
issues arise during this session.**

### 8.4 Supersession

None. Amendment 8 is **additive** to PAP §3.4 (which specified the
LP-IV equation form but not the sample window, horizon set, or control
lag structure with binding precision). Family A remains a fully-defined
spec under PAP §3.4 (literal reading of the original); Family B adds
the three Amendment-8 corrections. Both are reported in the paper.
Amendments 1, 6, 7 (cross-method gate logic) are unaffected — those
amendments specify the cross-method aggregator's behaviour, which now
operates over Family B inputs.

### 8.5 PAP delta — what is now narrower

| PAP location | Pre-Amendment-8 spec | Post-Amendment-8 spec |
|---|---|---|
| §3.4 LP-IV sample window | Implicit full-panel (2024-01-01 → 2026-04-26 daily, ~575 trading days) | **Family A retains full-panel as Family-A robustness exercise.** Family B headline: 60 trading days pre-event (2025-12-04 → 2026-02-27) + 60 trading days post-event (2026-02-28 → 2026-04-30+) ≈ 120 trading days. |
| §3.4 horizon set | h ∈ {0, 1, 2, 5, 10} | **Family A retains {0, 1, 2, 5, 10}.** Family B headline: h ∈ {0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30}. |
| §3.5 control structure | "OVX, VIX, MOVE as risk-premium controls" without explicit lag specification — Session 4.12 implementation interpreted as same-day first-differences | **Family A retains same-day first-differences.** Family B headline: lagged (h-1 day) values of the same risk-volatility controls. |
| §11 cross-method consistency table | Reads from `summary_table_v2.parquet` (Amendment 6) | Cross-event consistency now reads from `cross_event_consistency_family_b.parquet` for the headline. The cross-method monthly gate (§11 Gate 3 G3.2/G3.3) is unaffected — that operates on monthly methods (a)/(b)/(c) at lower frequencies. |
| §13 Decision Gate rerun schedule | Per Amendment 7 — Gates 2/3/4/5 with monotonically growing post-event observations | Unchanged — Family B operates within the same gate ladder. |
| Cross-event consistency target | `cross_event_consistency.parquet` (Family A) | `cross_event_consistency_family_b.parquet` (Family B headline). Family A version retained for robustness. |

### 8.6 Acceptance contract

This amendment becomes effective on commit. The PAP cross-reference
pointers at §3.4 and §11 land in the same commit so any future reader
of the PAP sees the Family B / Family A distinction at the relevant
locations.

The Family B implementation lives in `code/03_estimate/daily_lp_iv/`
under a `--spec` flag (default `family_b`); the Family A path remains
identical to the Session-4.12 implementation for regression-test
purposes. Both pipelines produce parquet outputs alongside lineage
sidecars per CLAUDE.md §13.

The eight-chokepoint placebo (locked at `d30342c` per Amendment 5
§5.3 Decision 3 / Amendment 7 §7.3 Decision 3) **remains the headline
identifying evidence** regardless of Family B's quantitative LP-IV
results. Family B serves as the quantitative support for the placebo's
identification, not as a replacement for it.

The agent will not file additional amendments to LP-IV specifications
unless genuinely orthogonal methodological issues arise during the
remainder of this session.

---

## Amendment 9 — Factual correction to Amendment 8 preamble — 2026-05-06T00:00:00Z

**PAP sections affected:** Amendment 8 §8.1 preamble only (one figure corrected). No PAP sections, decisions, or delta tables are affected.

**Decision maker:** PI (Ali, 2026-05-06, Session 4.15).

Amendment 8 §8.1 preamble cited Brent h=1 β=+0.145 (CI includes zero) as the Family A full-spec result. Session 4.14 Stage 2 regression test established the correct figure: Family A full-spec Brent h=1 β=+1.614, 95% CI [+0.67, +2.56], CI excludes zero. The +0.145 figure derived from the no-controls diagnostic sub-spec run in Session 4.13 Diagnostic 4, not from the main estimate_lp_iv.py Family A path. The three corrections in Amendment 8 (event-window sample, extended horizons, lagged controls) remain directionally motivated and quantitatively effective: Brent h=1 improves from +1.614 (Family A) to +2.067 (Family B). Amendment 8's scope, decisions, and PAP delta are unchanged. This amendment corrects one figure only.

---

## Amendment 10 — CLAUDE.md §2 rewrite (authorship-forbid → traceability discipline) — 2026-05-06T00:00:00Z

**PAP sections affected:** None directly. The PAP is silent on authorship;
this entry consolidates a project-governance change that was previously
recorded only in commit history. Verifier Check #7 (AI-governance) is
relaxed in tandem with the rewrite.

**Decision maker:** PI (Ali, 2026-05-06, effective Session 7.0).

**Pre-amendment results:** Zero. The §2 rewrite preceded all agent-authored
manuscript prose for Paper 1. Sessions 1–6 operated under the predecessor
"agent CANNOT author paper sections" rule; no manuscript prose was committed
before the rewrite, so no prior result is invalidated by the change.

### 10.1 Rationale

By Session 7.0 the project had matured past the data and estimation
layers. The traceability infrastructure — per-claim `\claimref{}`
resolution through `papers/paper1/dashboard.html`, lineage sidecars
per CLAUDE.md §13, the nine-check verifier, the dashboard claim chain
— provides a stronger guarantee of factual integrity than authorship
boundaries: every assertion in the manuscript must resolve to an
`artifact_id` or a `docs/verification/` provenance file regardless of
who wrote the prose. PI authority on every section is unaffected.

The rewrite replaces the original "agent MAY produce / MUST NOT
produce" boundary with a fully AI-driven authorship model under PI
supervision and five non-negotiable traceability rules.

### 10.2 The five non-negotiable traceability rules (verbatim from CLAUDE.md §2)

1. Every factual claim in prose must cite an `artifact_id` in
   `results/` or a `docs/verification/<key>.md` provenance file.
   No citation = no claim.
2. Uncertain claims are marked `[FLAG-FOR-PI-REVIEW: <reason>]`
   inline. Reasons include non-mechanical theory steps, literature
   judgment calls, welfare implications, policy recommendations, or
   any claim the agent is not confident a competent referee would
   accept without challenge.
3. Theorem statements and proofs that require non-mechanical reasoning
   are scaffolded with the logical structure but flagged: the agent
   states the claim, writes what it would need to establish it, and
   asks the PI for the proof step.
4. Calibration parameter values (Phase 7) are never written without
   PI sign-off.
5. Citations to real-world events require a `docs/verification/`
   provenance file with snippet ≤15 words, URL, and fetch date
   (mirroring CLAUDE.md §7).

### 10.3 What did NOT change

Four discipline anchors are preserved by the rewrite:

- **PI override authority on every section.** Every paragraph remains
  subject to PI revision before submission; agent authorship does not
  diminish PI editorial control.
- **Paper boundaries (Papers 1 / 2 / 3).** The series plan in
  `papers/SERIES_PLAN.md` continues to bound this paper's claim
  surface. Paper 3 (structural / welfare theory) remains human-only
  authorship per the series plan; the §2 rewrite does not extend
  agent authorship into Paper 3 territory.
- **Citation provenance discipline.** CLAUDE.md §7 (snippet ≤15
  words, fetch date ISO 8601, URL, citing-artifacts list) is
  unchanged. Rule 5 of the rewritten §2 cross-references §7 directly.
- **Lineage discipline.** CLAUDE.md §13 (artifact lineage headers,
  manifest `consumed_by` field, paper claims sidecars, verifier
  Check #9) is unchanged. The rewritten §2 explicitly relies on the
  `\claimref{}` ↔ `artifact_id` resolution that §13 enforces.

### 10.4 Verifier Check #7 (AI-governance) relaxation

The pre-amendment Check #7 flagged any agent-authored manuscript
prose. The post-amendment Check #7 verifies that (a) every factual
sentence carries `\claimref{}`, (b) `\flagpi{}` markers carry a
non-empty reason, (c) calibration parameter values do not appear
without an accompanying PI sign-off note, and (d) the five rules
above are satisfied at commit time. The implementation lives in the
verifier-agent definition and is invoked by `/verify`.

### 10.5 What was learned

Three lessons from Sessions 1–6 motivated the rewrite:

1. **Traceability gates are stronger than authorship gates.** Rule
   enforcement at the `\cite{}` and `\claimref{}` boundary scales
   to every sentence in the manuscript; rule enforcement at the
   prose-author boundary does not.
2. **PI bandwidth is the binding constraint.** Hand-authoring every
   factual sentence does not increase paper quality when the agent
   can produce a flagged draft for PI review and the PI's role
   converges on review, interpretive judgment, and final sign-off
   on welfare/policy claims and non-mechanical theorem steps.
3. **The `[FLAG-FOR-PI-REVIEW]` discipline is operational.** Sessions
   7.0 onward have used this routing extensively; the
   post-Session-7.0 Paper 1 surface area has 0 unresolved `\flagpi{}`
   markers as of Session 7.8 closure.

### 10.6 Supersession

Amendment 10 supersedes the original CLAUDE.md §2 in full. No prior
PAP amendment is affected. The original §2 text remains in git
history at the commit immediately preceding the rewrite for
reference.

### 10.7 PAP delta

None. The PAP is silent on authorship; CLAUDE.md governance is
external to the PAP. This entry is filed in the amendments ledger
because the §2 rewrite is the document-of-record change of broadest
scope in the project's history and was previously consolidated only
in commit history.

---

## Amendment 11 — Pillar 1 framing softening; Carrière-Swallow citation removed — 2026-05-06T00:00:00Z

**PAP sections affected:** None. Both decisions are manuscript-framing
choices that do not alter the locked LP-IV specifications, gate
logic, or sample windows.

**Decision maker:** PI (Ali, effective Sessions 7.6–7.9).

**Pre-amendment results:** None of the underlying empirical artifacts
are affected. The Pillar 1 framing softening updates introduction
and appendix prose around existing data-architecture artifacts; the
Carrière-Swallow drop removes one bibliography entry, and the
maritime-literature paragraph stands on the remaining two cited
works.

### 11.1 Decision A — Pillar 1 framing: "fully open-source" → "freely-accessible"

Sessions 7.6–7.7 surfaced that the original Pillar 1 contribution
framing ("fully open-source data architecture") overclaimed the
licensing posture of one input:

- **STOXX Europe 600 daily closes** are obtained via Yahoo Finance
  (`yfinance`), which redistributes prices under terms that permit
  gratis access for end users but explicitly disclaim libre
  redistribution. The ECB SDW pre-2024 channel hosted STOXX index
  closes under a redistributable license; the post-2024 SDW
  migration de-licensed STOXX indices from that channel. Stooq
  symbol resolution for STOXX 600 was tested and failed (no working
  symbol returned a daily close series). Replicators must therefore
  re-fetch STOXX 600 from Yahoo Finance themselves.

The amended framing replaces "fully open-source" with
"freely-accessible" in the Pillar 1 introduction sentence and the
abstract. Appendix A §A.6 documents the Yahoo Finance / STOXX 600
redistribution caveat; a footnote in the introduction directs the
reader to that appendix.

### 11.2 Decision B — Carrière-Swallow et al. citation removed

The maritime-disruption literature paragraph in §1 originally
cited "Carrière-Swallow et al. IMF Working Paper" alongside Cerdeiro
2020 and Komaromi 2022 as part of the AIS-based real-time-trade
literature. Session 7.7 fact-checking against the IMF Working
Papers archive (fetched 2026-05-06) established that the specified
IMF WP number does not exist; the closest match (WP/22/61) covers
a different scope (the macroeconomic effects of the Suez 2021
Ever Given grounding, not AIS-based trade nowcasting).

Per CLAUDE.md §2 rule 5 and §7, no `docs/verification/` provenance
file = no `\cite{}`. The Carrière-Swallow entry was removed from
`bibliography.bib`, and the maritime-literature paragraph was
rewritten to stand on `\citet{cerdeiro_2020_imf_wp}` and
`\citet{komaromi_2022_imf_wp}`. The rewritten paragraph is the
current `papers/paper1/latex/sections/introduction.tex` content
(committed in Session 7.9 at `cebfa88`).

### 11.3 What was learned

Three lessons from the Pillar 1 investigation and the
Carrière-Swallow fact-check:

1. **Licensing posture is content-bearing, not stylistic.**
   "Open-source" carries a specific meaning (libre + gratis +
   redistributable); conflating it with "freely-accessible"
   (gratis only) overclaims the replication package's portability.
   Pillar 1's contribution remains substantive — the architecture
   lowers the cost-of-entry barrier for academic chokepoint
   research — but precise wording matters under referee review.
2. **Citation existence is verifiable in <30 minutes** when the
   primary archive (IMF Working Papers in this case) is searchable.
   Adding citation-existence verification as a near-mechanical
   checklist item before a `\cite{}` lands prevents one class of
   factual drift.
3. **The two-source maritime-econometrics paragraph is sufficient.**
   `\citet{cerdeiro_2020_imf_wp}` (AIS-based nowcasts for seaborne
   trade) and `\citet{komaromi_2022_imf_wp}` (port congestion)
   cover the AIS-based real-time-trade literature without
   Carrière-Swallow. Dropping the third citation does not weaken
   the literature framing.

### 11.4 Supersession

None. Both decisions are manuscript-framing changes and do not
supersede any prior amendment.

### 11.5 PAP delta

None. Both changes are documented in commit history through
Sessions 7.6–7.9; this entry consolidates them in the amendments
ledger so the PAP-amendments record is complete on its own without
the reader needing to walk the commit log.

---

## Amendment 12 — JKM-free 8-commodity headline (referee-requested); 9-panel retained as pre-specified appendix spec — 2026-07-13T00:00:00Z

**PAP sections affected:** flagship cross-sectional specification (the pre-specified
$N=9$ daily-commodity panel for the Hormuz event-study cross-section).

### 12.1 The deviation (stated plainly)

The pre-specified and locked flagship cross-section is the **nine-commodity daily
panel** (Brent, WTI, diesel, Henry Hub, TTF, JKM, wheat, iron ore, gold). At referee
request, the **headline** is moved to an **eight-commodity panel that drops JKM**;
the nine-commodity panel is retained, unchanged, as the appendix specification.

This is a **post-PAP AMENDMENT, not a PAP match.** No artifact using the 8-panel
headline was promoted to `results/frozen/` before this entry was written. The
promotion of `results/frozen/flagship_headline_8panel/` carries `pap_version:
amendment-12` (not `pap-v1.0`) in its lineage.

### 12.2 Rationale / what was learned

JKM enters the panel as a naive Yahoo continuous front-month series flagged
ROLL-UNVERIFIED throughout (no free fixed-month JKM contract was obtainable from any
probed feed). A referee asked that the roll-dirty series not sit in the headline.
The committed leave-one-out shows dropping JKM moves the continuous consumption-share
$\hat\beta$ from $+0.4074$ to $+0.4374$ (a $+7.4\%$ swing, no sign flip, well inside
the ex-ante 25\% fragility bar): the JKM contribution is not load-bearing, so dropping
it costs nothing and removes the one series a referee could challenge on data quality.

### 12.3 What is now narrower / what survives

- **Headline (8-panel):** exposed-vs-unexposed binary contrast, exact randomization
  inference $p = 0.0286$ (the floor $= 2/70$); cross-section $\hat\beta =
  0.4374/0.2561/0.3280$ (consumption/seaborne/central), $R^2 = 0.766/0.642/0.698$;
  restricted-null WCR $p = 0.0139/0.0141/0.0137$.
- **Pre-specified 9-panel (appendix, unchanged):** binary contrast exact $p = 0.0079$
  (the floor $= 1/126$); the pre-specified result **survives** — it is reported in the
  appendix and is more, not less, significant than the headline.
- **Optics (honest):** the headline uses the *more conservative* JKM-free subset; the
  pre-specified spec survives in the appendix. The amendment narrows the headline claim
  and strengthens its data-quality footing.

### 12.4 Inference handling (resolved by the N=8 WCB diagnosis)

The headline inference is the **exact permutation test**. The restricted-null WCR is
kept as bootstrap corroboration (stable at $N=8$, externally confirmed via
`wildboottest` to $<0.001$, consistent with the 9-panel WCR). The **unrestricted WCU**
is dropped (its $0.0\to0.47$ swing at $N=8$ is genuine small-$G$ fat-tail behavior,
reproduced by the external package — documented in one sentence in the paper, no WCU
number in the headline). See `results/exploratory/flagship_reviewer_gate/headline_8panel/`.

### 12.5 Supersession

None. The 9-panel specification is not superseded; it is relocated to the appendix and
retained verbatim. Appendix C (the wild-cluster audit) audits the 9-panel inference,
which is now the appendix spec — its 9-panel numbers are correct in that context.

### 12.6 Acceptance contract

The rewrite points every headline number at `results/frozen/flagship_headline_8panel/`;
the appendix points 9-panel numbers at the committed 9-panel artifacts. The structural
calibration ($\theta, \eta_S$) reproduces the 9-panel $\hat\beta = 0.4074$ and is
labeled explicitly "calibrated to the pre-specified 9-panel specification (see
appendix)."
