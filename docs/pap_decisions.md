# PAP Design Decisions — Binding Bottlenecks

Resolution of all `[PROPOSED]` and `[VERIFY]` items from `docs/pre_analysis_plan.md`.
Every item here corresponds to a marker removed from the PAP before tagging `pap-v1.0`.
Date resolved: 2026-05-02.

---

### P1: X_t formula (chokepoint-pressure index)

**Decision:** `X_t = max(0, log(AIS_baseline_t / (AIS_raw_t + 0.5)))` where `AIS_baseline_t`
is the 90-day trailing mean of `AIS_raw` computed on the window [t−119, t−30] (30-day gap
to avoid look-ahead leakage). `AIS_raw_t` is the daily DWT>50,000 transit count through
the Hormuz corridor gate (26°35′N ± 0.25°), triangulated and Kalman-smoothed per blueprint
§5.2.1. The +0.5 offset avoids log(0) on days with near-zero traffic (valid because the
offset is negligible on typical transit days of 50–150 vessels). X_t ≥ 0 with X_t = 0 in
the slack regime and larger values signalling greater binding pressure, in log-point units.

**Rationale:** Log specification is standard in LP-IV for count-like quantities (Ramey 2016).
Truncation at zero focuses identification on disruptions rather than symmetrically rewarding
above-baseline traffic, which is theoretically unmotivated. AIS-only construction avoids
circularity with imputed series; the three-protocol robustness forms test sensitivity to
X_t constructions that incorporate BDTI/BCTI.

**Alternative considered:** Standardised z-score normalisation. Rejected because the
coefficient scale would shift with the estimation window, making replication and structural
mapping harder.

**Reversal cost:** Low — modifying the baseline window or offset constant requires only
re-running the AIS acquisition script and re-running all downstream estimation. A PAP
amendment is required.

---

### P2: Z_t instrument structure (Bartik-style)

**Decision:** Maintain `Z_t = JWC_binary_t × X_t`. Accept Bartik-style IV structure.
JWC_binary_t = 1 if any JWLA circular added or amended a Listed Area covering Hormuz
Strait or Persian Gulf in [t−6, t] (7-day look-back), 0 otherwise. The instrument is
positive only when (a) a geopolitically-determined listing change occurred AND (b) transit
physically collapsed. The paper explicitly states in §3 that the aggregate IV identifies a
bundle of channels and uses Defense 1 (granular cross-sectional) to isolate the physical
channel. This is consistent with Acemoglu, Carvalho, Ozdaglar, Tahbaz-Salehi (2016 AER).

**Rationale:** The alternative of using JWC_binary alone (without the transit-intensity
weight) loses within-event variation — once Hormuz is listed, the binary stays at 1 for
many consecutive days, inflating the first stage mechanically. The interaction with X_t
retains continuous variation in instrument intensity, which strengthens the first stage and
tightens the exclusion-restriction argument: when JWC lists Hormuz but transit has not yet
collapsed (Z_t ≈ 0), those observations contribute no instrument variation and thus no
bias risk.

**Alternative considered:** Z_t = JWC_binary_t only (pure binary). Rejected because it
conflates the political trigger with heterogeneous physical severity, sacrificing first-stage
power and making the structural interpretation less precise.

**Reversal cost:** Medium — changing the instrument construction requires re-running first
stage diagnostics and all 34 robustness specifications. PAP amendment required.

---

### P3: Outcome variable list and classification

**Decision:** Headline Table 1 outcomes: (1) Bundesbank WAI (weekly), (2) Eurostat IPI
sts_inpr_m (monthly), (3) STOXX 600 log-price (daily). Appendix Table A.1 outcomes:
(4) Eurocoin (monthly). iTraxx Crossover is a control (W_{t−k}), not an outcome.
Imputed daily inflation (HICP_infl) is an imputation validation series, not a headline
outcome variable.

