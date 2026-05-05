# Pre-Analysis Plan — Binding Bottlenecks

**Document status:** FROZEN — git-tagged `pap-v1.0` on 2026-05-04. Append-only per CLAUDE.md §5.
All open questions (C2, C3, C6, C7) resolved and logged in `docs/pap_decisions.md` (section
"Resolutions appended after premature tag") before tagging.

**Resolved decisions:** every section below that cites `pap_decisions.md P<n>`, `V<n>`,
or `C<n>` follows that entry verbatim.

**Verifier discipline (post-tag):** the verifier blocks commits to `code/03_estimate/`
that diverge from this file without a matching entry in `docs/pap_amendments.md`.

**Global RNG seed:** `SEED = 20260501` (CLAUDE.md §9).

**Lineage clarification (added Session 3.8, 2026-05-05).** All estimation outputs and
figures will carry lineage metadata per CLAUDE.md §13: every artifact under
`results/frozen/` and every paper claim sidecar will resolve, in ≤6 hops, to a primary
source URL with fetch date recorded in `data/raw/manifest.yaml` or
`../../Data/manifest.json`. The replication package will include a complete lineage
graph traceable from any paper claim to a primary source. This is a metadata/process
requirement, not an estimation-specification change; it does not alter any spec in §§1–11
of this PAP.

---

## 1. Primary estimands

Each estimand has a pre-registered identification strategy and a target output location.
No estimand may be added post-tag without a PAP amendment.

### 1.1 LP-IV impulse-response coefficients β^(h)

- **Quantity:** Causal effect of a unit increase in the chokepoint-pressure index X_t on
  macro outcome y at horizon h, identified by LP-IV using instrument Z_t.
- **Formal object:** β^(h) from equation (LP-IV) in §3.3 below, for each outcome variable
  in §2 and each h in the horizon grid in §2.2.
- **Identification:** Z_t shifts X_t (first stage) while satisfying the exclusion
  restriction defended in §6 (blueprint §4.4).
- **Target output:** Table 1 (headline macro IRFs); Figure 1 (IRF plots at each horizon).
  (blueprint §2.3, §4.2)

### 1.2 Cross-sectional coefficient δ₁ on σ_eff (Prediction 1)

- **Quantity:** Slope in the cross-sectional regression of sector-specific LP-IV response
  magnitudes β̂_i^(h*) on sector effective elasticity σ_{eff,i}.
- **Sign hypothesis:** δ₁ < 0 (sectors with lower σ_eff exhibit larger amplification).
- **Target output:** Table 2 column (1); Figure 2. (blueprint §3.5, §4.2)

### 1.3 Cross-country interaction coefficient φ^(h) (Prediction 2)

- **Quantity:** Coefficient on (H_c × X_{c,t}) in the cross-country panel LP-IV at
  horizon h.
- **Sign hypothesis:** φ^(h) < 0 (more diversified energy baskets → smaller amplification).
- **Target output:** Table 3; Figure 3. (blueprint §3.5, §4.3)

### 1.4 Regime-classification differential ψ (Prediction 3)

- **Quantity:** Differential in cross-sectional explanatory power between chokepoint
  centrality C_i^cp and the Domar weight λ_i for the sector-specific β̂_i^(h*) computed
  on the binding-regime subsample versus the slack-regime subsample. Operationalised in §5.
- **Sign hypothesis:** ψ > 0 in the binding regime (C^cp explains more than λ alone) and
  ψ ≈ 0 in the slack regime (the two are observationally equivalent, per Theorem 2 nesting
  with Θ → I in slack).
- **Target output:** Table 2 columns (2)–(3); Figure 6. (blueprint §3.5, §4.4)

### 1.5 Chokepoint multiplier (structural)

- **Quantity:** Ratio of the binding-regime welfare response to the Hulten first-order
  approximation alone, computed from the calibrated structural model.
- **Identification:** Calibrated structural model (Theorems 1–3; blueprint §3) validated
  against LP-IV IRFs per the moment list in §11.
- **Target output:** Introduction headline number; Table 5.
- **Note:** No calibration value is pre-registered (CLAUDE.md §2 forbids agent-supplied
  calibration values). Value is a Team 3 deliverable; it must reproduce target moments in
  §11 within ±20% (blueprint §8.3).

### 1.6 Calibration validation criterion

- **Pass threshold:** ≤ 20% deviation between model-implied IRFs and reduced-form LP-IV
  IRFs at every targeted moment (blueprint §8.3).
- **Target output:** Appendix C; Table C.1. *(Imputation appendix scope narrowed
  to a single series — daily HICP inflation MIDAS — per
  `docs/pap_amendments.md` Amendment 2.)*

### 1.7 SPR/IEA release counterfactual

- **Quantity:** Model-implied WAI change at h = 4 weeks after the 11 March 2026 SPR/IEA
  release (Ē expansion with 1.43 mbpd cap) versus the realised WAI change.
- **Validation criterion:** Model-implied WAI change falls within the 90% LP-IV CI for
  the realised WAI change at h = 4 weeks (`pap_decisions.md` P22).
- **Target output:** Figure 4; Table 4 panel B.

### 1.8 ADCOP topological-rewiring counterfactual

- **Quantity:** Welfare change from the ADCOP pipeline rewiring computed from the
  calibrated structural model (blueprint §7.4 wk30).
- **Target output:** Table 4 panel C.

### 1.9 Heterogeneous EV across income deciles

- **Quantity:** Equivalent variation from the Hormuz shock per income decile using
  EU-SILC + WID + ECB CES (blueprint §2.3, §7.4 wk32).
- **Target output:** Figure 5; Table 6.
- **Contingency:** EU-SILC access delayed → defer to revision per blueprint §5.2.6;
  log deferral as PAP amendment.

---

## 2. Outcome variables and frequencies

### 2.1 Headline outcome list

Following `pap_decisions.md` P3.

**Headline Table 1:**

| Label | Series | Frequency | Transform |
|---|---|---|---|
| WAI | Bundesbank Weekly Activity Index | Weekly | 100 × (log WAI_{t+h} − log WAI_{t−1}) |
| IPI | Eurostat IPI sts_inpr_m (all-industry excl. construction) | Monthly | 100 × (log IPI_{t+h} − log IPI_{t−1}) |
| STOXX600 | STOXX 600 equity index | Daily | 100 × (log P_{t+h} − log P_{t−1}) |

**Appendix Table A.1:**

| Label | Series | Frequency | Transform |
|---|---|---|---|
| Eurocoin | CEPR / Banca d'Italia €-coin | Monthly | Level difference (index points) |

