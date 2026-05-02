# Pre-Analysis Plan — Binding Bottlenecks

**Document status:** FROZEN at tag `pap-v1.0` (2026-05-02). All design decisions recorded
in `docs/pap_decisions.md`. Any post-tag deviation in estimation code must be logged in
`docs/pap_amendments.md` before the offending commit is merged. The verifier blocks commits
to `code/03_estimate/` that diverge from this file without a matching amendment entry
(CLAUDE.md §5).

**Tagging rule:** Once tagged `pap-v1.0`, this file is append-only. Never overwrite.

**Global RNG seed:** `SEED = 20260501` (CLAUDE.md §9).

---

## 1. Primary Estimands

Every estimand listed here has a pre-registered identification strategy and a target output
location. No estimand may be added post-tag without a PAP amendment.

### 1.1 LP-IV impulse-response coefficients β^(h)

- **Quantity:** The causal effect of a unit increase in the chokepoint-pressure index X_t on
  macro outcome y at horizon h, identified by LP-IV using instrument Z_t.
- **Formal object:** β^(h) from equation (LP-IV) in §2.3 below, for each outcome variable in
  §2.2 and each h in the horizon grid in §2.5.
- **Identification:** Z_t shifts X_t (first stage) while satisfying the exclusion restriction
  defended in §5 (blueprint §4.4).
- **Target output:** Table 1 (headline macro IRFs); Figure 1 (IRF plots at each horizon).
  (blueprint §2.3, §4.2)

### 1.2 Cross-sectional coefficient δ₁ on σ_eff (Prediction 1)

- **Quantity:** The slope in the cross-sectional regression of sector-specific LP-IV response
  magnitudes β̂^(h*)_i on the sector effective elasticity σ_{eff,i}.
- **Sign hypothesis:** δ₁ < 0 (sectors with lower σ_eff exhibit larger amplification).
- **Identification:** Cross-sectional variation in σ_{eff,i} across sectors within the same
  event window (blueprint §3.5).
- **Target output:** Table 2, column (1); Figure 2. (blueprint §3.5, §4.2)

### 1.3 Cross-country interaction coefficient φ^(h) (Prediction 2)

- **Quantity:** The coefficient on the interaction term (H_c_c × X_{c,t}) in the
  cross-country panel LP-IV, at each horizon h.
- **Sign hypothesis:** φ^(h) < 0 (more diversified energy baskets → smaller amplification).
- **Identification:** Cross-country variation in H_c_c (energy import basket
  Herfindahl-complement), interacted with the Hormuz instrument (blueprint §3.5).
- **Target output:** Table 3; Figure 3. (blueprint §3.5, §4.3)

### 1.4 Chokepoint multiplier (structural)

- **Quantity:** The ratio of the binding-regime welfare response to the Hulten first-order
  approximation alone, computed from the calibrated structural model in §5 of the paper.
- **Identification:** Calibrated structural model (Theorems 1–3; blueprint §3) validated
  against LP-IV IRFs per the moment list in §9.
- **Target output:** Introduction headline number; Table 5.
- **Note:** No calibration value is pre-registered. The value is a calibration output from
  Team 3; it must reproduce the target moments in §9 within ±20% (blueprint §8.3).

### 1.5 Calibration validation criterion

- **Quantity:** Maximum percentage deviation between model-implied IRFs and reduced-form
  LP-IV IRFs across the 8 moments in §9.
- **Pass threshold:** ≤ 20% at every targeted moment (blueprint §8.3).
- **Target output:** Appendix C; Table C.1.

### 1.6 SPR/IEA release counterfactual

- **Quantity:** Model-implied WAI change at h = 4 weeks after the 11 March 2026 SPR/IEA
  release (Ē expansion with 1.43 mbpd cap) versus the realised WAI change.
- **Validation criterion:** Model-implied WAI change falls within the 90% LP-IV confidence
  interval for the realised WAI change at h = 4 weeks (pap_decisions.md P22).
- **Target output:** Figure 4; Table 4, panel B.

### 1.7 ADCOP topological-rewiring counterfactual

- **Quantity:** The welfare change from the ADCOP pipeline rewiring, computed from the
  calibrated structural model (blueprint §7.4 week 30).
- **Target output:** Table 4, panel C.

### 1.8 Heterogeneous EV across income deciles

- **Quantity:** Equivalent variation (EV) from the Hormuz shock, per income decile using
  EU-SILC + WID + ECB CES (blueprint §2.3, §7.4 week 32).