**Rationale:** WAI and IPI directly measure real economic activity (the paper's core
claim). STOXX 600 provides high-frequency validation that financial markets respond.
Eurocoin is a composite derived partly from IPI and WAI, making it redundant in the
headline table but useful as a robustness check in the appendix. iTraxx Crossover
as an outcome would introduce a financial-channel test that competes with the paper's
narrative focus on real activity.

**Alternative considered:** Include Eurocoin in headline Table 1. Rejected because
Eurocoin's composite nature makes its LP-IV coefficient harder to interpret
structurally and it partially double-counts the WAI/IPI signal.

**Reversal cost:** Low — adding or reclassifying an outcome variable requires adding
a table column and a PAP amendment, but does not change the identification strategy.

---

### P4: Horizon grids and pre-specified h*

**Decision:** Daily outcomes (STOXX 600): h = 0, 1, ..., 40 trading days. Weekly
outcomes (WAI): h = 0, 1, ..., 12 weeks. Monthly outcomes (IPI, Eurocoin): h = 0, 1,
..., 6 months. Pre-specified cross-sectional horizon h* = 4 for weekly WAI (4 weeks),
h* = 28 for daily STOXX (28 trading days ≈ 4 calendar weeks), h* = 1 for monthly IPI
(1 month as the nearest equivalent).

**Rationale:** The Hormuz event timeline (blueprint §4.1: 28 Feb to ~22 Apr 2026, ≈ 8
weeks) dictates that the peak effect should appear around 4–6 weeks. Setting H ≈ 2× the
expected peak window ensures we observe the full impulse-response including initial ramp-up
and partial reversion. h* = 4 weeks is chosen as the pre-specified "medium-term" horizon
to avoid horizon-searching; it falls before the expected peak in WAI but after short-run
adjustment, giving a clean structural reading.

**Alternative considered:** h* = peak of the estimated IRF chosen ex-post. Rejected
because this constitutes horizon-shopping, which would inflate the cross-sectional
regression t-statistic.

**Reversal cost:** Medium — changing H or h* requires re-running all LP-IV specifications
and updating Tables 1–3. PAP amendment required before any estimation re-run.

---

### P5: AIC candidate sets for lag length P

**Decision:** Daily outcomes: P ∈ {1, 2, ..., 21} (up to 1 trading month). Weekly
outcomes: P ∈ {1, 2, ..., 8} (up to 2 months). Monthly outcomes: P ∈ {1, 2, ..., 6}
(up to 6 months). AIC computed on the reduced-form OLS regression before IV. P is
selected once per (outcome, frequency) pair and held fixed across all horizons h.

**Rationale:** Upper bounds correspond roughly to the frequency of "regime-change"
in the underlying economic cycle (1 month of daily lags, 2 months of weekly lags, 6
months of monthly lags). These are standard choices in the LP-IV literature (Ramey 2016;
Plagborg-Møller & Wolf 2021). Wider upper bounds would over-parameterise given the
limited post-event sample size; narrower bounds risk under-controlling for persistence.

**Alternative considered:** BIC for lag selection. Included as a robustness
specification (Family A, §7.2) but not baseline because BIC penalises additional lags
more heavily, producing shorter lag structures that may leave serial correlation unaddressed.

**Reversal cost:** Low — changing the candidate set requires re-running AIC selection
and downstream estimation. PAP amendment required.

---

### P6: Sovereign CDS proxy and source

**Decision:** Drop sovereign CDS as a named control and substitute iTraxx Crossover
(European high-yield credit default swap index, iTraxx series from Markit/IHS, free
with registration, daily, already in Block B). iTraxx Crossover is a superior proxy
for the risk-premium channel relevant to this context: it directly measures credit risk
premia on European corporate/sovereign exposure and is highly liquid, making it more
informative than any single sovereign CDS series. The control set baseline W is:
{y_lags, X_lags, MOVE, OVX, VIX, iTraxx_crossover}.