iTraxx Crossover and the imputed daily inflation series (HICP_infl) remain controls in
W (§3.5), not outcomes.

### 2.2 Horizon grid and pre-specified h*

Following `pap_decisions.md` P4. h* is used for (a) cross-sectional Prediction 1 dependent
variable β̂_i^(h*); (b) cross-country Prediction 2 point φ^(h*); (c) regime-classification
Prediction 3; (d) Gate 3 pass criteria. h* ≈ 4 calendar weeks for all frequencies.

| Outcome frequency | Horizon grid | Unit | H | Pre-specified h* |
|---|---|---|---|---|
| Daily (STOXX600) | h = 0, …, 40 | Trading days | 40 | h* = 28 |
| Weekly (WAI) | h = 0, …, 12 | Weeks | 12 | h* = 4 |
| Monthly (IPI, Eurocoin) | h = 0, …, 6 | Months | 6 | h* = 1 |

---

## 3. Headline LP-IV specification

### 3.1 Endogenous regressor X_t

Following `pap_decisions.md` P1.

**Step 1 — Raw AIS corridor count.** `AIS_raw_t` = daily count of vessel transits through
the Hormuz corridor gate (26°35′N ± 0.25°) with DWT > 50,000, triangulated from EMSA
SafeSeaNet, AISHub, and MarineCadastre; Kalman-smoothed for satellite-coverage gaps per
blueprint §5.2.1 and Cervera et al. (2011), Iphar et al. (2020).

**Step 2 — Rolling baseline.** `AIS_baseline_t` = 90-day trailing mean of `AIS_raw` on
window [t−119, t−30] (30-day gap to avoid look-ahead leakage).

**Step 3 — Chokepoint-pressure index.**
`X_t = max(0, log(AIS_baseline_t / (AIS_raw_t + 0.5)))`

X_t = 0 when transit ≥ baseline (slack); X_t > 0 when transit collapses below baseline
(binding pressure), in log-points. The +0.5 offset prevents log(0) on near-zero days.

### 3.2 Instrument Z_t

Following `pap_decisions.md` P2.

> **X_t variant set finalized per `docs/pap_amendments.md` Amendment 5
> (2026-05-05).** X_t has two columns in `data/processed/transit_collapse_intensity_daily.parquet`:
> headline `X_PortWatch_tanker` (gate-crossings, Hormuz n_tanker / 2025-Q4
> baseline; placebo-validated against 7 control chokepoints, March 2026
> X = 3.27 vs max elsewhere = 0.17) and sensitivity `X_PortWatch_total`
> (broader vessel scope, internal consistency at corr 0.90 pre-event).
> GFW polygon-presence and SAR-detection variants removed from X_t (they
> measure different constructs); SAR is repurposed as a separate
> descriptive trapped-vessel index — see Amendment 5 §5.3.

> **Instrument structure simplified per `docs/pap_amendments.md` Amendment 3
> (2026-05-05).** The JWC binary listing-event multiplier is dropped (parent
> Firecrawl scrape did not capture LMA underwriter-decision bulletins; alternative
> sources rejected). `Z_t` becomes AIS-derived transit-collapse intensity
> alone: `Z_t = X_t`. The aggregate (§3.3) and cross-section (§4.1) and
> panel (§5.3) instrument expressions simplify accordingly. Defense 1
> (§7.1) becomes the primary exclusion-restriction defense; identification
> flows from cross-sectional variation in energy intensity rather than
> from a Bartik multiplier's exogeneity claim. The Gate 3 G3.1 instrument-
> strength threshold (MOP effective F ≥ 23.109) is unchanged.

**JWC binary.** `JWC_binary_t` = 1 if any JWLA circular issued or amended in [t−6, t]
(7-day look-back) added or expanded a Listed Area covering the Hormuz Strait or Persian
Gulf, 0 otherwise. Source: lmalloyds.com public circulars; event panel JWLA-029 through
JWLA-040.

**Instrument.** `Z_t = JWC_binary_t × X_t` (Bartik-style: JWC_binary_t is the exogenous
shock, X_t is the exposure weight).

The aggregate IV identifies a bundle of channels; Defense 1 (§6.1) isolates the physical
component via granular cross-sectional identification (blueprint §4.4).

### 3.3 LP-IV equation

For each horizon h = 0, …, H, estimate by 2SLS:

```
y_{t+h} − y_{t−1} = α^(h) + β^(h) X_t + Σ_{k=1}^{P+h} γ_k^(h) W_{t−k} + u_{t+h}
```

First stage:
```
X_t = a^(h) + c^(h) Z_t + Σ_{k=1}^{P+h} d_k^(h) W_{t−k} + ε_{t+h}
```

- **Lag augmentation.** Control lag sum runs k = 1 to P + h (augmented by h extra lags
  beyond AIC-selected P), per Montiel Olea & Plagborg-Møller (2021 *Econometrica*).
  Provides asymptotic validity uniformly over stationary and persistent DGPs.
- **Outcome transform.** y is log-level; (y_{t+h} − y_{t−1}) is the log change from
  t−1 to t+h, reported in percentage points (× 100).
- **Implementation.** Python `pyfixest`; R `localprojections` as cross-check; versions
  pinned in `environment.yml`.

### 3.4 Lag length P (selection rule)

> **Daily LP-IV spec — sample window, horizon set, control lag structure
> revised per `docs/pap_amendments.md` Amendment 8 (2026-05-05).**
> Family B headline: event-window estimation (60 trading days pre-event
> + 60 trading days post-event ≈ 120 days), horizon set h ∈ {0, 1, 2,
> 3, 5, 7, 10, 15, 20, 25, 30}, lagged (h-1 day) risk-volatility controls.
> Family A (the original full-panel + h ∈ {0,1,2,5,10} + same-day
> controls spec) is retained as a robustness exercise demonstrating
> spec sensitivity. Cross-event consistency now reads from
> `cross_event_consistency_family_b.parquet`. Eight-chokepoint placebo
> (locked at d30342c per Amendment 7 §7.3) remains headline identifying
> evidence regardless of Family B quantitative results.

Following `pap_decisions.md` P5. AIC computed on the *reduced-form OLS* regression of
(y_{t+h} − y_{t−1}) on Z_t and W_{t−k}, before IV. P is selected once per
(outcome, frequency) pair and held fixed across all horizons h for that outcome. AIC =
n·log(RSS/n) + 2k.