- **Target output:** Figure 5; Table 6.
- **Contingency:** EU-SILC access delayed → defer to revision per blueprint §5.2.6; log
  deferral as PAP amendment.

---

## 2. Headline LP-IV Specification

### 2.1 AIS transit-collapse index (X_t) construction

**Step 1 — Raw AIS corridor count:**
`AIS_raw_t` = daily count of vessel transits through the Hormuz corridor gate (26°35′N
± 0.25°) with DWT > 50,000, triangulated from EMSA SafeSeaNet, AISHub, and MarineCadastre;
Kalman-smoothed for satellite-coverage gaps per blueprint §5.2.1 and Cervera et al. (2011),
Iphar et al. (2020).

**Step 2 — Rolling baseline:**
`AIS_baseline_t` = 90-day trailing mean of `AIS_raw` computed on [t−119, t−30] (30-day
gap to avoid look-ahead leakage into the 90-day window).

**Step 3 — Chokepoint-pressure index:**
`X_t = max(0, log(AIS_baseline_t / (AIS_raw_t + 0.5)))`

Interpretation: X_t = 0 when transit is at or above baseline (slack); X_t > 0 when transit
collapses below baseline (binding pressure), in log-points. The +0.5 offset prevents log(0)
on near-zero traffic days; it is negligible on typical high-transit days.
Decision rationale: pap_decisions.md P1.

### 2.2 Instrument (Z_t)

**JWC binary:**
`JWC_binary_t` = 1 if any JWLA circular was issued or amended in [t−6, t] (7-day look-back
window) adding or expanding a Listed Area covering the Hormuz Strait or Persian Gulf,
0 otherwise. Source: lmalloyds.com public circulars; event panel JWLA-029 through JWLA-040
(blueprint §5.2.1).

**Instrument:**
`Z_t = JWC_binary_t × X_t`

Z_t > 0 only when (a) a JWC geopolitical trigger occurred AND (b) transit physically
collapsed. Structure: Bartik-style IV where JWC_binary_t is the exogenous shock and X_t
serves as the exposure weight. The paper explicitly states in §3 that the aggregate IV
identifies a bundle of channels; Defense 1 (§5.1) isolates the physical channel via
granular cross-sectional identification (blueprint §4.4; pap_decisions.md P2).

### 2.3 LP-IV equation

At each horizon h = 0, 1, ..., H, estimate by 2SLS:

```
y_{t+h} − y_{t−1} = α^(h) + β^(h) X_t + Σ_{k=1}^{P+h} γ_k^(h) W_{t−k} + u_{t+h}
```

First stage: `X_t = a^(h) + c^(h) Z_t + Σ_{k=1}^{P+h} d_k^(h) W_{t−k} + ε_{t+h}`

- **Lag augmentation:** The control lag sum runs k = 1 to k = P+h (augmented by h extra
  lags beyond the AIC-selected P), per Montiel Olea & Plagborg-Møller (2021 Econometrica),
  providing asymptotic validity uniformly over stationary and persistent DGPs (blueprint §4.2).
- **Outcome transform:** y_{t+h} is in log-level, so y_{t+h} − y_{t−1} is the log-change
  from t−1 to t+h in percentage points (× 100 for reporting).
- **Implementation:** Python `pyfixest`; R `localprojections` as cross-check.

### 2.4 Outcome variables

**Headline Table 1:**

| Label | Series | Frequency | Transform |
|-------|--------|-----------|-----------|
| WAI | Bundesbank Weekly Activity Index | Weekly | 100 × (log WAI_{t+h} − log WAI_{t−1}) |
| IPI | Eurostat IPI sts_inpr_m (all industry excl. construction) | Monthly | 100 × (log IPI_{t+h} − log IPI_{t−1}) |
| STOXX600 | STOXX 600 equity index | Daily | 100 × (log P_{t+h} − log P_{t−1}) |

**Appendix Table A.1:**

| Label | Series | Frequency | Transform |
|-------|--------|-----------|-----------|
| Eurocoin | CEPR/Banca d'Italia €-coin | Monthly | Level difference (index points) |

iTraxx Crossover and imputed daily inflation (HICP_infl) remain controls in W, not outcomes.
Decision rationale: pap_decisions.md P3.

### 2.5 Horizon grid and pre-specified h*

