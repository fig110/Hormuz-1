# Blueprint Map — Binding Bottlenecks

Extraction from `docs/blueprint.pdf` (April 2026). Every claim cites the section it comes from.
No inference. No expansion. Gaps marked `[VERIFY]`.

---

## 1. Datasets

Seven blocks from blueprint §5.2.

### Block A — High-frequency identification (blueprint §5.2.1)

| Series | Source (as given in blueprint) | Frequency | Intended use | Imputation needed? |
|--------|-------------------------------|-----------|--------------|-------------------|
| AIS vessel transits | EMSA SafeSeaNet (academic access); UN Global Platform; AISHub; MarineCadastre.gov; Global Fishing Watch | Daily corridor-gate count (e.g., 26°35′N for Hormuz); DWT > 50,000 filter | Chokepoint-pressure index X_t; transit-collapse intensity component of instrument Z_t | No — triangulate three free sources; Kalman smoothing for satellite-coverage gaps (Cervera et al. 2011; Iphar et al. 2020) |
| JWC Listed Areas | lmalloyds.com Circulars (PDF, public); event panel JWLA-029 through JWLA-040 covering 2024–2026 | Event-driven (listing changes) | Binary instrument Z_t (1 if Hormuz/Persian Gulf listing changed in prior 7 days, 0 otherwise) | No |
| JWC AP rate (war-risk premia) | Reuters / Lloyd's List news scraping (legal with citation); training on weekly published Lloyd's List quotes | Bespoke broker quotes → target daily | Control variable; Defense 3 intra-day window argument | Yes — regression model (see §6) |
| UKMTO incident logs | ukmto.org public archive | Daily/weekly summaries (not hourly — prior AI blueprint claim corrected) | Placebo construction; event timeline | No |
| MOVE index | FRED / TYVIX / CBOE direct | Daily | Control W_{t−k} | No |
| OVX index | cboe.com direct | Daily | Control W_{t−k}; imputation covariate | No |
| Brent intraday | Yahoo Finance API (yfinance); FRED daily; Alpha Vantage 5-minute (free tier) | 5-minute within 60-day rolling window | Intra-day event study; imputation covariate | No — 5-minute Yahoo bars substitute for tick data |

### Block B — Macro outcomes (blueprint §5.2.2)

| Series | Source (as given in blueprint) | Frequency | Intended use | Imputation needed? |
|--------|-------------------------------|-----------|--------------|-------------------|
| Bundesbank WAI (Weekly Activity Index) | api.statistiken.bundesbank.de, public. Note: the "BBKI / 30 June 2026 SDMX migration" claim in prior AI blueprint was hallucinated; ignore. | Weekly | Macro outcome y_{t+h}; nowcast for IPI | No |
| Eurostat IPI (sts_inpr_m) | Eurostat public API | Monthly (~45-day publication lag) | Macro outcome y_{t+h} | No (nowcast with WAI) |
| Eurocoin | CEPR / Banca d'Italia, public monthly | Monthly | Macro outcome y_{t+h} | No |
| HICP flash estimates | Eurostat | Monthly (3–5 day lag) | Anchor for high-frequency inflation imputation | No |
| ECB Inflation Tracker | Public, weekly Euro Area | Weekly | MIDAS imputation covariate | No |
| STOXX 600 | Yahoo Finance (^STOXX) | Daily | Macro outcome; control | No |
| iTraxx Crossover | Markit/IHS public series (free with registration) | Daily | Control W_{t−k} | No |

### Block C — Production network primitives (blueprint §5.2.3)

Already entirely public. No changes from earlier blueprint (blueprint §5.2.3).

| Series | Source (as given in blueprint) | Frequency | Intended use | Imputation needed? |
|--------|-------------------------------|-----------|--------------|-------------------|
| OECD ICIO 2025 | oecd.org public download (1995–2020 coverage) | Annual | Input-output matrix Ω; chokepoint centrality C^cp | No |
| ADB MRIO 2024 | adb.org public download | Annual | Cross-check on Ω | No |
| OECD FIGARO | oecd.org | Annual | EU-focused sectoral detail | No |
| OECD TiVA 2025 | oecd.org | Annual | Supplementary network primitives | No |
| Eurostat sts_inpr_m | Already in Block B | Monthly | Sectoral production index | No |

### Block D — Sectoral heterogeneity for theory tests (blueprint §5.2.4)