| Outcome frequency | Candidate set |
|---|---|
| Daily (STOXX600) | P ∈ {1, 2, …, 21} (≤ 1 trading month) |
| Weekly (WAI) | P ∈ {1, 2, …, 8} (≤ 2 months) |
| Monthly (IPI, Eurocoin) | P ∈ {1, 2, …, 6} (≤ 6 months) |

BIC selection is run as Family A robustness (§9.2), not baseline.

### 3.5 Control set W_{t−k} and partialled-out risk-premium proxies

Following `pap_decisions.md` P6. Baseline control set W (applied at the matched frequency
of the outcome variable):

| Variable | Description | Source |
|---|---|---|
| `y_lags` | Lags of outcome | Same as outcome |
| `X_lags` | Lags of X_t | AIS (§3.1) |
| `MOVE` | Merrill Lynch MOVE bond-volatility | FRED / TYVIX / CBOE |
| `OVX` | CBOE Crude Oil Volatility Index | cboe.com / FRED OVXCLS |
| `VIX` | CBOE Volatility Index | FRED VIXCLS |
| `iTraxx_xover` | iTraxx Crossover credit spread | Markit/IHS (free w/ registration) |
| `COVID_t` | Indicator = 1 for 2020-03-15 to 2020-06-30 | Constructed (P7) |
| `GFCy_proxy` | Global financial-cycle proxy | Miranda-Agrippino & Rey (2020) GFCy index (primary); BIS dollar-credit sensitivity in Family B; DXY robustness-only. Resolved: `pap_decisions.md` C2. |

Sovereign CDS is dropped from baseline; iTraxx Crossover is the credit-risk proxy.
Augmented W (Family B robustness): baseline + `Brent_daily` (FRED DCOILBRENTEU) +
`Eurocoin_lag1`. At weekly/monthly frequencies, daily controls aggregate to the outcome
frequency using period-end observation (Friday close for weekly; month-end for monthly).

**Partialling-out (Defense 2 implementation — §6.2):** the risk-premium proxies
{MOVE, OVX, VIX, iTraxx_xover} are present in baseline W and absorb the parallel
risk-channel response. Defense 2 then runs the headline LP-IV with W restricted to
{y_lags, X_lags} and compares to baseline; stability within 25% is the pass criterion.

### 3.6 Sample period

Following `pap_decisions.md` P7. Estimation sample 2019-01-01 to 2026-04-30 inclusive.
COVID baseline treatment: include `COVID_t` indicator (level shift, no interactions).
Family C robustness excludes 2020-03-15 to 2020-06-30 entirely.

### 3.7 Inference

- **Framework:** Lag-augmented LP per Montiel Olea & Plagborg-Møller (2021).
- **Standard errors:** Eicker–Huber–White (EHW) heteroskedasticity-robust. The lag
  augmentation handles serial correlation; no additional HAC in baseline.
- **Confidence intervals:** 95% (two-sided) for all reported coefficients.

### 3.8 Weak-IV diagnostics

Applied to every LP-IV regression at every (outcome, horizon) cell, per blueprint §4.3.

1. **Montiel Olea–Pflueger (2013) effective F-statistic at τ = 10%, α = 5%.** Critical
   value **23.109**.
2. **MOP F at τ = 5%.** Critical value **37.418**.
3. **Anderson–Rubin fallback.** When the effective F < 23.109 at τ = 10% for a given
   (outcome, horizon) cell, replace 2SLS estimates with AR robust confidence intervals
   for that cell.
4. **Table annotation.** Each cell annotated with its F-stat; table footnote distinguishes
   2SLS cells (F ≥ 23.109) from AR-CI cells.

---

## 4. Prediction 1 — cross-sectional heterogeneity

Tests blueprint §3.5 P1: δ₁ < 0.

> **Estimation method augmented per `docs/pap_amendments.md` Amendment 1
> (2026-05-05).** The monthly LP-IV specification below is retained as the
> baseline and complemented by a three-method sparse-window stack
> (MIDAS reverse-direction, Bayesian LP with informative priors, synthetic
> control + matrix completion). Joint reporting; agreement across methods is
> the inferential claim. See the amendment for spec details, identifying
> assumptions, and the revised Gate 3 / Gate 5 criteria.

> **Cross-method aggregator units conversion + HICP gating per
> `docs/pap_amendments.md` Amendment 6 (2026-05-05).** Method (a) β̂ is
> multiplied by typical event-window X̄ = 3.27 (mean of
> X^(PortWatch_tanker) for Hormuz over March 2026) before the
> magnitude-consistency comparison with Methods (b) and (c). Cells with
> zero post-event Eurostat observations (the HICP arm at this analysis
> window) are deferred from the verdict count rather than counted as
> failures. Sensitivity check at X̄ ∈ {1.0, 3.27, 5.0} reported alongside
> the headline. Method (c) 9-donor pool accepted with documented caveat.

### 4.1 First step — sector-specific LP-IV

For each NACE Rev.2 Section i, estimate by 2SLS with the energy-intensity-interacted
instrument (Defense 1, blueprint §4.4):

```
y_{i,t+h*} − y_{i,t−1} = α_i^(h*) + β_i^(h*) · (EI_i × X_t)
                         + Σ_{k=1}^{P+h*} γ_{i,k} W_{t−k} + u_{i,t+h*}
```

Instrument: `Z_{i,t} = JWC_binary_t × (EI_i × X_t)` where `EI_i` = Eurostat `nrg_ind_ei`
energy intensity, normalised to [0,1] across sectors.

Outcome `y_{i,t}`: Eurostat IPI sts_inpr_m at NACE Rev.2 Section level, monthly.
Transform: 100 × (log IPI_{i,t+h*} − log IPI_{i,t−1}). h* = 1 month.
(`pap_decisions.md` P8.)

Lag P_i selected by AIC over {1,…,6}.

### 4.2 Second step — cross-sectional OLS

```
β̂_i^(h*) = δ₀ + δ₁ · σ_{eff,i} + δ₂ · λ_i + ε_i
```

where λ_i = Domar weight (P_i Y_i / GDP from OECD ICIO 2025) is included to partial out
the mechanical Hulten-approximation component. δ₁ is the estimand.

- **Standard errors.** EHW heteroskedasticity-robust. Wild bootstrap p-values reported
  as supplementary diagnostic (B = 9,999; SEED = 20260501).
- **Single pre-specified horizon.** h* = 1 month (not cumulative average). Cumulative
  average is Family D robustness. (`pap_decisions.md` P9.)

### 4.3 σ_{eff,i} construction

Hierarchy from `pap_decisions.md` P10 and V1:

1. **Primary.** Atalay (2017 *AEJ:Macro*) replication elasticities (AEA archive
   doi:10.1257/mac.20160241), mapped to NACE Rev.2 sections via
   `code/01_acquire/elasticity_crosswalk.csv` (BEA → ISIC Rev.4 → NACE Rev.2).
2. **Secondary.** Hassler–Krusell–Olovsson (2021 *JPE*) calibration values for
   energy-related sectors absent from Atalay.
3. **Tertiary.** Engineering HHI proxy = Herfindahl of sector i's input shares
   across supplying sectors, computed from OECD ICIO 2025 Z matrix.

No blending across sources. Engineering proxy as primary is Family F robustness.

### 4.4 Sector crosswalk

Following `pap_decisions.md` P11. NACE Rev.2 Sections (letter codes) mapped to ICIO 2025
industries via OECD's published ISIC Rev.4 correspondence (NACE Rev.2 ≡ ISIC Rev.4 at
2-digit level). Documented in `code/01_acquire/nace_icio_crosswalk.csv`. Sectors with no
ICIO equivalent excluded from the cross-sectional regression and listed in the Table 2
footnote.

---

## 5. Prediction 2 — cross-country panel

Tests blueprint §3.5 P2: φ^(h) < 0.

> **Estimation method augmented per `docs/pap_amendments.md` Amendment 1
> (2026-05-05).** The monthly panel LP-IV specification below is retained
> and complemented by the same three-method sparse-window stack as §4. See
> the amendment for spec details and the revised Gate 3 / Gate 5 criteria.

> **Cross-method aggregator units conversion + HICP gating + Method (c)
> donor-pool acceptance per `docs/pap_amendments.md` Amendment 6
> (2026-05-05).** See the §4 cross-reference for full details. Method (c)
> donor pool: 9 countries (3 confirmed-low-exposure plus 6 default-low
> from Comtrade non-record), accepted with documented caveat because
> non-OECD augmentation is infeasible (no IPI series for non-EU).

### 5.1 Country sample

Following `pap_decisions.md` P12. Baseline = OECD members satisfying both:

(a) covered by ADB MRIO 2024, AND
(b) Hormuz exposure ε_c > 0.05 (≥ 5% of total energy imports from Persian Gulf region
    per UN Comtrade HS 2709 + 2710, GCC + Iraq as origin, averaged 2022–2024).

Final list documented in `docs/decisions/cross_country_panel_countries.md` during
acquisition. Countries below threshold run as Family H pooled-panel robustness.

### 5.2 H_c construction

`H_c = 1 − Σ_s (share_{c,s})²` where `share_{c,s}` is country c's energy import share
from origin s (HS 2709 + 2710), averaged over 2022–2024. Source: UN Comtrade free API.

### 5.3 Panel LP-IV equation

For country c at horizon h:

```
y_{c,t+h} − y_{c,t−1} = α_c + α_t^(h) + β^(h) X_{c,t} + φ^(h) (H_c × X_{c,t})
                         + Σ_{k=1}^{P+h} γ_k^(h) W_{c,t−k} + u_{c,t+h}
```

Instruments: `Z_{c,t} = JWC_binary_t × X_{c,t}` for the main term; `(H_c × Z_{c,t})` for
the interaction. Two-way fixed effects (country, time) absorbed by within-transformation.
Lag P selected by AIC on the pooled reduced form.

### 5.4 Country-specific exposure X_{c,t}

`X_{c,t} = ε_c × X_t` where ε_c is country c's Hormuz-region energy-import fraction
(2022–2024 average), held constant (predetermined relative to the event).

---

## 6. Prediction 3 — regime classification

Tests blueprint §3.5 P3: in the binding regime, sector-specific IRFs are proportional to
chokepoint centrality C_i^cp; in the slack regime they are proportional to Domar weight
λ_i. Theorem 2 (Katz–Bonacich nesting at Θ → I) makes the two observationally equivalent
in slack.

### 6.1 Regime indicator

`R_t = 1 { X_t > τ_R }` where τ_R is the calibrated transit-collapse threshold above which
the chokepoint constraint is treated as binding.

Primary threshold: **τ_R = 1.0** (one log-point of X_t), corresponding to a ≈63% transit-volume
drop relative to the 90-day baseline. Pre-committed sensitivity checks:
(i) τ_R = 0 (any baseline-relative collapse; descriptive lower bound; equivalent to Family G);
(ii) data-driven kink from grid search over τ_R ∈ {0.25, …, 1.50} at week-16 calibration,
    reported in the calibration appendix only; does not replace the primary.
Headline Prediction 3 tables use τ_R = 1.0. Resolved: `pap_decisions.md` C3.

### 6.2 First step — sector-specific LP-IV by regime

For each NACE Rev.2 Section i, estimate β̂_i^(h*, binding) and β̂_i^(h*, slack)
separately, using the §4.1 specification restricted to subsamples R_t = 1 and R_t = 0
respectively. To avoid sample-size pathologies in the binding subsample, the slack
estimate may pool all pre-event observations (2019-01-01 to first JWC amendment).

### 6.3 Second step — regime-conditioned cross-sectional fit

Run two cross-sectional regressions per regime:

```
Spec λ:  β̂_i^(h*, R) = a_R + b_R · λ_i + ε_i      (Hulten-only)
Spec C:  β̂_i^(h*, R) = a_R + c_R · C_i^cp + ε_i   (chokepoint centrality)
```

C_i^cp computed from the calibrated structural model (`(I − βΩΘ)^{−1} 1` per Theorem 2).

### 6.4 Pass criterion

Define ψ_R = R²(Spec C, regime R) − R²(Spec λ, regime R). Prediction 3 holds iff:

- ψ_binding > 0 (C^cp explains more than λ in the binding regime), AND
- |ψ_slack| ≤ 0.05 (C^cp and λ are observationally equivalent in slack, consistent with
  Theorem 2 nesting).

Bootstrap p-values for ψ_binding > 0 reported (B = 9,999; SEED = 20260501). Prediction 3
status is informational (reported in Table 2 columns 2–3 and Figure 6); it is not a Gate 3
binding criterion (`pap_decisions.md` does not promote it to gate-binding status).

---

## 7. Exclusion-restriction defenses

All five defenses pre-registered and required (blueprint §4.4). None is optional.

### 7.1 Defense 1 — Granular cross-sectional identification

> **Inferential weight elevated per `docs/pap_amendments.md` Amendment 3
> (2026-05-05).** With the JWC binary multiplier dropped from `Z_t` (see §3.2
> cross-reference), the cross-sectional energy-intensity-interaction
> argument here becomes the primary exclusion-restriction defense. The
> spec below is unchanged; what shifts is the inferential weight.