| Outcome frequency | Horizon grid | Unit | H | Pre-specified h* |
|-------------------|-------------|------|---|-----------------|
| Daily (STOXX600) | h = 0, 1, ..., 40 | Trading days | 40 | h* = 28 |
| Weekly (WAI) | h = 0, 1, ..., 12 | Weeks | 12 | h* = 4 |
| Monthly (IPI, Eurocoin) | h = 0, 1, ..., 6 | Months | 6 | h* = 1 |

h* is used as the pre-specified horizon for: (a) the cross-sectional Prediction 1 dependent
variable β̂_i^(h*); (b) the cross-country Prediction 2 point φ^(h*); (c) the Gate 3 pass
criteria. h* ≈ 4 calendar weeks for all frequencies.
Decision rationale: pap_decisions.md P4.

### 2.6 Lag length P

- **Selection rule:** AIC on the reduced-form OLS regression of (y_{t+h} − y_{t−1}) on Z_t
  and W_{t−k} controls, before IV. P selected once per (outcome, frequency) pair and held
  fixed across all horizons h for that outcome. AIC = n·log(RSS/n) + 2k.
- **Candidate sets:**
  - Daily (STOXX600): P ∈ {1, 2, ..., 21}
  - Weekly (WAI): P ∈ {1, 2, ..., 8}
  - Monthly (IPI, Eurocoin): P ∈ {1, 2, ..., 6}
- Decision rationale: pap_decisions.md P5.

### 2.7 Control set W_{t−k}

Baseline control set W (applied at the matched frequency of the outcome variable):

| Variable | Description | Source |
|----------|-------------|--------|
| `y_lags` | Lags of outcome variable | Same as outcome |
| `X_lags` | Lags of X_t | AIS (§2.1) |
| `MOVE` | Merrill Lynch MOVE bond-volatility index | FRED / TYVIX / CBOE |
| `OVX` | CBOE Crude Oil Volatility Index | cboe.com |
| `VIX` | CBOE Volatility Index | FRED (VIXCLS) |
| `iTraxx_xover` | iTraxx Crossover credit spread | Markit/IHS (free with registration) |
| `COVID_t` | Indicator = 1 for 2020-03-15 to 2020-06-30 | Constructed |

Sovereign CDS is dropped from baseline; iTraxx Crossover serves as the credit-risk proxy
(pap_decisions.md P6). iTraxx Crossover is already enumerated in blueprint §5.2.2 Block B.

Augmented W (used in Family B robustness): baseline + `Brent_daily` (FRED DCOILBRENTEU) +
`Eurocoin_lag1` (lagged monthly €-coin). Decision: augmented W is robustness-only, not
baseline (pap_decisions.md P6).

At weekly and monthly frequencies: daily controls are aggregated to the outcome frequency
using the period-end observation (Friday close for weekly; month-end for monthly).

### 2.8 Sample period

- **Estimation sample:** 2019-01-01 to 2026-04-30 (inclusive).
- **COVID treatment (baseline):** Include `COVID_t` indicator in W (§2.7) for 2020-03-15
  to 2020-06-30. Not interacted with other regressors.
- **Robustness (Family C):** Exclude 2020-03-15 to 2020-06-30 from estimation sample.
- Decision rationale: pap_decisions.md P7.

### 2.9 Inference

- **Framework:** Lag-augmented LP per Montiel Olea & Plagborg-Møller (2021 Econometrica),
  asymptotically valid uniformly over stationary and persistent DGPs (blueprint §4.2).
- **Standard errors:** Eicker–Huber–White (EHW) heteroskedasticity-robust. The lag
  augmentation (P+h total lags) addresses serial correlation; no additional HAC correction
  in baseline.
- **Confidence intervals:** 95% (two-sided) for all reported coefficients.
- **Implementation:** Python `pyfixest` ≥ 0.20 or R `localprojections` ≥ 0.5; version
  pinned in `environment.yml`.

### 2.10 Weak-IV diagnostics (blueprint §4.3)

Applied to every LP-IV regression at every (outcome, horizon) cell:

1. **MOP F-stat at τ = 10%:** Report Montiel Olea–Pflueger (2013 JBES) effective
   F-statistic. Critical value: **23.109** (τ = 10% worst-case bias, α = 5%).
2. **MOP F-stat at τ = 5%:** Critical value: **37.418**.
3. **Weak-IV fallback:** When F < 23.109 at τ = 10% for any (outcome, horizon) cell,
   replace 2SLS estimates with Anderson–Rubin robust confidence intervals for that cell.