| Series | Source (as given in blueprint) | Frequency | Intended use | Imputation needed? |
|--------|-------------------------------|-----------|--------------|-------------------|
| Energy intensity by sector | Eurostat nrg_ind_ei, public API | Annual | σ_eff proxy by sector; cross-sectional test of Prediction 1 | No |
| Substitution elasticities σ | Atalay (2017 AEJ Macro) replication files; Hassler–Krusell–Olovsson (2021 JPE) calibration; meta-analytic priors | [VERIFY: exact vintage/frequency of each source] | σ_eff construction | No |
| Engineering substitutability proxy | Computed from input HHI in OECD ICIO (free, derivative) | Annual | Alternative σ_eff proxy | No |

### Block E — Cross-country validation (blueprint §5.2.5)

All free.

| Series | Source (as given in blueprint) | Frequency | Intended use | Imputation needed? |
|--------|-------------------------------|-----------|--------------|-------------------|
| SPR levels (US) | EIA, real-time public | [VERIFY: daily or weekly?] | Counterfactual 1 (SPR/IEA release modeled as Ē expansion) | No |
| Strategic stocks (other OECD) | IEA Oil Stocks data tools, public | [VERIFY: monthly?] | Cross-country Ē variation | No |
| Non-OECD strategic stocks | JODI Oil Database, public (caveats on Chinese/ME transparency) | [VERIFY: monthly?] | Cross-country Ē variation | No |
| Refinery configurations | Eni World Energy Review 24th edition, October 2025, free PDF | One-time cross-section | Cross-country energy-import basket | No |
| Energy import basket diversity | UN Comtrade, free API (compute origin Herfindahl from HS-6 codes) | Annual | H_c (Herfindahl-complement) for Prediction 2 test | No |

### Block F — Welfare analysis (blueprint §5.2.6)

LISSY dropped entirely; replaced by free alternatives (blueprint §5.2.6). Welfare analysis is restricted to a focused EV calculation across income deciles in §5 of the paper; if EU-SILC access is delayed the paper ships without distributional analysis and it is added in revision.

| Series | Source (as given in blueprint) | Frequency | Intended use | Imputation needed? |
|--------|-------------------------------|-----------|--------------|-------------------|
| Household energy expenditure | Eurostat EU-SILC microdata (free with academic registration; 3–6 month wait) | Annual | EV calculation across income deciles | No |
| Income/wealth distribution | WID.world (World Inequality Database), free | Annual | Distributional weights | No |
| Consumer expectations | ECB Consumer Expectations Survey, free monthly | Monthly | Forward-looking welfare | No |
| Income distribution panel | OECD Income Distribution Database, free | Annual | Distributional analysis | No |
| Subjective energy poverty | Eurostat EU-SILC ad-hoc modules | [VERIFY: exact frequency/module vintage] | Energy poverty dimension | No |

### Block G — Placebo and out-of-sample replication events (blueprint §5.2.7)