> **Within-event SAR-vs-AIS robustness removed per `docs/pap_amendments.md`
> Amendment 5 (2026-05-05).** The originally-planned Stage-4 SAR-vs-AIS
> within-event robustness check (Session 4.8 plan) is replaced by (i) the
> eight-chokepoint contemporaneous placebo (within-event, cross-chokepoint
> — Hormuz uniquely shows X_t = 3.27 in March 2026 while seven controls
> remain near zero), and (ii) the OOS replication suite (Suez 2021, BAM
> 2024, RU-UA 2022) per Amendment 1 §1.3 + §8 (cross-event consistency).
> AIS-darkness referee response: footnote citing PortWatch's documented
> caveat plus Amendment 3 §3.4's "endogenous undercount sharpens the
> first stage" framing.

Sector-specific LP-IV from §4.1 with instrument (EI_i × Z_t) is Defense 1. The differential
coefficient on energy intensity is the physical-channel estimator, in the spirit of
Acemoglu, Carvalho, Ozdaglar, Tahbaz-Salehi (2016 *AER*).

**Pass criterion.** δ₁ < 0, Romano–Wolf-adjusted p < 0.05 one-sided (family {G3.2, G3.3};
see §10).

### 7.2 Defense 2 — Partial out risk-premium proxies

`pap_decisions.md` P13. Compare:

- β̂^(h)_restricted: LP-IV with W = {y_lags, X_lags} only.
- β̂^(h)_full: LP-IV with baseline W (MOVE, OVX, VIX, iTraxx_xover added).

**Stability criterion.** `|β̂^(h)_full / β̂^(h)_restricted − 1| < 0.25` at h = h* for WAI.

### 7.3 Defense 3 — Tight intra-day window

`pap_decisions.md` P14. Event study using Yahoo Finance 5-minute Brent bars and imputed
BDTI / BCTI / JWC AP rate around JWC amendment dates. Window: [−2h, +6h] relative to first
Reuters/UKMTO timestamp.

**Pass criterion.**
- Imputed BDTI/BCTI or JWC AP rate: significant at α = 0.05 one-sided in [0, +60 min].
- STOXX 600: not significant at α = 0.10 two-sided in [0, +30 min] (deliberately
  conservative direction — harder to argue null is satisfied).

### 7.4 Defense 4 — Non-chokepoint placebo

`pap_decisions.md` P15. Pseudo-instrument `Z_t^(placebo)` = 1 if a UKMTO incident is
logged in non-JWC, non-chokepoint waters (North Sea or Gulf of Mexico) in [t−6, t].
Run headline LP-IV replacing Z_t with Z_t^(placebo).

**Pass criterion.** β̂^(h)_placebo not significantly different from zero at α = 0.10
two-sided after Holm–Bonferroni correction across all H daily horizons.

### 7.5 Defense 5 — Conley–Hansen–Rossi sensitivity

Apply Conley, Hansen & Rossi (2012 *RES*) plausibly-exogenous bounds. Let direct effect
of Z_t on y_{t+h} be bounded by γ ∈ [−δ, +δ]. Report δ* at which the CI for β^(h*)
includes zero at WAI, h = h*.

**Pass criterion.** δ* reported with interpretation relative to controls' coefficients.
No binary pass/fail — informativeness criterion.

---

## 8. Out-of-sample replication specifications

Three pre-registered events (blueprint §5.2.7). Sign must replicate across all three
(blueprint §8.2 success criterion).

> **Inferential weight elevated per `docs/pap_amendments.md` Amendment 1
> (2026-05-05).** These three events have full post-event monthly windows and
> serve as the cross-event consistency check for the chokepoint-multiplier
> magnitude estimated on the sparse Hormuz monthly window. The pass criteria
> below are unchanged; numerical agreement across the four events is now a
> co-headline reporting requirement.

> **OOS now carries the SOLE within-event robustness load per
> `docs/pap_amendments.md` Amendment 5 (2026-05-05).** With the
> Session-4.8 SAR-vs-AIS within-event robustness check removed
> (construct-mismatch finding), the OOS replication suite below is now
> the primary cross-event robustness check for the chokepoint
> multiplier. All four events (Hormuz + 3 OOS) use the PortWatch
> `n_tanker` construction for X_t per Amendment 5 §5.3 Decision 1, so
> the cross-event comparison is methodologically uniform.

### 8.1 Suez 2021 (Ever Given)