4. **Table annotation:** Each cell annotated with F-stat value; footnote distinguishes
   2SLS cells (F ≥ 23.109) from AR-CI cells (F < 23.109).

---

## 3. Prediction 1 — Cross-Sectional Heterogeneity Specification

Tests blueprint §3.5 Prediction 1: δ₁ < 0.

### 3.1 First step: sector-specific LP-IV

For each sector i, estimate by 2SLS using the energy-intensity interaction instrument:

```
y_{i,t+h*} − y_{i,t−1} = α_i^(h*) + β_i^(h*) · (EI_i × X_t) + Σ_{k=1}^{P+h*} γ_{i,k} W_{t−k} + u_{i,t+h*}
```

where `EI_i` = energy intensity of sector i (Eurostat nrg_ind_ei; normalised to [0,1]
across sectors). Instrument: `Z_{i,t} = JWC_binary_t × (EI_i × X_t)`.

Outcome `y_{i,t}`: Eurostat IPI sts_inpr_m at NACE Rev.2 Section level, monthly frequency.
Transform: 100 × (log IPI_{i,t+h*} − log IPI_{i,t−1}). h* = 1 month (monthly IPI).
Decision rationale: pap_decisions.md P8.

Lag P for each sector selected by AIC using candidate set P ∈ {1,...,6} (monthly outcomes).

### 3.2 Second step: cross-sectional OLS

Having obtained β̂_i^(h*) for each sector i, estimate by OLS:

```
β̂_i^(h*) = δ_0 + δ_1 · σ_{eff,i} + δ_2 · λ_i + ε_i
```

where `λ_i` = Domar weight (P_i Y_i / GDP from OECD ICIO 2025), included to partial
out the mechanical Hulten-approximation component. `δ₁` is the estimand.

Standard errors: EHW heteroskedasticity-robust. Wild bootstrap p-values reported alongside
EHW SEs as supplementary diagnostic (bootstrap draws = 9,999; SEED = 20260501).

Single pre-specified horizon h* = 1 month (not cumulative average).
Decision rationale: pap_decisions.md P9.

### 3.3 σ_eff,i construction

Source hierarchy (pap_decisions.md P10):
1. **Primary:** Atalay (2017 AEJ:Macro) published replication elasticities, mapped to NACE
   Rev.2 sections via `code/01_acquire/elasticity_crosswalk.csv`.
2. **Secondary:** Hassler–Krusell–Olovsson (2021 JPE) calibration values for sectors absent
   from Atalay.
3. **Tertiary:** Engineering HHI proxy = input concentration index from OECD ICIO 2025
   (computed as Herfindahl of sector i's input shares across supplying sectors).

No blending: first available source in hierarchy determines σ_{eff,i} for that sector.
Robustness Family F (§7.2) uses engineering proxy as primary.

Atalay (2017) and HKO (2021) replication packages obtained from AEA and JPE archives;
concordance constructed using BEA–ISIC Rev.4 correspondence table (pap_decisions.md V1).

### 3.4 Sector crosswalk

NACE Rev.2 Sections (letter codes) mapped to ICIO 2025 industries via OECD's ISIC Rev.4
correspondence (NACE Rev.2 ≡ ISIC Rev.4 at 2-digit level). Documented in
`code/01_acquire/nace_icio_crosswalk.csv`. Sectors with no ICIO equivalent excluded from
cross-sectional regression; excluded sectors listed in Table 2 footnote.
Decision rationale: pap_decisions.md P11.

---

## 4. Prediction 2 — Cross-Country Panel Specification

Tests blueprint §3.5 Prediction 2: φ^(h) < 0.

### 4.1 Country sample

All OECD countries (38 members) satisfying both conditions:
(a) Covered by ADB MRIO 2024, AND
(b) Hormuz exposure ε_c > 0.05 (≥ 5% of total energy imports from Persian Gulf region
    per UN Comtrade HS 2709+2710, GCC + Iraq as origin, averaged 2022–2024).

Final country list documented in `docs/decisions/cross_country_panel_countries.md` during
data acquisition. Excluded countries (exposure < 5%) run in appendix robustness panel.
Decision rationale: pap_decisions.md P12.

### 4.2 H_c construction

`H_c_c` = 1 − Σ_s (share_{c,s})²

where `share_{c,s}` = country c's energy import share from origin country s (HS 2709+2710),
averaged over 2022–2024 (or last 3 available years). Source: UN Comtrade free API
(blueprint §5.2.5). Higher H_c_c → more diversified basket.

### 4.3 Panel LP-IV equation

For country c at horizon h:

```
y_{c,t+h} − y_{c,t−1} = α_c + α_t^(h) + β^(h) X_{c,t} + φ^(h) · (H_c_c × X_{c,t})
                         + Σ_{k=1}^{P+h} γ_k^(h) W_{c,t−k} + u_{c,t+h}
```

Instruments: Z_{c,t} = JWC_binary_t × X_{c,t} for main term; (H_c_c × Z_{c,t}) for
interaction term. Fixed effects absorbed by within-transformation. Lag P selected by AIC
on the pooled reduced form.

### 4.4 Country-specific exposure X_{c,t}

`X_{c,t} = ε_c × X_t`

where ε_c = country c's Hormuz exposure (fraction of energy imports from Persian Gulf
region, computed at §4.2), and X_t is the global Hormuz transit-collapse index (§2.1).
ε_c is held constant at its 2022–2024 average (predetermined relative to the event).