**Rationale:** The blueprint §4.2 names "sovereign CDS" as a placeholder for a credit
risk control. No free daily sovereign CDS time series is available from the data
sources enumerated in blueprint §5: the ECB SDW (sdw.ecb.europa.eu) provides sovereign
CDS data only at monthly frequency and with limited country coverage; Markit sovereign
CDS panels require paid subscriptions; the BTP-Bund 10Y spread is available free (ECB
SDW and FRED) but is a rate differential, not a CDS, making its inclusion less clean
for the risk-premium channel. iTraxx Crossover resolves this without introducing a
paid-data dependency.

**Alternative considered:** BTP-Bund 10Y spread from FRED / ECB SDW as a free
daily series. Kept as a robustness check in Family B but not baseline because the
spread reflects duration risk and safe-haven flows in addition to credit risk,
contaminating the interpretation.

**Reversal cost:** Low — adding sovereign CDS to the control set if institutional data
access becomes available requires a PAP amendment and re-estimation.

---

### P7: Sample period and COVID treatment

**Decision:** Estimation sample: 2019-01-01 to 2026-04-30 (inclusive). COVID treatment:
include indicator variable `COVID_t = 1` for 2020-03-15 to 2020-06-30 (inclusive) in
the baseline W at all frequencies. The indicator is not interacted with other regressors
in the baseline; it is a level-shift dummy.

**Rationale:** Starting at 2019 gives five years of pre-event data for estimating the
AR dynamics of W while keeping the sample short enough to avoid structural breaks in
the pre-AIS era. Including the COVID period with a dummy rather than excluding it
preserves sample size and is standard in LP-IV applied to event windows (Plagborg-Møller
& Wolf 2021). Exclusion of the COVID period is Family C robustness specification (§7.2).

**Alternative considered:** Start date 2021-01-01 (post-COVID). Rejected because it
reduces the pre-event AR estimation window from 5 years to ~5 years with a gap, not
shorter but with a jump that COVID dummy handles more cleanly.

**Reversal cost:** Low — changing the sample window requires re-running all
specifications. PAP amendment required.

---

### P8: Sector-level outcome series for cross-sectional LP-IV

**Decision:** Use Eurostat IPI sts_inpr_m broken down by NACE Rev.2 Section
(letter-level: A, B, C, D-E, F, G-I, J, K, L, M-N, O-Q, R-U), monthly frequency.
Sector-specific outcome: `y_{i,t} = log(IPI_{i,t}) − log(IPI_{i,t−1})` (MoM log-change).
For sectors not covered by sts_inpr_m, use Eurostat STS sector index where available.

**Rationale:** sts_inpr_m is the standard Eurostat industrial production series with
NACE Rev.2 breakdowns, directly linkable to ICIO 2025 via the NACE-to-ISIC concordance
(P11). Monthly frequency matches the horizon h* = 1 month for the cross-sectional
dependent variable β̂_i^(h*).

**Alternative considered:** WAI sector-specific breakdown. Rejected because Bundesbank
WAI does not publish sectoral breakdowns at the NACE section level.

**Reversal cost:** Low — substituting an alternative sector index requires updating the
data acquisition script and re-running cross-sectional estimation. PAP amendment required.

---

### P9: Cross-sectional regression horizon and method

**Decision:** Second-step regression uses β̂_i^(h*) where h* is the pre-specified horizon
(P4: h* = 1 month for IPI). Use a single pre-specified horizon, not cumulative average.

**Rationale:** A single pre-specified horizon avoids interpretation ambiguity and horizon-
shopping. The cumulative average β̂_i = (1/H)Σ_h β̂_i^(h) was considered but rejected
because it mixes horizons with different signal-to-noise ratios and makes the cross-sectional
coefficient harder to map to the theoretical object (which is a point-in-time amplification).

**Alternative considered:** Cumulative average over h = 1,...,6. Retained as Family D
robustness check in §7.2.

**Reversal cost:** Low.

---

### P10: σ_eff combining rule