| Event | Free data sources (as given in blueprint) | Role |
|-------|------------------------------------------|------|
| Suez 2021 (Ever Given) | EMSA archived AIS for Suez approaches; SCA public statements; news archive for timeline. Total disruption ~11 days (not the AI document's claimed 22 days). | Out-of-sample replication |
| Bab-el-Mandeb 2024 (Houthi) | UKMTO archived warnings; ACLED maritime events; EMSA AIS Red Sea | Out-of-sample replication |
| Russia–Ukraine 2022 gas | TTF futures public; Eurostat gas flows; ENTSOG transparency platform | Out-of-sample replication |

---

## 2. Estimands

### LP-IV impulse-response coefficients β^(h) (blueprint §4.2)

At each horizon h, the LP-IV estimates:

y_{t+h} − y_{t−1} = α^(h) + β^(h) X_t + Σ_{k=1}^{P} γ_k^(h) W_{t−k} + u_{t+h}

where X_t is the chokepoint-pressure index (transit-collapse measure) instrumented by Z_t (JWC-amendment binary × AIS transit-collapse intensity), W_{t−k} contains lags of X_t, y_t, and predetermined macro controls (MOVE, OVX, sovereign CDS, global financial-cycle proxy), and lag length P is selected by AIC. The set {β^(h)} across horizons constitutes the macro impulse-response function. Inference is lag-augmented following Montiel Olea & Plagborg-Møller (2021 Econometrica) (blueprint §4.2).

[VERIFY: the full list of outcome variables y_{t+h} to be reported — the blueprint references Bundesbank WAI, Eurostat IPI, and STOXX 600 but does not enumerate the complete set of outcome series for the headline table.]

### Cross-sectional δ₁ on σ_eff (blueprint §3.5, §4.2)

In the cross-sectional regression of sector-specific impulse-response magnitudes on σ_eff, the coefficient δ₁ is the estimand. Prediction 1 requires δ₁ < 0 (blueprint §3.5).

### Cross-country interaction φ^(h) (blueprint §3.5, §4.3)

In the panel LP-IV interacting the chokepoint shock with the Herfindahl-complement H_c (energy import basket diversity), the interaction coefficient φ^(h) is the estimand at each horizon. Prediction 2 requires φ^(h) < 0 (blueprint §3.5).

### Chokepoint multiplier (blueprint §2.1, §9.3)

The structural object of interest is the ratio of the binding-regime welfare loss to the Hulten first-order approximation alone. The paper targets a specific headline number for this multiplier to appear in the introduction; this is a calibration output to be engineered from §5 starting in week 1 (blueprint §9.3). [VERIFY: the specific target magnitude is determined by Team 3's calibration and is not a blueprint-prescribed value.]

The model must validate by reproducing reduced-form IRFs within ±20% (blueprint §7.3 week 20, §8.3).

### Calibration target moments (blueprint §7.3)

The calibration document due at week 16 must contain Ω, σ_eff, Ē, and Θ values with sources (blueprint §7.3 week 16). [VERIFY: the specific moment conditions the calibration must match are not enumerated in the blueprint — these are determined by Team 3 and documented in the week-16 calibration document.]

### Counterfactual outputs (blueprint §2.3, §7.4)

- **SPR/IEA release counterfactual:** model the 11 March 2026 release as an Ē expansion with 1.43 mbpd cap; compare model-implied to realized macro path (blueprint §7.4 week 28).
- **ADCOP topological-rewiring counterfactual:** computed at week 30 (blueprint §7.4 week 30).
- **Heterogeneous EV across income deciles:** welfare distributional analysis using EU-SILC + WID + ECB CES (blueprint §2.3, §7.4 week 32).

---

## 3. Hypotheses

Three testable predictions from blueprint §3.5, stated as the blueprint states them.

**Prediction 1 — Sectoral heterogeneity** (tested in §4.2):
> "Sectors with lower σ_{eff,i} exhibit larger amplification: δ₁ < 0 in the cross-sectional regression of sector-specific impulse-response magnitudes on σ_eff." (blueprint §3.5)

**Prediction 2 — Cross-country diversity** (tested in §4.3):
> "Countries with more diversified energy import baskets (higher Herfindahl-complement H_c) show smaller amplification: φ^(h) < 0 on the interaction term in panel LP-IV." (blueprint §3.5)

**Prediction 3 — Regime classification** (tested in §4.4):
> "The binding-regime IRF should be quantitatively distinguishable from the slack-regime IRF for the same nominal shock size. Episodes where transit volumes drop below a calibrated threshold should produce IRFs proportional to C^cp_i, not λ_i alone." (blueprint §3.5)

---

## 4. Identification assumptions

### Exclusion restriction (blueprint §4.4)

The instrument's validity rests on: JWC amendments and AIS-derived transit collapse affect macro outcomes *only through* the physical chokepoint constraint, conditional on controls (blueprint §4.4).

Three plausible alternative channels threaten this (blueprint §4.4):

1. **Geopolitical risk premium.** The same news triggers JWC amendments and moves equity risk premia, sovereign CDS, the dollar, gold.
2. **Anticipation / second-moment effects.** Markets price escalation probability; uncertainty raises the option value of waiting and depresses investment (Bloom 2009 Econometrica).
3. **Financial sentiment.** Confidence indices respond to dramatic news independent of physical flows.

### Five-pronged defense (blueprint §4.4)

**Defense 1 — granular cross-sectional identification.** Regress sectoral outcomes on (energy intensity_i × Z_t) rather than Z_t on aggregate. Risk-premium and sentiment channels affect all sectors roughly proportionally; the chokepoint channel hits energy-intensive sectors disproportionately. The differential coefficient is the physical-channel estimator, in the spirit of Acemoglu, Carvalho, Ozdaglar, Tahbaz-Salehi (2016 AER) (blueprint §4.4).

**Defense 2 — partial out risk-premium proxies.** Include MOVE, OVX, VIX, sovereign CDS as controls in the LP-IV. The remaining variation in the JWC instrument after partialling out these proxies is closer to the physical channel (blueprint §4.4).

**Defense 3 — tight intra-day window.** Show that BDTI/BCTI (or the imputed equivalent — see §6) move sharply at the same instant equity risk premia barely budge. The high-frequency time stamp argues for a physical not financial reading of the surprise (blueprint §4.4).

**Defense 4 — placebo using non-chokepoint maritime incidents.** Pseudo-incidents in non-JWC, non-chokepoint waters (North Sea, Gulf of Mexico routine groundings) should produce null effects (blueprint §4.4).

**Defense 5 — Conley–Hansen–Rossi (2012 RES) sensitivity.** Quantify the magnitude of plausible-exogeneity violation that would overturn results (blueprint §4.4).

The blueprint instructs: be explicit in the paper that the headline IV identifies a *combination* of channels, then use heterogeneous treatment effects to isolate the physical component (blueprint §4.4).

### Weak-IV diagnostic rules (blueprint §4.3)

- Report the Montiel Olea–Pflueger (2013 JBES) effective F-statistic with **τ = 10% worst-case bias** and α = 5%; critical value **23.109**.
- Report robustness at **τ = 5%**; critical value **37.418**.
- When the effective F falls below threshold, use **Anderson–Rubin robust confidence intervals**.

(The critical value 23.109 is specifically for τ = 10%; τ must always be stated explicitly — prior AI blueprint omitted this. Blueprint §1.3, §4.3.)

---

## 5. Robustness tests

### Defending identification (blueprint §4.4)

| Test | What it defends against |
|------|------------------------|
| Defense 1: granular cross-sectional (energy intensity_i × Z_t) | Risk-premium and sentiment channels confounding aggregate IV |
| Defense 2: partial out MOVE/OVX/VIX/sovereign CDS | Geopolitical risk-premium channel |
| Defense 3: tight intra-day BDTI/BCTI window | Financial-channel confounds vs. physical surprise |
| Defense 4: placebo — non-chokepoint maritime incidents (North Sea, Gulf of Mexico) | Instrument contamination from any maritime news |
| Defense 5: Conley–Hansen–Rossi (2012 RES) sensitivity bounds | Plausible-exogeneity violation magnitude |

### Three imputation-protocol forms (blueprint §6.4)

Every headline empirical specification is reported in all three forms:

| Form | Description |
|------|-------------|
| 1. Public-data only with imputation | Headline specification. Uses BDTI/BCTI/AP-rate/daily inflation as imputed series. |
| 2. Public-data only without imputation | Restricted to series natively public at daily frequency; drops some auxiliary controls. |
| 3. Public-data + selectively published broker quotes | Adds actual JWC AP rate observations on the ~200 days they were published in Lloyd's List articles. |

Pass criterion: all three produce qualitatively identical results. If they diverge, this becomes a finding about sensitivity to data construction (blueprint §6.4).

### Out-of-sample replication (blueprint §5.2.7, §7.4)

- Suez 2021 (Ever Given) — week 24 (blueprint §7.4)
- Bab-el-Mandeb 2024 (Houthi) — week 25 (blueprint §7.4)
- Russia–Ukraine 2022 gas — week 25 (blueprint §7.4)

Sign must replicate across all three events (blueprint §8.2 success criterion).

### Full robustness battery (blueprint §7.4 week 26)

30+ specifications including the three imputation-protocol forms above (blueprint §7.4 week 26).

[VERIFY: the specific composition of the remaining 27+ specifications beyond the three imputation-protocol forms is not enumerated in the blueprint.]

---

## 6. Imputation requirements

Four series require imputation; one series uses a free substitute (blueprint §6.1).

### BDTI — Baltic Dirty Tanker Index (blueprint §6.1, §6.2.1)

- **Original frequency:** Daily, proprietary
- **Target frequency:** Daily
- **Method:** State-space model (Kalman smoother)
- **State-space structure:** latent daily state y^(d)_t = F y^(d)_{t−1} + η_t (state evolution); weekly observation y^(w,obs)_t = H y^(d)_t + ε_t; daily covariates x^cov_t = G y^(d)_t + ν_t
- **Training covariates:** UNCTAD weekly observations + Brent + OVX + AIS transit count
- **Training window:** 2018–2023 (when full daily data was available in archived sources) (blueprint §6.3)
- **Holdout:** 2024 entirely
- **Implementation:** pykalman, statsmodels.tsa.statespace, or R MARSS
- **§6.3 validation tests (all four must pass):**
  1. **In-sample fit:** R² > 0.85 on training period
  2. **Out-of-sample prediction:** Hold out 2024; train on 2018–2023; assess RMSE relative to standard deviation of the series
  3. **Sign-preserving impulse responses:** LP-IV result must have same sign and within ±25% magnitude when run on imputed vs. true series in periods where both are available
  4. **Sensitivity to specification:** Vary model form (state-space vs. MIDAS vs. simple regression) and confirm LP-IV result is qualitatively stable

### BCTI — Baltic Clean Tanker Index (blueprint §6.1, §6.2.1)

- **Original frequency:** Daily, proprietary
- **Target frequency:** Daily
- **Method:** State-space model; separate state vector from BDTI
- **Training covariates:** Same as BDTI
- **Training window:** [VERIFY: blueprint specifies 2018–2023 explicitly only for BDTI; confirm applicable window for BCTI]
- **§6.3 validation tests:** Same four tests as BDTI

### JWC AP rate — war-risk premia (blueprint §6.1, §6.2.3)

- **Original frequency:** Bespoke broker quotes (irregular)
- **Target frequency:** Daily
- **Method:** Regression model
- **Model specification:** AP_t̂ = α + β₁·1{JWC listed}_t + β₂·OVX_t + β₃·regional VIX_t + β₄·log(days since event_t) + ε_t
- **Training data:** Published broker quotes archived in Lloyd's List articles and Reuters reports (legal with citation; point-in-time aggregates of bespoke contracts, not commercial datasets per se)
- **Validation metric:** Out-of-sample R² on holdout windows
- **§6.3 validation tests:** Same four tests as BDTI

### PriceStats daily inflation (blueprint §6.1, §6.2.2)

- **Original frequency:** Daily, commercial
- **Target frequency:** Daily
- **Method:** MIDAS mixed-frequency regression (Ghysels, Santa-Clara, Valkanov 2004)
- **Model:** π̂^(d)_t = β₀ + Σ_{k=0}^{K} β₁·W(k;θ)·π^(m)_{t−k} + γ′z^(d)_t + u_t, where π^(m) is monthly HICP at lag k, W(k;θ) is Almon or beta polynomial weighting function, z^(d) contains daily Brent + EUR/USD + ECB tracker
- **Training data:** Monthly HICP flash (Eurostat) + weekly ECB Inflation Tracker + daily Brent + EUR/USD
- **Implementation:** midas-pro Python package or R midasr
- **§6.3 validation tests:** Same four tests as BDTI

### Intraday Brent sub-5-minute (blueprint §6.1)

- **Original frequency:** Tick, commercial
- **Target frequency:** 5-minute
- **Method:** Substitute Yahoo Finance 5-minute bars (free via yfinance)
- **Note:** Only needed for hourly event study
- **§6.3 validation tests:** Same four tests, adapted to 5-minute granularity

**Failure rule:** If any imputed series fails the four §6.3 tests, it is dropped from the headline specification and used only as a robustness check (blueprint §6.3).

---

## 7. Decision gates

Five gates from blueprint §13. At each gate, all listed conditions must be checked before proceeding.

### Gate 1 — Week 4 (blueprint §13.1)

- [ ] EMSA academic access requested
- [ ] UN Global Platform registration submitted
- [ ] AISHub + MarineCadastre archives downloaded
- [ ] Hormuz event calendar drafted from public sources
- [ ] Theory team has KKT setup and regime characterization
- [ ] Imputation team has read state-space and MIDAS literature; selected packages
- [ ] OECD ICIO 2025, ADB MRIO 2024, Eurostat sts_inpr_m, FRED Brent ingested

Decisions at gate: pivot data sources if needed; scope theory if needed (blueprint §7.1 week 4).

### Gate 2 — Week 12 (blueprint §13.2)

- [ ] Theorems 1, 2, 3 complete with full proofs
- [ ] Theorem 1 sent to one external senior theorist for early feedback
- [ ] Imputation production pipeline online; daily BDTI/BCTI/AP/inflation flowing
- [ ] Validation tests passed for all imputed series (R² > 0.85 in-sample; sign-preserving in LP-IV holdout)
- [ ] Master daily/hourly panel built; chokepoint centrality computed

Green light for quant team to begin solver (blueprint §13.2).

### Gate 3 — Week 22 — the make-or-break gate (blueprint §13.3)

- [ ] Headline LP-IV: F-stat > 23.109 at τ = 10%
- [ ] Cross-sectional heterogeneity test (Prediction 1): δ₁ < 0 on σ_eff, statistically significant
- [ ] Cross-country panel test (Prediction 2): interaction term φ^(h) < 0, significant
- [ ] All three robustness protocols (with/without imputation, with broker-quote subset) produce qualitatively identical results
- [ ] Quant model reproduces reduced-form IRFs within ±20%

**Failure action:** rescope to AEJ:Macro tier or pivot the contribution. Do not proceed to counterfactuals on a wounded foundation (blueprint §13.3).

### Gate 4 — Week 32 (blueprint §13.4)

- [ ] Counterfactual 1 (SPR/IEA release) produces validation: model-implied path within reasonable error band of realized
- [ ] Counterfactual 2 (ADCOP rewiring) produces a meaningful magnitude
- [ ] Welfare distributional analysis usable, or explicitly deferred to revision
- [ ] Robustness battery complete (30+ specifications)
- [ ] Out-of-sample replications successful on Suez 2021, Bab-el-Mandeb 2024, Russia–Ukraine 2022 gas

Decision: include or defer welfare analysis to revision (blueprint §13.4).

### Gate 5 — Week 44 — pre-submission referee pass (blueprint §13.5)

- [ ] Manuscript draft complete with all six sections + Appendix C
- [ ] Mock referee report received from two external senior economists
- [ ] Replication package: single-command rebuild from raw public data to all figures and tables
- [ ] AEA Data Editor checklist satisfied
- [ ] Cover letter drafted with the deliberate-public-data sentence
- [ ] All citations verified against primary sources
- [ ] No AI-generated content in manuscript without human verification

If all five gates pass, submit to *Econometrica* in week 48 (blueprint §13.5).

---

## 8. Prohibited AI uses

Reproduced from blueprint §8.5.1 governance table.

| Acceptable AI usage | Prohibited AI usage |
|---------------------|---------------------|
| Drafting boilerplate prose (institutional background, data appendix narrative) | Generating citations or factual claims about real-world events |
| Code review and bug-finding | Theorem statements or proofs |
| Literature search for related work | Calibration parameter values |
| Translating between Python/R/Julia | Final manuscript prose without senior review |
| Brainstorming robustness checks (proposals only — human decides) | Headline framing or contribution paragraph |

From blueprint §8.5.1: `"No AI-drafted content enters the manuscript repo without a human verification pass against primary sources."`

The original Vallarino sandpiles, Forman–Ricci curvature, hallucinated Bundesbank migration, and exaggerated Suez tail in the AI-generated documents are the failure modes this governance prevents (blueprint §8.5.1).

---

## 9. Forbidden content

Items from earlier AI-generated drafts that must never be reintroduced. From blueprint §1.3.

1. **Vallarino (2026) sandpile economics / loss-of-dissipativity.** Built on a single non-peer-reviewed arXiv preprint (arXiv:2604.13890) by a non-economist; the cited "loss-of-dissipativity condition" references a Vallarino (2026b) companion paper that does not exist as a standalone artifact. **Cut entirely** (blueprint §1.3, §12.4).

2. **Forman–Ricci curvature applied to production networks.** Machinery from financial-network and brain-network literature where it has not been established in production economics. Adds zero predictive content over the standard spectral argument and forces the paper to defend a borrowed concept. **Cut entirely** (blueprint §1.3, §3.3).

3. **"Hulten's theorem fails."** Technically wrong framing. Correct framing: Hulten's theorem (the mathematical statement) holds; its first-order approximation becomes inadequate once σ_eff → 0, because second-order terms diverge. **Reframe correctly** (blueprint §1.3, §2.2).

4. **Bundesbank BBKI series / 30 June 2026 SDMX migration.** Both are hallucinated. The actual Bundesbank product is the WAI (Weekly Activity Index), with no such migration. **Fix: use WAI from api.statistiken.bundesbank.de** (blueprint §1.3, §5.2.2).

5. **Suez 2021 "22-day disruption tail."** The canal was physically blocked 6 days 7 hours; the backlog cleared in approximately 11 days total. **Use 11 days** (blueprint §1.3, §5.2.7).

6. **Montiel Olea–Pflueger F-statistic without τ specification.** The critical value 23.109 is specifically for τ = 10% worst-case bias. **Always state τ explicitly** (blueprint §1.3, §4.3).