---

## 5. Exclusion-Restriction Defenses

All five defenses pre-registered and required (blueprint §4.4). None is optional.

### 5.1 Defense 1 — Granular cross-sectional identification

**Specification:** The sector-specific LP-IV (§3.1) with instrument (EI_i × Z_t) constitutes
Defense 1. The differential coefficient on energy intensity is the physical-channel estimator.

**Pass criterion:** δ₁ < 0, Romano-Wolf adjusted p < 0.05 (one-sided, family {G3.2, G3.3}).

### 5.2 Defense 2 — Partial out risk-premium proxies

**Specification:** Augmented headline LP-IV with W extended to full baseline (MOVE, OVX,
VIX, iTraxx_xover all included). Compare β^(h)_restricted (W = y_lags, X_lags only) vs.
β^(h)_full (baseline W). Stability criterion: |β^(h)_full / β^(h)_restricted − 1| < 0.25
at h = h* for WAI (pap_decisions.md P13).

**Pass criterion:** Ratio within 25% at h = h*.

### 5.3 Defense 3 — Tight intra-day window

**Specification:** Event study using Yahoo Finance 5-minute Brent bars and imputed BDTI/BCTI
around JWC amendment dates. Window: [−2h, +6h] relative to first Reuters/UKMTO timestamp.

**Pass criterion:** Imputed BDTI/BCTI or JWC AP rate: statistically significant at α = 0.05
(one-sided) in [0, +60 min]. STOXX 600: not significant at α = 0.10 (two-sided) in [0, +30
min] (pap_decisions.md P14).

### 5.4 Defense 4 — Non-chokepoint placebo

**Specification:** Pseudo-instrument Z_t^(placebo) = 1 if UKMTO incident logged in non-JWC,
non-chokepoint waters (North Sea or Gulf of Mexico) in [t−6, t], 0 otherwise. Run headline
LP-IV replacing Z_t with Z_t^(placebo).

**Pass criterion:** β^(h)_placebo not significantly different from zero at α = 0.10 (two-sided)
after Holm–Bonferroni correction across all H daily horizons (pap_decisions.md P15).

### 5.5 Defense 5 — Conley–Hansen–Rossi sensitivity

**Specification:** Apply Conley, Hansen & Rossi (2012 RES) plausibly-exogenous bounds.
Let direct effect of Z_t on y_{t+h} be bounded by γ ∈ [−δ, +δ]. Report the δ* at which
the confidence interval for β^(h*) includes zero at WAI, h = h*.

**Pass criterion:** δ* reported with interpretation relative to controls' coefficients.
No binary pass/fail; this is an informativeness criterion.

---

## 6. Out-of-Sample Replication Specifications

Three pre-registered events (blueprint §5.2.7). Sign must replicate across all three
events (blueprint §8.2 success criterion).

### 6.1 Suez 2021 (Ever Given)