**Decision:** Hierarchy: (1) Atalay (2017 AEJ:Macro) published replication elasticities,
primary; (2) Hassler–Krusell–Olovsson (2021 JPE) calibration values, secondary for sectors
not covered by Atalay; (3) engineering HHI proxy (input concentration from OECD ICIO 2025),
tertiary for remaining gaps. No blending across sources for any given sector — the first
available source in the hierarchy is used. Engineering proxy as primary is robustness
Family F, §7.2.

**Rationale:** Atalay (2017) provides empirically estimated elasticities at the IO-sector
level from US data, which is the most directly grounded source. HKO (2021) provides
theoretically calibrated values for energy-related sectors specifically. The engineering
HHI proxy is mechanical and avoids estimation but loses distributional nuance.

**Alternative considered:** Meta-analytic prior weighting all three sources. Rejected
because it introduces mixing uncertainty that is hard to report transparently.

**Reversal cost:** Low — changing the combining rule requires updating a crosswalk CSV
and re-running the cross-sectional estimation.

---

### P11: NACE-to-ICIO sector crosswalk

**Decision:** Use OECD's published ISIC Rev.4 ↔ ICIO 2025 industry list as primary
concordance. Map NACE Rev.2 to ISIC Rev.4 using the correspondence table published by
Eurostat (https://ec.europa.eu/eurostat/documents/1965800/1978839/NACEREV.2INTRODUCTORYGUIDE.pdf
Annex; NACE Rev.2 ≡ ISIC Rev.4 at 2-digit level for sections A–U with minor exceptions).
Concordance documented in `code/01_acquire/nace_icio_crosswalk.csv`. Sectors with no
ICIO equivalent are excluded from the cross-sectional regression (documented in the table
footnote).

**Rationale:** The OECD designed ICIO 2025 using ISIC Rev.4 classification, and NACE
Rev.2 was developed jointly with ISIC Rev.4. The 2-digit level correspondence is
essentially one-to-one for the manufacturing and services sections most relevant to
energy-intensity analysis.

**Alternative considered:** Hand-matching using descriptions. Rejected because the
OECD/Eurostat official concordance is auditable and deterministic.

**Reversal cost:** Low.

---

### P12: Country sample for cross-country panel

**Decision:** Baseline country panel = all OECD member countries (38) satisfying both:
(a) coverage in ADB MRIO 2024, AND (b) Hormuz exposure ε_c > 0.05 (i.e., ≥ 5% of total
energy imports from Persian Gulf region per UN Comtrade HS 2709+2710 from GCC + Iraq,
averaged 2022–2024). Countries not meeting threshold are excluded from the panel but
included in an appendix table. Final list documented in
`docs/decisions/cross_country_panel_countries.md` during data acquisition (Step 4).

**Rationale:** The 5% threshold excludes countries where the Hormuz channel is not
load-bearing for their energy supply, reducing noise and making the exclusion restriction
more credible. Canada and Australia are likely excluded (domestic/non-Hormuz supply
dominant). Japan, Korea, Germany, France, Italy, Netherlands, Spain are likely included.

**Alternative considered:** All 38 OECD countries regardless of exposure. Included as
robustness check in Family H (§7.2 pooled panel).

**Reversal cost:** Low.

---

### P13: Defense 2 stability threshold

**Decision:** 25% threshold confirmed: |β^(h)_full / β^(h)_restricted − 1| < 0.25 at
h = h* for WAI. Pass criterion: β^(h) stable within 25% magnitude when augmented controls
(MOVE, OVX, VIX, iTraxx_crossover) are added to the baseline W.

**Rationale:** 25% is the standard "small-coefficient-drift" criterion used in granular
IV applications. In LP-IV at the Econometrica level, a coefficient that moves by more
than 25% when risk-premium proxies are added provides meaningful evidence of channel
contamination. Less than 25% is within the noise of LP estimation at this sample size.

**Alternative considered:** 10% threshold (stricter). Rejected because at h=h* the LP-IV
coefficient has substantial estimation uncertainty; 10% would confound estimation noise
with genuine channel contamination.

**Reversal cost:** Low.

---

### P14: Defense 3 thresholds (intra-day window)