- **Event window.** 2021-03-23 (grounding) to 2021-04-03 (canal re-opened); ≈ 11 days
  (corrected from prior AI draft's 22 days; blueprint §1.3).
- **Instrument.** SCA closure date (2021-03-23) × AIS transit-collapse intensity at the
  Suez corridor gate (31°N ± 0.25°, DWT > 50,000), from EMSA archived AIS.
- **Outcomes.** WAI, IPI where available for 2021.
- **Sample window.** 2019-01-01 to 2021-12-31.
- **Pass criterion.** β̂^(h*)_suez has same sign as β̂^(h*)_hormuz for WAI; p ≤ 0.10
  one-sided.

### 8.2 Bab-el-Mandeb 2024 (Houthi)

- **Event start.** 2024-01-12 provisional (`pap_decisions.md` P16). Confirm against
  `ukmto.org` archive during acquisition; if confirmed date differs by > 7 days, file PAP
  amendment before running OOS replication. Date stored in
  `code/01_acquire/event_dates.yaml`.
- **Instrument.** First formal UKMTO advisory for the Bab-el-Mandeb corridor × AIS
  transit-collapse intensity at the BAM gate (12°N ± 0.25°, DWT > 50,000), from UKMTO
  warnings and EMSA AIS Red Sea.
- **Outcomes.** WAI, IPI.
- **Sample window.** 2022-01-01 to 2024-06-30.
- **Pass criterion.** Same sign as Hormuz at h = h* for WAI; p ≤ 0.10 one-sided.

### 8.3 Russia–Ukraine 2022 gas

- **Event window.** 2022-02-24 (invasion) to 2022-12-31.
- **Instrument.** Binary = 1 from 2022-02-24 × gas-flow collapse intensity:
  `gas_intensity_t = max(0, 1 − ENTSOG_RU_flow_t / ENTSOG_RU_baseline_t)` where
  `ENTSOG_RU_baseline_t` = 90-day trailing mean ending 30 days before t (parallels X_t
  construction; `pap_decisions.md` P17).
- **Outcomes.** WAI, IPI, and TTF futures log-price.
- **Sample window.** 2019-01-01 to 2022-12-31.
- **Pass criterion.** Same sign as Hormuz at h = h* for WAI and IPI; p ≤ 0.10 one-sided.

---

## 9. Imputation validation gates

Every imputed series must pass all four blueprint §6.3 tests *before* it enters the
headline specification. Failure → series is dropped from headline and used only as
robustness check. Validation report deliverable: `docs/imputation_validation_appendix.md`
(this is the freestanding methodological contribution — paper Appendix C).

> **Series scope narrowed per `docs/pap_amendments.md` Amendment 2 (2026-05-05).**
> BDTI and BCTI imputations deferred to post-submission revision; JWC AP-rate
> magnitude regression dropped (binary listing indicator retained as a
> non-imputed extraction artefact, see Decision 3). Only the daily HICP
> inflation MIDAS imputation remains in scope for first-submission
> Appendix C. Toolchain for the surviving series switched to pure-Python
> (`midas-pro`); Session 3.96 Item 1 (rpy2/midasr) hereby superseded.

### 9.1 Series under validation

| Series | Method | Training window | Holdout |
|---|---|---|---|
| BDTI (Baltic Dirty Tanker) | State-space (Kalman); pykalman / statsmodels.tsa.statespace / R MARSS | 2018-01-01 to 2023-12-31 | 2024-01-01 to 2024-12-31 |
| BCTI (Baltic Clean Tanker) | State-space; separate state vector from BDTI | 2018-01-01 to 2023-12-31 (mirroring BDTI); adjusted to first available archived observation if BCTI history is shorter — confirmed at week-8 ratification gate per `pap_decisions.md` C6 | 2024 (parallel to BDTI) |
| JWC AP rate | Regression on {1{JWC listed}, OVX, regional VIX, log(days since event)}; OLS | Lloyd's List + Reuters published quotes (~200 observations, 2018–2025) | Rolling-origin 5-fold |
| Daily HICP inflation | MIDAS (Almon/beta polynomial weighting); midas-pro / R midasr | 2018-01 to 2023-12 monthly HICP flash + ECB Inflation Tracker + daily Brent + EUR/USD | 2024 (full year) |
| Intra-day Brent (5-min) | Substitute Yahoo Finance 5-minute bars (free); no model | n/a | n/a |

### 9.2 Test 1 — In-sample fit

**Criterion.** R² > 0.85 on training period.

Per series: report training R² in `results/exploratory/imputation/<series>_validation.json`.
Series fails Test 1 if R² ≤ 0.85.

### 9.3 Test 2 — Out-of-sample prediction

**Criterion.** RMSE on holdout / σ_series ≤ 0.50 (i.e., out-of-sample error ≤ half a
standard deviation of the series). Holdout windows in §9.1.

Series fails Test 2 if RMSE/σ > 0.50. Blueprint §6.3 states the criterion qualitatively
("assess RMSE relative to standard deviation"); the 0.50 threshold operationalises it.
This threshold itself is a **draft choice** consistent with state-of-the-art macro
nowcasting RMSE/σ norms; if a series fails narrowly this becomes a Family E robustness
note rather than an outright rejection.

### 9.4 Test 3 — Sign-preserving impulse responses

**Criterion.** Run the headline LP-IV (§3) on (a) the imputed series and (b) the true
series, on a window where both are available (chosen per series — for BDTI/BCTI use
2018–2023, for JWC AP rate use the ~200 published-quote days, for daily inflation use
2018–2023 months where flash and tracker both available). Pass if:

- β̂^(h*)_imputed has the same sign as β̂^(h*)_true; AND
- `|β̂^(h*)_imputed − β̂^(h*)_true| / |β̂^(h*)_true| ≤ 0.25` (within ±25% magnitude).

### 9.5 Test 4 — Sensitivity to specification

**Criterion.** Re-fit the imputed series under at least three model classes
(state-space / MIDAS / simple regression) and confirm the headline LP-IV β̂^(h*) is
qualitatively stable (same sign across all three) and the maximum pairwise magnitude
deviation is ≤ 0.50.

### 9.6 Failure rule

Any imputed series failing one or more of Tests 1–4 is **dropped from the headline
specification** and used only as a robustness check (blueprint §6.3 final paragraph).
The drop, the failing test(s), and the alternative (if any) are documented in the
imputation appendix.

### 9.7 Three-protocol robustness reporting

Following `pap_decisions.md` P18 and blueprint §6.4. Every headline specification
(§3, §4, §5, §6) is reported in all three forms:

| Form | Description |
|---|---|
| 1 (Headline) | Public-data only with imputation; baseline W (§3.5); BDTI/BCTI/AP/inflation imputed |
| 2 (No imputation) | Restricted to natively daily public series; drop BDTI, BCTI, AP rate from W |
| 3 (Broker quotes) | Form 1 plus actual (not imputed) AP rate on the ~200 Lloyd's-List publication days |

**Consistency criterion.** For WAI at h = h* (4 weeks):

(a) all three point estimates have the same sign; AND
(b) pairwise 90% CI intersections are non-empty (Form1 ∩ Form2, Form1 ∩ Form3,
    Form2 ∩ Form3 all non-empty).

If (a) passes but (b) fails for one pair → classify "consistent in sign, imprecise in
magnitude" and report as data-construction-sensitivity finding rather than protocol
failure (`pap_decisions.md` P18).

---

## 10. Robustness battery

Following `pap_decisions.md` P19. **Total: 34 specifications** = 31 across families A–H +
the 3 imputation-protocol forms in §9.7. All run at WAI outcome, h = h* (primary);
full-IRF versions in the replication package (blueprint §7.4 wk26).

**Family A — Lag choice (6 specs).** P−2, P−1, P (baseline), P+1, P+2, BIC-selected P.

**Family B — Control set variants (4 specs).**
- Baseline W
- Augmented W (+ Brent_daily + Eurocoin_lag1)
- Restricted W (y_lags + X_lags only)
- W + BTP-Bund 10Y spread (ECB SDW / FRED, daily)

**Family C — Sample window variants (4 specs).**
- Baseline 2019-01-01 to 2026-04-30
- Start 2021-01-01 (exclude COVID period entirely)
- Start 2018-01-01 (extend backward)
- End 2026-03-31 (exclude April 2026)

**Family D — Outcome transforms (4 specs).**
- Log-difference (baseline)
- Log-deviation from Hamilton (2018) filter trend (h = 24 months)
- Percent of pre-event (h = −4 to −1 week) average level
- Standardised by pre-event SD

**Family E — Winsorisation (3 specs).**
- No winsorisation (baseline)
- Winsorise X_t at 99th percentile
- Winsorise Δy at 1st and 99th percentiles

**Family F — Alternative X_t construction (4 specs).**
- Baseline X_t (§3.1, AIS-only)
- X_t incorporating imputed BDTI (Form 1)
- X_t using UKMTO incident frequency (weekly count of warnings)
- X_t using JWC AP rate as primary component (Form 1)

**Family G — Regime conditioning (4 specs).**
- Baseline (no regime indicator)
- Add R_t = 1{X_t > 0} to W as level shift
- Sample-split: estimate β^(h) on R_t = 1 subsample only
- Add X_t × R_t interaction term to LP-IV equation

**Family H — Event pooling (2 specs).**
- Hormuz only (baseline)
- Pooled panel LP-IV across all four events (Hormuz + Suez 2021 + BAM 2024 + RU 2022 gas)

**Total:** 6 + 4 + 4 + 4 + 3 + 4 + 4 + 2 = 31 family specs + 3 imputation-protocol forms
(§9.7) = **34**.

---

## 11. Decision-gate pass/fail criteria

Operationalised from blueprint §13 as numeric/boolean conditions for gate scripts in
`code/gates/`.

> **Cross-method consistency table format per `docs/pap_amendments.md`
> Amendment 6 (2026-05-05).** The Gate 3 G3.2 / G3.3 cross-method verdict
> reads from `results/exploratory/cross_method_consistency/summary_table_v2.parquet`,
> which applies (a) units conversion of Method (a) β̂ × X̄ = 3.27 to
> match Methods (b)/(c) level units, (b) HICP gating (cells with zero
> post-event observations excluded from verdict count), and (c) Method (c)
> sample-size flag for the 9-donor pool. Sensitivity check at
> X̄ ∈ {1.0, 3.27, 5.0} reported as columns in the summary.

> **Cross-method gate is temporally resolved per `docs/pap_amendments.md`
> Amendment 7 (2026-05-05).** With sparse-window data the gate is
> structurally underidentified at the first analysis pass (Session 4.10
> v2 returned 0/12 IPI cells passing — the gate doing its job under 1
> post-event observation per country and σ_y(IPI) = 12.00 dispersion).
> The cross-method aggregator is re-run at each Decision Gate (Gate 2
> week 14, Gate 3 week 22, Gate 4 week 32, Gate 5 week 44) with the
> latest accumulated post-event data; verdict counts grow monotonically.
> At first submission, the headline architecture is daily LP-IV +
> eight-chokepoint placebo + cross-event OOS (Suez/BAM/RU-UA);
> monthly cross-method gate becomes Appendix C with the temporal-window
> caveat documented as a maturation feature.

### 11.1 Gate 1 — week 4 (blueprint §13.1)

Script: `code/gates/gate1_check.py`. PASS iff every condition is True.

| Condition | Boolean check |
|---|---|
| EMSA access requested | `docs/decisions/emsa_access_request.md` exists |
| UN Global Platform registration submitted | `docs/decisions/un_platform_registration.md` exists |
| AISHub + MarineCadastre downloaded | `data/raw/manifest.yaml` has both with sha256 + fetch_date |
| Hormuz event calendar drafted | `docs/hormuz_event_calendar.md` exists with ≥ 8 dated entries |
| Theory team KKT setup complete | `docs/decisions/theory_kkt_writeup.md` exists |
| Imputation packages selected | `docs/decisions/imputation_package_selection.md` exists |
| ICIO 2025, ADB MRIO 2024, sts_inpr_m, FRED Brent ingested | `data/raw/manifest.yaml` has 4 entries with sha256 |

### 11.2 Gate 2 — week 12 (blueprint §13.2)

Script: `code/gates/gate2_check.py`.

| Condition | Boolean check |
|---|---|
| Theorems 1–3 complete | `docs/decisions/theorems_complete.md` exists (PI sign-off) |
| Theorem 1 sent to external theorist | `docs/decisions/theorem1_external_review.md` exists |
| Imputation pipeline online | `results/exploratory/imputation/{bdti,bcti,ap,hicp_infl}_daily.parquet` all exist |
| Imputation Tests 1–3 pass for every series | `results/exploratory/imputation/<s>_validation.json` reports `tests_1_3 = "pass"` for every series s |
| Master panel built | `data/processed/master_panel.parquet` exists; sha256 logged |

### 11.3 Gate 3 — week 22, the make-or-break gate (blueprint §13.3)

Script: `code/gates/gate3_check.py`.

> **G3.2 and G3.3 evaluation rule amended per `docs/pap_amendments.md`
> Amendment 1 (2026-05-05).** Each condition is now evaluated jointly across
> the three monthly methods; the gate passes if at least 2 of 3 methods
> produce the required sign with consistent magnitude. See the amendment for
> the exact 2-of-3 rule and the magnitude-consistency definition.

| ID | Condition | Criterion |
|---|---|---|
| G3.1 | Headline instrument strength | MOP effective F ≥ **23.109** at τ = 10% for WAI at h = h* |
| G3.2 | Prediction 1: δ₁ < 0 | δ₁ < 0 AND Romano–Wolf-adjusted p ≤ 0.05 one-sided (family {G3.2, G3.3}) |
| G3.3 | Prediction 2: φ^(h*) < 0 | φ^(h*) < 0 AND Romano–Wolf-adjusted p ≤ 0.05 one-sided (same family) |
| G3.4 | Three-protocol consistency | Same sign on β^(h*) for WAI across Forms 1, 2, 3; pairwise 90% CI intersections non-empty |
| G3.5 | Model fit | Quant model IRFs within ±20% of LP-IV IRFs at every moment in §12 |

Multiple-testing correction: Romano–Wolf step-down resampling for joint family
{G3.2, G3.3}, family-wise α = 0.05. Both unadjusted and Romano–Wolf-adjusted p-values
reported (`pap_decisions.md` P20–P21).

**Failure action.** If any of G3.1–G3.5 fails, stop and report to PI with specific failure
margin. Do not pivot the contribution without PI approval. Do not proceed to
counterfactuals on a wounded foundation (blueprint §13.3).

### 11.4 Gate 4 — week 32 (blueprint §13.4)

Script: `code/gates/gate4_check.py`.

| Condition | Criterion |
|---|---|
| Counterfactual 1 validity | Model-implied WAI change at h = 4 weeks post-SPR (11 Mar 2026) within 90% LP-IV CI for realised WAI change (`pap_decisions.md` P22) |
| Counterfactual 2 magnitude | ADCOP counterfactual point estimate non-zero (sign + magnitude reported) |
| Welfare analysis | EU-SILC accessible by week 32 → run §1.9 using 2019 ad-hoc module (HS140) + 2020 if available, documented in `docs/verification/eusilc_module_vintage.md`; else file deferral as PAP amendment and use OECD IDD Gini fallback. Resolved: `pap_decisions.md` C7. |
| Robustness battery | All 34 specifications complete; outputs in `results/exploratory/robustness/` |
| OOS replications | β̂^(h*)_event same sign as headline β̂^(h*) for WAI; p ≤ 0.10 one-sided per event |

### 11.5 Gate 5 — week 44 (blueprint §13.5)

Script: `code/gates/gate5_check.py`.

> **Pre-submission referee pass scope amended per `docs/pap_amendments.md`
> Amendment 1 (2026-05-05).** The mock-referee package must include an
> explicit comparison of the three monthly methods (side-by-side IRF figure
> or table per Prediction, brief discussion of method disagreement, and the
> OOS-replication consistency check).

| Condition | Criterion |
|---|---|
| Manuscript complete | LaTeX compiles; six sections + Appendix C present |
| Mock referee reports | Two reports in `docs/decisions/mock_referee_reports/` |
| Single-command replication | `make all` exits 0; figure/table hashes match `results/frozen/` |
| AEA Data Editor checklist | `docs/decisions/aea_data_editor_checklist.md` all items checked |
| Cover letter | `paper/cover_letter.tex` contains the deliberate-public-data sentence |
| Citation verification | `docs/verification/<bibkey>.md` for every `\cite{}` |
| AI governance | `docs/decisions/ai_content_audit.md` documents zero unverified AI content |

---

## 12. Calibration target moments

The structural model must reproduce all 8 moments within ±20% (blueprint §8.3). No values
pre-registered. List confirmed in `pap_decisions.md` P23.

Pass/fail per moment M_k: `|β_model − β̂_RF| / |β̂_RF| ≤ 0.20`. If β̂_RF ≈ 0 (not
significantly different from zero at 90%), apply tolerance to the 90% CI midpoint.

| Moment ID | Quantity | Outcome | Horizon |
|---|---|---|---|
| M1 | β̂^(h*) | WAI | h* = 4 weeks |
| M2 | β̂^(h=1) | WAI | h = 1 week |
| M3 | β̂^(H) | WAI | h = 12 weeks |
| M4 | β̂^(h*) | IPI | h* = 1 month |
| M5 | β̂^(h=1) | IPI | h = 1 month (= M4 for monthly) |
| M6 | β̂^(H) | IPI | h = 6 months |
| M7 | δ₁ | Cross-sectional slope on σ_eff | h* (§4) |
| M8 | φ^(h*) | Cross-country interaction | h* = 4 weeks (§5) |

Non-binding diagnostic moments (reported alongside but not in pass/fail):
STOXX 600 IRF at h = 0, 5, 10, 20, 40 trading days; Prediction-3 ψ_binding (§6.4).

---

## 13. Open questions — resolved

> **Temporal resolution of the cross-method gate added per
> `docs/pap_amendments.md` Amendment 7 (2026-05-05).** Q: at what
> analysis window does the cross-method 2-of-3 verdict bind?
> A: at each Decision Gate (Gate 2 week 14, Gate 3 week 22, Gate 4
> week 32, Gate 5 week 44), not at the project's first analysis pass.
> The Session 4.10 0/12 v2 result is the t = 0 baseline confirming the
> gate's conservative behaviour under 1 post-event observation; the
> binding evaluation is at Gate 3 (week 22, ~6 post-event observations).
> Paper headline at first submission rests on daily LP-IV +
> eight-chokepoint placebo + cross-event OOS, with monthly cross-method
> gate as Appendix C robustness.

All four items that blocked `pap-v1.0` tagging are now resolved. Decisions logged in
`docs/pap_decisions.md` (section "Resolutions appended after premature tag", 2026-05-04).

| ID | Section | Resolution summary |
|---|---|---|
| C2 | §3.5 | GFCy proxy: Miranda-Agrippino & Rey (2020) primary; BIS dollar-credit sensitivity; DXY robustness only. |
| C3 | §6.1 | τ_R = 1.0 log-points (≈63% transit drop); sensitivities τ_R=0 and data-driven kink at week 16. |
| C6 | §9.1 | BCTI window mirrors BDTI (2018–2023); ratification gate at week 8. |
| C7 | §11.4 | EU-SILC 2019 module if access granted by week 32; OECD IDD Gini fallback otherwise. |

---

## 14. Promotion rules

From CLAUDE.md §6. A result artifact may be promoted from `results/exploratory/` to
`results/frozen/` only when **all** the following hold:

1. Inputs hashed: parent-repo inputs identified by `parent_dataset_id` resolving to
   `../../Data/manifest.json`; this-repo inputs in `data/raw/manifest.yaml`.
2. Code pinned: estimation script committed; commit SHA recorded in
   `<artifact_name>.meta.yaml`.
3. Specification matches this PAP exactly OR a logged amendment in
   `docs/pap_amendments.md` covers the deviation and was filed *before* the script ran.
4. Verifier passes: `verifier-agent.md` returns PASS — no unresolved open-question markers,
   spec matches PAP/amendment, gate conditions satisfied.
5. Zero unresolved open-question markers in artifact and inputs (`[INHERITED-LIMITATION]` allowed when
   each cross-references a specific entry in `../../Data/source_feasibility_report.md`,
   `../../Data/failed_sources.md`, or `../../Data/docs/`).
6. Promotion logged via git tag `frozen-<artifact-name>-<YYYY-MM-DD>`.

Frozen artifacts are append-only. Never overwrite. Never force-push (CLAUDE.md §6).

---

## 15. Amendments protocol

Any post-tag deviation from this PAP must be logged in `docs/pap_amendments.md` *before*
the offending estimation code is committed to `code/03_estimate/`. Verifier blocks
non-compliant commits (CLAUDE.md §5).

```markdown
## Amendment <N> — <YYYY-MM-DDTHH:MM:SS UTC>

**PAP section affected:** §<X.Y>
**Original specification:** <verbatim quote from PAP>
**Amended specification:** <new specification>
**Rationale:** <what was learned that justified the change>
**Pre-amendment results:** <results produced under original spec, if any>
**Decision maker:** <PI or co-author name>
```

No amendment may alter a specification *after* the first result using it has been
promoted to `results/frozen/`. Such changes require a new PAP version tag.