- **Event window:** 2021-03-23 (grounding) to 2021-04-03 (canal re-opened); total ≈ 11 days.
  (Corrected from prior AI draft's claimed 22 days; blueprint §1.3.)
- **Instrument:** SCA closure date (2021-03-23) × AIS transit-collapse intensity at Suez
  corridor gate (31°N ± 0.25°, DWT > 50,000), from EMSA archived AIS.
- **Outcomes:** WAI and IPI where available for 2021.
- **Sample window:** 2019-01-01 to 2021-12-31.
- **Pass criterion:** β̂^(h*)_suez has same sign as β̂^(h*)_hormuz for WAI; p ≤ 0.10
  one-sided.

### 6.2 Bab-el-Mandeb 2024 (Houthi)

- **Event window:** Start date: 2024-01-12 (provisional; confirm from ukmto.org archive
  during data acquisition; if confirmed date differs by > 7 days, file PAP amendment).
  Event date stored in `code/01_acquire/event_dates.yaml`.
- **Instrument:** First formal UKMTO advisory for Bab-el-Mandeb corridor × AIS transit-
  collapse intensity at BAM gate (12°N ± 0.25°, DWT > 50,000), from UKMTO warnings and
  EMSA AIS Red Sea.
- **Outcomes:** WAI and IPI.
- **Sample window:** 2022-01-01 to 2024-06-30.
- **Pass criterion:** Same sign as Hormuz at h = h* for WAI; p ≤ 0.10 one-sided.
- Decision rationale: pap_decisions.md P16.

### 6.3 Russia–Ukraine 2022 gas

- **Event window:** 2022-02-24 (invasion date) to 2022-12-31.
- **Instrument:** Binary = 1 from 2022-02-24 × gas-flow collapse intensity:
  `gas_intensity_t = max(0, 1 − ENTSOG_RU_flow_t / ENTSOG_RU_baseline_t)` where
  ENTSOG_RU_baseline_t = 90-day trailing mean ending 30 days before t.
- **Outcomes:** WAI, IPI, and adapted gas-market outcomes (TTF futures log-price).
- **Sample window:** 2019-01-01 to 2022-12-31.
- **Pass criterion:** Same sign as Hormuz at h = h* for WAI and IPI; p ≤ 0.10 one-sided.
- Decision rationale: pap_decisions.md P17.

---

## 7. Robustness Families

### 7.1 Three imputation-protocol forms (blueprint §6.4)

Every headline specification (§2, §3, §4) reported in all three forms:

| Form | Description |
|------|-------------|
| 1 (Headline) | Public-data only with imputation; baseline W from §2.7; BDTI/BCTI/AP/inflation imputed |
| 2 (No imputation) | Restricted to natively daily public series; drop BDTI, BCTI, AP rate from W |
| 3 (Broker quotes) | Form 1 plus actual (not imputed) AP rate on ~200 Lloyd's List publication days |

**Pass criterion (operationalised):** For WAI at h = h* (4 weeks): (a) all three point
estimates have the same sign; AND (b) pairwise 90% CI intersections are non-empty
(Form1∩Form2, Form1∩Form3, Form2∩Form3 all non-empty). If (a) passes but (b) fails for
one pair: classify "consistent sign, imprecise magnitude" and report as data-construction
sensitivity finding (pap_decisions.md P18).

### 7.2 Robustness battery — 34 specifications

34 specifications across 8 families. All run at WAI outcome, h = h* (primary); full-IRF
versions in replication package. (blueprint §7.4 week 26; pap_decisions.md P19)

**Family A — Lag choice (6 specs):** P−2, P−1, P (baseline), P+1, P+2, BIC-selected P.

**Family B — Control set variants (4 specs):**
- Baseline W
- Augmented W (+ Brent_daily + Eurocoin_lag1)
- Restricted W (y_lags + X_lags only)
- W + BTP-Bund 10Y spread (ECB SDW series; daily frequency)

**Family C — Sample window variants (4 specs):**
- Baseline 2019-01-01 to 2026-04-30
- Start 2021-01-01 (exclude COVID period entirely)
- Start 2018-01-01 (extend backward)
- End 2026-03-31 (exclude April 2026)

**Family D — Outcome transforms (4 specs):**
- Log-difference (baseline)
- Log-deviation from Hamilton (2018) filter trend (h = 24 months)
- Percent of pre-event (h = −4 to −1 week) average level
- Standardised by pre-event SD

**Family E — Winsorisation (3 specs):**
- No winsorisation (baseline)
- Winsorise X_t at 99th percentile
- Winsorise Δy at 1st and 99th percentiles

**Family F — Alternative X_t construction (4 specs):**
- Baseline X_t (§2.1, AIS-only)
- X_t incorporating imputed BDTI (Form 1)
- X_t using UKMTO incident frequency (weekly count of warnings)
- X_t using JWC AP rate as primary component (Form 1)

**Family G — Regime conditioning (4 specs):**
- Baseline (no regime indicator)
- Add regime dummy R_t = 1{X_t > 0} to W
- Sample-split: estimate β^(h) on R_t = 1 subsample only
- Add X_t × R_t interaction term to LP-IV equation

**Family H — Event pooling (2 specs):**
- Hormuz only (baseline)
- Pooled panel LP-IV across all four events (Hormuz + Suez 2021 + BAM 2024 + RU 2022 gas)

**Total: 6 + 4 + 4 + 4 + 3 + 4 + 4 + 2 = 31 + 3 imputation forms (§7.1) = 34 specifications.**

---

## 8. Decision-Gate Pass/Fail Criteria

Operationalised from blueprint §13 as numeric or boolean conditions for gate scripts in
`code/gates/`.

### Gate 1 — Week 4 (blueprint §13.1)

Script: `code/gates/gate1_check.py`. Returns PASS only if all conditions are True.

| Condition | Boolean check |
|-----------|---------------|
| EMSA access requested | `docs/decisions/emsa_access_request.md` exists |
| UN Global Platform registration submitted | `docs/decisions/un_platform_registration.md` exists |
| AISHub + MarineCadastre archives downloaded | `data/raw/manifest.yaml` contains entries for both with sha256 and fetch_date |
| Hormuz event calendar drafted | `docs/hormuz_event_calendar.md` exists with ≥ 8 dated entries |
| Theory team KKT setup complete | `docs/decisions/theory_kkt_writeup.md` exists |
| Imputation packages selected | `docs/decisions/imputation_package_selection.md` exists |
| OECD ICIO 2025, ADB MRIO 2024, sts_inpr_m, FRED Brent ingested | `data/raw/manifest.yaml` contains 4 entries with sha256 |

### Gate 2 — Week 12 (blueprint §13.2)

Script: `code/gates/gate2_check.py`.

| Condition | Boolean check |
|-----------|---------------|
| Theorems 1–3 complete | Confirmed by PI (human check; script checks for `docs/decisions/theorems_complete.md`) |
| Theorem 1 sent to external theorist | `docs/decisions/theorem1_external_review.md` exists |
| Imputation pipeline online | `results/exploratory/imputation/` contains BDTI, BCTI, AP, inflation `.parquet` files |
| Validation tests passed | For each imputed series s: `R²_s ≥ 0.85` in-sample AND sign-preservation test passes (§6.3 tests 1 and 3) |
| Master panel built | `data/processed/master_panel.parquet` exists and sha256 logged |

### Gate 3 — Week 22 — the make-or-break gate (blueprint §13.3)

Script: `code/gates/gate3_check.py`. Reads estimation outputs and evaluates each criterion.

| ID | Condition | Criterion |
|----|-----------|-----------|
| G3.1 | Headline LP-IV instrument strength | MOP effective F-stat ≥ **23.109** at τ = 10% for WAI outcome at h = h* |
| G3.2 | Prediction 1: δ₁ < 0 | Point estimate δ₁ < 0 AND Romano-Wolf adjusted p ≤ 0.05 (one-sided, family {G3.2, G3.3}) |
| G3.3 | Prediction 2: φ^(h*) < 0 | Point estimate φ^(h*) < 0 AND Romano-Wolf adjusted p ≤ 0.05 (one-sided, same family) |
| G3.4 | Three-protocol consistency | Same sign on β^(h*) for WAI across Forms 1, 2, 3; AND pairwise 90% CI intersections non-empty |
| G3.5 | Model fit | Quant model IRFs within ±20% of LP-IV IRFs at all 8 moments in §9 |

Multiple-testing correction: Romano–Wolf step-down resampling for joint family {G3.2, G3.3},
family-wise α = 0.05. Both unadjusted and Romano–Wolf adjusted p-values reported in all
tables (pap_decisions.md P20, P21).

**Gate 3 failure action:** If any of G3.1–G3.5 fails, stop and report to PI with the
specific failure margin. Do not pivot the contribution without PI approval. Do not proceed
to counterfactuals (blueprint §13.3).

### Gate 4 — Week 32 (blueprint §13.4)

Script: `code/gates/gate4_check.py`.

| Condition | Criterion |
|-----------|-----------|
| Counterfactual 1 validity | Model-implied WAI change (h = 4 weeks post-SPR release, 11 Mar 2026) falls within 90% LP-IV CI for realised WAI change (pap_decisions.md P22) |
| Counterfactual 2 magnitude | ADCOP counterfactual point estimate non-zero (sign and magnitude reported) |
| Welfare analysis | EU-SILC accessible → run §1.8; else file deferral as PAP amendment |
| Robustness battery | All 34 specifications complete; outputs in `results/exploratory/robustness/` |
| OOS replications | β̂^(h*)_event same sign as headline β̂^(h*) for WAI; p ≤ 0.10 one-sided for each of 3 events |

### Gate 5 — Week 44 (blueprint §13.5)

Script: `code/gates/gate5_check.py`.

| Condition | Criterion |
|-----------|-----------|
| Manuscript complete | LaTeX compiles; all six sections + Appendix C present |
| Mock referee reports | Two reports in `docs/decisions/mock_referee_reports/` |
| Single-command replication | `make all` exits 0; figure and table hashes match `results/frozen/` |
| AEA Data Editor checklist | `docs/decisions/aea_data_editor_checklist.md` all items checked |
| Cover letter | `paper/cover_letter.tex` contains deliberate-public-data sentence |
| Citation verification | `docs/verification/<bibkey>.md` for every `\cite{}` in manuscript |
| AI governance | `docs/decisions/ai_content_audit.md` documents zero unverified AI content |

---

## 9. Calibration Target Moments

The structural model must reproduce all 8 moments within ±20% (blueprint §8.3). No values
pre-registered; values are calibration outputs from Team 3. Moment list confirmed in
pap_decisions.md P23.

Pass/fail per moment M_k: |β_model − β̂_RF| / |β̂_RF| ≤ 0.20. If β̂_RF ≈ 0 (not
significantly different from zero at 90%), apply tolerance to 90% CI midpoint.

| Moment ID | Quantity | Outcome | Horizon |
|-----------|----------|---------|---------|
| M1 | β̂^(h*) | WAI | h* = 4 weeks |
| M2 | β̂^(h=1) | WAI | h = 1 week |
| M3 | β̂^(H) | WAI | h = 12 weeks |
| M4 | β̂^(h*) | IPI | h* = 1 month |
| M5 | β̂^(h=1) | IPI | h = 1 month (same as M4 for monthly) |
| M6 | β̂^(H) | IPI | h = 6 months |
| M7 | δ₁ | Cross-sectional slope on σ_eff | h* (§3) |
| M8 | φ^(h*) | Cross-country interaction | h* = 4 weeks (§4) |

Non-binding diagnostic moments (reported alongside but not in pass/fail): STOXX 600 IRF
at h = 0, 5, 10, 20, 40 trading days.

---

## 10. Promotion Rules

From CLAUDE.md §6. A result artifact may be promoted from `results/exploratory/` to
`results/frozen/` only when ALL conditions are simultaneously satisfied:

1. **Inputs hashed:** All raw data inputs sha256-hashed and listed in `data/raw/manifest.yaml`
   with fetch date and license note.
2. **Code pinned:** Estimation script committed; commit SHA recorded in artifact's
   `<artifact_name>.meta.yaml`.
3. **Specification match:** Specification matches this PAP exactly, OR a logged amendment
   in `docs/pap_amendments.md` explicitly covers any deviation and was filed before the
   estimation script ran.
4. **Verifier passes:** `verifier-agent.md` returns PASS: no `[VERIFY]` markers, spec matches
   PAP or amendment, gate conditions satisfied.
5. **No `[VERIFY]` markers:** Zero `[VERIFY]` markers in artifact and all inputs.
6. **Promotion logged:** Git tag `frozen-<artifact-name>-<YYYY-MM-DD>` applied.

Frozen artifacts are append-only. Never overwrite. Never force-push (CLAUDE.md §6).

---

## 11. Amendments Protocol

Any post-tag deviation from this PAP must be logged in `docs/pap_amendments.md` before
the offending estimation code is committed to `code/03_estimate/`. The verifier blocks
non-compliant commits (CLAUDE.md §5).

Amendment format:

```markdown
## Amendment <N> — <YYYY-MM-DDTHH:MM:SS UTC>

**PAP section affected:** §<X.Y>
**Original specification:** <verbatim quote from PAP>
**Amended specification:** <new specification>
**Rationale:** <what was learned that justified the change>
**Pre-amendment results:** <results produced under original spec, if any>
**Decision maker:** <PI or co-author name>
```

No amendment may alter a specification after the first result using it has been promoted to
`results/frozen/`. Such changes require a new PAP version tag.