**Decision:** Imputed BDTI/BCTI or JWC AP rate: statistically significant response at
α = 0.05 (one-sided) in the [0, +60 min] window relative to the first UKMTO/Reuters
timestamp of each JWC circular. STOXX 600: no significant response at α = 0.10 (two-sided)
in the [0, +30 min] window.

**Rationale:** The 60-minute window for shipping indices reflects realistic market
microstructure: shipping brokers and tanker operators respond to JWC amendments within
the trading day but not the first few minutes. The 30-minute window for equity markets
is standard in the event-study literature (Nakamura & Steinsson 2018 QJE). Using α = 0.10
for the non-rejection test (STOXX) makes the test of no-financial-response harder to pass,
which is the conservative direction (it is harder to argue the null is maintained).

**Alternative considered:** 120-minute window for BDTI/BCTI. Rejected because 120
minutes begins to include market-wide price-discovery that may not be event-driven.

**Reversal cost:** Low.

---

### P15: Defense 4 placebo significance level

**Decision:** Non-rejection of β̂^(h)_placebo = 0 at α = 0.10 (two-sided) after
Holm–Bonferroni correction across all H daily horizons.

**Rationale:** Using α = 0.10 rather than 0.05 for the placebo null test is deliberately
conservative in the direction of maintaining the null (harder to claim null is satisfied).
At Econometrica level, placebo tests are shown with full IRF plots; the formal test
supplements the visual inspection.

**Alternative considered:** α = 0.05. Retained as a footnote robustness comment but
not the binding gate criterion.

**Reversal cost:** Low.

---

### P16: Bab-el-Mandeb event start date

**Decision:** Placeholder date 2024-01-12, defined as the date of the first UKMTO
maritime advisory formally recommending commercial vessels avoid the southern Red Sea
and Bab-el-Mandeb corridor in the 2024 Houthi campaign. This date must be verified
against the ukmto.org public archive during data acquisition (Step 4); if confirmed
date differs from 2024-01-12 by more than 7 days, file a PAP amendment before running
the Bab-el-Mandeb OOS replication. The estimation script reads the event date from a
configuration file (`code/01_acquire/event_dates.yaml`) to ensure a single-point-of-change.

**Rationale:** The Houthi Red Sea campaign escalated through November–December 2023
with the first large-scale commercial vessel seizure (Galaxy Leader) on 2023-11-19.
However, the formal UKMTO advisory explicitly covering the Bab-el-Mandeb corridor
(which defines the instrument for this OOS event) came in early January 2024 based on
public reporting. January 12, 2024 is the provisional best estimate pending archive
confirmation.

**Alternative considered:** 2023-11-19 (Galaxy Leader seizure). Rejected as event start
because the instrument requires a formal UKMTO listing change, analogous to JWC
amendments in the Hormuz specification.

**Reversal cost:** Low — date is in a config file; changing it re-runs only the BAM
OOS replication.

---

### P17: Russia–Ukraine gas intensity definition

**Decision:** `gas_intensity_t = max(0, 1 − ENTSOG_RU_flow_t / ENTSOG_RU_baseline_t)`
where `ENTSOG_RU_flow_t` = total daily Russian gas flow to Europe summed across all
Russian entry points in the ENTSOG Transparency Platform, and `ENTSOG_RU_baseline_t`
= 90-day trailing mean ending 30 days before t (same window as X_t in §2.1 for
consistency). Event start: 2022-02-24 (invasion date; binary = 1 from this date).

**Rationale:** Directly parallels the AIS_intensity construction for Hormuz, using the
physical flow metric (pipeline gas volumes) as the severity scaler. ENTSOG provides
daily cross-border flow data at point level via public API.

**Alternative considered:** TTF price spike as intensity measure. Rejected because TTF
is a financial market variable subject to anticipation and speculation effects, which
contaminates the placebo instrument.

**Reversal cost:** Low.

---

### P18: Three-protocol "qualitatively identical" operationalisation

**Decision:** Pass criterion: for WAI at h = h* (4 weeks), across Forms 1, 2, and 3:
(a) all three point estimates have the same sign, AND (b) the pairwise intersections of
90% confidence intervals are non-empty (i.e., Form1∩Form2 ≠ ∅, Form1∩Form3 ≠ ∅,
Form2∩Form3 ≠ ∅). If (a) passes but (b) fails for one pair, classify as "consistent in
sign, imprecise in magnitude" and report as a finding about data-construction sensitivity,
not a protocol failure.

**Rationale:** The blueprint's criterion ("qualitatively identical") implies sign-stability
at minimum and magnitude-proximity at best. CI overlap is the standard statistical formalisation
of "consistent" in an LP-IV context where point estimates are noisy.

**Alternative considered:** Requiring t-tests of equality across forms. Rejected because
LP-IV coefficients are highly correlated across the three forms (they share most of the
same data), making a rejection of equality misleading.

**Reversal cost:** Low.

---

### P19: Robustness battery — 34 specifications

**Decision:** Confirmed as specified in §7.2: 8 families (A through H) totaling 34
specifications across Families A–H plus the 3 imputation-protocol forms in §7.1. Each
family is run at WAI outcome, h = h* (primary), with full-IRF versions in the replication
package.

**Rationale:** 34 > 30 as required by blueprint §7.4. The families span the main
dimensions of specification uncertainty: lag structure, control set, sample window,
functional form, outlier treatment, X_t construction, regime conditioning, and event pooling.

**Alternative considered:** Pre-registration of fewer families with denser grids within
each. Rejected because cross-family variation (e.g., the interaction between lag choice
and sample window) is more economically informative than within-family density.

**Reversal cost:** Low — adding specifications to an existing family requires a PAP
amendment; removing them also requires amendment.

---

### P20 & P21: Multiple testing correction and significance levels

**Decision:** Apply Romano–Wolf step-down resampling correction (Romano & Wolf 2005
JASA, implemented via `ivmodels` or `statsmodels` bootstrap) for the joint family
{G3.2: δ₁ < 0, G3.3: φ^(h*) < 0}. Family-wise error rate α = 0.05. Gate 3 requires
both G3.2 and G3.3 to be rejected at the Romano–Wolf 5% level. Additionally report
unadjusted p-values in all tables so readers can apply their own correction.

**Rationale:** Romano–Wolf is preferred over Bonferroni–Holm for this two-test family
because it exploits the dependence structure between test statistics (both use the same
Hormuz event variation) and is uniformly more powerful than Bonferroni while controlling
familywise error at exactly 5%. The two-test family is small enough that the difference
between methods is modest, but Romano–Wolf is the right default for Econometrica-level
work.

**Alternative considered:** No correction (report unadjusted p-values only). Rejected
because without correction, the paper is exposed to a referee criticism about multiple
testing inflation across the three predictions.

**Reversal cost:** Low.

---

### P22: Gate 4 counterfactual validity criterion

**Decision:** For the SPR/IEA release counterfactual: outcome = WAI; evaluation window
= h = 4 weeks after 11 March 2026 (i.e., WAI change from 2026-03-10 to approximately
2026-04-07). Criterion: model-implied WAI change under counterfactual scenario falls
within the 90% LP-IV confidence interval for the realised WAI change over the same
window. "Reasonable error band" (blueprint §13.4) = the 90% LP-IV CI from the headline
specification.

**Rationale:** The LP-IV CI provides a data-grounded tolerance bound that does not
require choosing an arbitrary numerical tolerance. If the model's counterfactual
prediction is within what the reduced-form data could plausibly produce, the model is
validated. Using 90% rather than 95% CI gives the structural model a marginally easier
pass, appropriate since the goal is validation, not hypothesis rejection.

**Alternative considered:** ±20% of the LP-IV point estimate (paralleling the §9 model-fit
criterion). Rejected because the LP-IV point estimate has substantial uncertainty at this
horizon; the CI-based criterion appropriately accounts for this.

**Reversal cost:** Low.

---

### P23: Calibration target moment list

**Decision:** Confirm 8 moments M1–M8 from PAP §9 as the complete calibration target
set. No additional moments added. The 8 moments cover WAI IRFs at 3 horizons, IPI IRFs
at 3 horizons, the cross-sectional δ₁ coefficient, and the cross-country φ^(h*) coefficient.
These 8 moments span the full empirical content that the structural model must match.

**Rationale:** A structural model matching 8 distinct moments (across multiple outcomes,
horizons, and dimensions of heterogeneity) constitutes meaningful over-identification
for the purpose of validation. Adding more moments risks over-fitting the calibration to
the reduced form. M7 (δ₁) and M8 (φ^(h*)) are particularly informative because they test
the model's cross-sectional and cross-country predictions, not just the aggregate time-series.

**Alternative considered:** Add STOXX 600 IRF moments. Retained as non-binding diagnostic
moments (reported alongside M1–M8 but not included in the ±20% pass/fail criterion).

**Reversal cost:** Low — adding moments to the target set requires a PAP amendment and
re-calibration.

---

### V1: Atalay (2017) and HKO (2021) vintage and coverage

**Decision:** Use Atalay (2017 AEJ:Macro) published replication package, available from
AEA website under doi:10.1257/mac.20160241. Use Hassler, Krusell & Olovsson (2021 JPE)
replication files from the JPE data archive. Both provide IO-based sector elasticities
requiring concordance to ICIO 2025 sectors. The sector concordance from Atalay (2017)
BEA IO codes to ISIC Rev.4 is constructed using the BEA–UN ISIC concordance published
by the BEA (available as a crosswalk table at bea.gov). Document concordance in
`code/01_acquire/elasticity_crosswalk.csv` before running cross-sectional estimation.

**Rationale:** Published replication packages are the canonical source for research
elasticities; they are auditable, versioned, and citable. The BEA-to-ISIC concordance
is the standard mapping used in the network-economics literature (Acemoglu et al. 2012,
2016).

**Alternative considered:** Use sector elasticities from the OECD TiVA 2025
documentation. Rejected because TiVA does not publish sector-level substitution
elasticities; it reports trade shares.

**Reversal cost:** Low — updating the elasticity vintage requires updating a lookup CSV
and re-running cross-sectional estimation.

---

## Resolutions appended after premature tag (PI decisions)
**Date:** 2026-05-04. The following four items (C2, C3, C6, C7 from `docs/open_questions.md`) were
unresolved when `pap-v1.0` was prematurely tagged. Tag deleted; markers removed from PAP after
these decisions were recorded.

---

### C2 — Global financial-cycle proxy series

**Decision:** Primary series = Miranda-Agrippino & Rey (2020) GFCy index. Available from
Rey's LSE website as a quarterly index of global risky-asset prices, extended through 2024.
At quarterly observations, interpolate to weekly/monthly using cubic spline for baseline
control inclusion; carry interpolation method as a robustness variant (Family B).

BIS dollar-credit aggregate (quarterly, from BIS statistics) enters as a sensitivity check
in Family B alongside the augmented W specification. Broad dollar index DXY (FRED DTWEXBGS,
daily) enters only in the Family B robustness battery as a financial-cycle proxy alternative;
it does not appear in baseline W.

**Rationale:** Miranda-Agrippino & Rey (2020) is the standard instrument for the global
financial cycle in the macro-finance IV literature; it is orthogonal to country-level oil
exposure by construction. BIS dollar-credit captures the same cycle through a different
channel (global bank leverage) and provides a meaningful sensitivity. DXY is the simplest
proxy but conflates oil-demand effects with financial-cycle effects; restricting it to
robustness prevents contamination of the baseline exclusion restriction.

**Reversal cost:** Low — changing the GFCy series requires a data re-pull and
re-estimation; all downstream code is parameterised on the series name.

---

### C3 — Calibrated transit-collapse threshold τ_R for Prediction 3 regime classification

**Decision:** Primary threshold τ_R = 1.0 (one log-point of X_t), corresponding to a ≈63%
drop in AIS transit volume relative to the 90-day trailing baseline. This threshold is
structural: it requires a disruption at least one log-point in magnitude, ruling out
noise-driven regime activations.

Two sensitivity checks are pre-committed:
(i)  τ_R = 0: any baseline-relative collapse activates the binding regime (descriptive
     lower bound; equivalent to Family G robustness specification).
(ii) Data-driven kink: threshold estimated jointly with the σ_eff calibration at week 16
     using a grid search over τ_R ∈ {0.25, 0.50, 0.75, 1.00, 1.25, 1.50} to maximise
     discriminative power on the calibration sample (pre-2026 episodes). This variant is
     reported in the calibration appendix; it does not replace the primary τ_R = 1.0.

Headline Prediction 3 tables carry τ_R = 1.0. The §7.3 (week 16) calibration document will
ratify or trigger a PAP amendment if the data-driven kink differs substantially from 1.0.

**Rationale:** τ_R = 1.0 log-points is the conventional "large-disruption" threshold in
the maritime disruption literature (analogous to the one-standard-deviation shock convention
in IRF analysis). It provides a clean structural interpretation: the binding regime is
engaged when daily transits have fallen by more than half their pre-disruption mean.

**Reversal cost:** Medium — changing τ_R requires re-classifying R_t, re-running §6 LP-IV
by regime, and re-generating Prediction 3 tables. If week-16 calibration recommends a
different value, file a PAP amendment before re-running.

---

### C6 — BCTI training window

**Decision:** Default training window = 2018-01-01 to 2023-12-31, mirroring the BDTI
window specified in blueprint §6.2.1. If BCTI archived data begins after 2018-01-01
(due to data-vendor availability), the window is adjusted to start at the first archived
BCTI observation; this adjustment is logged in `code/05_impute/bcti_imputation.py` and
does not require a PAP amendment.

Ratification gate: at week 8 of the estimation phase, the data agent confirms the actual
first available BCTI date and logs the confirmed window in
`results/exploratory/imputation/bcti_window_confirmed.txt`. If the confirmed window
deviates materially (> 6 months) from 2018-01-01, a PAP amendment is filed before running
§9 validation.

**Rationale:** Blueprint §6.2.1 is explicit only for BDTI; it is silent on BCTI because
BCTI may have different archiving depth. Mirroring BDTI is the natural default; the
ratification gate ensures any deviation is documented rather than silently absorbed.

**Reversal cost:** Low — window adjustment changes only the training data slice; the
state-space model structure and §9 validation criteria are unchanged.

---

### C7 — Eurostat EU-SILC subjective energy-poverty module vintage

**Decision:** Conditionally deferred per blueprint §5.2.6. Resolution proceeds as follows:
- If Eurostat grants EU-SILC microdata access before week 32 (estimation phase):
  use the 2019 ad-hoc module "Income and living conditions" (variable HS140 — ability to
  keep home adequately warm) plus the 2020 module if available; document exact variables
  in `docs/verification/eusilc_module_vintage.md` at download time.
- If access is not granted by week 32: file a PAP amendment deferring §1.9 (distributional
  analysis) to the revision stage, and use OECD IDD Gini (`master_block_f_oecd_idd.parquet`)
  as the welfare proxy in the headline welfare table.

The OECD IDD fallback is already acquired and validated (see `../../Data/source_feasibility_report.md`,
Block F). Gate 4 (§11.4) records the outcome of the EU-SILC access attempt.

**Rationale:** EU-SILC microdata requires a formal Eurostat application; the outcome is
uncertain at PAP-freeze time. Blueprint §5.2.6 explicitly anticipates this contingency
and permits deferral to revision. The OECD IDD fallback provides adequate coverage of the
welfare heterogeneity question for a first-submission draft.

**Reversal cost:** Low for the deferral path; Medium if EU-SILC access arrives late and
the welfare section must be restructured.
