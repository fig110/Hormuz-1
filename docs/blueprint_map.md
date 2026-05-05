# Blueprint Map — Binding Bottlenecks

Gap-mapping artifact. One row per numbered subsection of `docs/blueprint.pdf` that demands data, code, or a deliverable. Status values:

- **SATISFIED** — parent file under `../../Data/processed/` already covers it (path cited).
- **INHERITED-LIMITATION** — accepted gap from the parent repo, with `see ../../Data/<path>` cross-reference.
- **GAP** — genuine open item this repo must produce.
- **VERIFY** — blueprint silent or ambiguous; needs human decision before PAP-v1.0 freeze.

Inherited inventory authority: `../../Data/manifest.json` (raw), `../../README.md` (processed), `../../Data/source_feasibility_report.md` and `../../Data/failed_sources.md` (gap classifications).

---

## §3 Theoretical foundation

| blueprint_ref | what_it_needs | status | notes |
|---|---|---|---|
| §3.1 | Setup: nested CES–Leontief production + KKT regime characterization (slack vs. binding) | GAP | Team 1 deliverable; week-4 setup writeup. |
| §3.2 | Theorem 1 — regime-dependent welfare decomposition with σ_eff sufficient statistic | GAP | Team 1, week-8 with full proof; sent to one external theorist for early read. |
| §3.3 | Theorem 2 — chokepoint centrality C^cp = (I − βΩΘ)^(−1)·1, with Katz–Bonacich nesting | GAP | Team 1, week-10. Requires Ω from §5.2.3 (SATISFIED) and Θ from §5.2.4 binding-intensity construction (GAP). |
| §3.4 | Theorem 3 — non-monotonicity of fragility in network density | GAP | Team 1, week-12. Spectral comparative-statics proof. |
| §3.5 P1 | Sectoral-heterogeneity prediction (δ₁ < 0 on σ_eff) — empirical mapping | GAP | Tested in §4.2 cross-section; sector-level σ_eff series required (see §5.2.4). |
| §3.5 P2 | Cross-country diversity prediction (φ^(h) < 0 on H_c interaction) | GAP | Tested in §4.3 panel; H_c series partially SATISFIED via `master_block_e_comtrade_hhi.parquet` (16 EU reporters, 2018–2023). |
| §3.5 P1 + P2 monthly tests | Sparse-window methods stack: (a) MIDAS reverse-direction, (b) Bayesian LP with Minnesota priors, (c) synthetic control + matrix completion. Joint reporting; 2-of-3 agreement at Gate 3. | GAP | Augmented per `docs/pap_amendments.md` Amendment 1 (2026-05-05). Daily LP-IV headline unchanged; OOS replications (Suez 2021, BAM 2024, RU-UA 2022) elevated to co-headline as cross-event consistency check. |
| §3.5 P3 | Regime-classification prediction (binding vs. slack IRF distinguishable) | VERIFY | Blueprint specifies "calibrated threshold" for transit-volume regime classification but does not give the threshold value. |

## §4 Identification strategy

| blueprint_ref | what_it_needs | status | notes |
|---|---|---|---|
| §4.1 | Hormuz 2026 calendar in calendar precision (28 Feb → 22 Apr) | SATISFIED | UKMTO event panel `../../Data/processed/block_g_replication/ukmto_events_2026.parquet` (43 incidents, 2026-02-28 → 2026-05-02); cross-referenced to Wikipedia/Reuters/EIA/IEA per blueprint §12.2. |
| §4.1 | JWLA-033 amendment timestamp (3 Mar 2026; Bahrain, Djibouti, Kuwait, Oman, Qatar) | INHERITED-LIMITATION | LMA bulk download blocked (SSO + 2026-05-19 archive deadline) — see `../../Data/failed_sources.md` `jwc_lma_bulletins` and `../../Data/source_feasibility_report.md` §"JWLA circulars (LMA) — academic outreach in progress". JWLA-033 PDF URL recorded in blueprint §12.2; one-shot manual fetch is feasible. |
| §4.1 | SPR/IEA release dates (11 Mar 2026; 172 mb US, 400 mb total) | SATISFIED | EIA SPR weekly in `master_block_a_weekly.parquet`; press citation via blueprint §12.2 verification entries. |
| §4.2 | LP-IV outcome series y_{t+h} for headline | VERIFY | Blueprint references WAI, IPI, STOXX 600 but does not enumerate the full headline outcome list (e.g., is HICP an outcome or an imputation target only? Is Brent an outcome or shock proxy?). |
| §4.2 | Endogenous regressor X_t (chokepoint-pressure / transit-collapse index) | SATISFIED | Resolved 2026-05-05 (Session 4.7) by parent's IMF PortWatch acquisition: 28 chokepoints × daily counts × vessel-class disaggregation, 2019-01-01 → 2026-04-26. See `parent_dataset_id: imf_portwatch_chokepoints_daily`. The previous "AIS Feb 28 – May 3 forward-streamer gap" INHERITED-LIMITATION is replaced by PortWatch's documented vessel-AIS-darkness measurement-error caveat (a more bounded, data-source-internal limitation — see Amendment 3 §3.5 cross-reference). |
| §4.2 | Instrument Z_t = JWC-amendment binary × AIS transit-collapse intensity | GAP (revised) | Binary component dropped per Amendment 3 (JWLA scrape did not yield underwriter-decision listings). `Z_t = X_t` per Amendment 3; X_t is the PortWatch-derived transit-collapse intensity from the row above. |
| §4.2 | Predetermined controls W_{t−k}: MOVE, OVX, sovereign CDS, global financial-cycle proxy | GAP (partial) | OVX SATISFIED (`master_block_a_daily.parquet`); MOVE INHERITED-LIMITATION (proprietary, not on FRED — see `../../Data/failed_sources.md` `fred_move`); sovereign CDS GAP (iTraxx Crossover and similar not yet in parent processed); global financial-cycle proxy VERIFY (blueprint does not name the specific series). |
| §4.2 | LP-IV estimation code with AIC-selected lag length P and Montiel Olea–Plagborg-Møller (2021) lag-augmented inference | GAP | Team 2 deliverable, week-14 baseline. |
| §4.3 | Weak-IV diagnostics: MOP (2013) effective F at τ = 10% (CV = 23.109) and τ = 5% (CV = 37.418); Anderson–Rubin CIs when below threshold | GAP | Estimation-code requirement; reported under §13.3 gate. |
| §4.4 D1 | Defense 1 — granular cross-sectional (energy intensity_i × Z_t) sector regression | GAP | Requires sector-level energy intensity series — partially SATISFIED via Eurostat `nrg_ind_ei` (in parent raw) + ICIO sector HHI in `../../Data/processed/block_d_sectoral/icio_hhi_2022.parquet`; sector mapping to LP-IV outcomes is GAP. |
| §4.4 D2 | Defense 2 — partial out MOVE/OVX/VIX/sovereign CDS | GAP (partial) | OVX, VIX SATISFIED; MOVE and sovereign CDS as in §4.2 row above. |
| §4.4 D3 | Defense 3 — tight intra-day BDTI/BCTI window argument | GAP | Requires daily BDTI/BCTI imputed series (see §6.2.1) — neither raw nor imputed in parent. |
| §4.4 D4 | Defense 4 — placebo on non-chokepoint maritime incidents (North Sea, Gulf of Mexico) | GAP | Pseudo-incident panel construction; ACLED maritime registration BLOCKED in parent (see `../../Data/failed_sources.md` `acled_maritime`); North Sea / GoM grounding events likely buildable from UKMTO archive + news scraping. |
| §4.4 D5 | Defense 5 — Conley–Hansen–Rossi (2012) plausible-exogeneity sensitivity bounds | GAP | Estimation-code requirement; week-18 deliverable. |

## §5 Zero-budget data architecture

### §5.2.1 Block A — High-frequency identification (AIS, JWC, incidents, volatility)

| blueprint_ref | what_it_needs | status | notes |
|---|---|---|---|
| §5.2.1 | AIS vessel transits (corridor-gate count at 26°35′N for Hormuz; DWT > 50,000) | SATISFIED | Resolved 2026-05-05 (Session 4.7). Parent's IMF PortWatch (`parent_dataset_id: imf_portwatch_chokepoints_daily`) provides daily transit counts at the Strait of Hormuz with vessel-class breakdown (n_tanker primary; n_total, n_container, n_dry_bulk, n_general_cargo, n_roro, n_cargo) and DWT-equivalent capacity columns. Coverage 2019-01-01 → 2026-04-26 (~9-day publication lag). Pre-event 2025-Q4 mean 45.8 tankers/day; trough 0/day; 2026-04 mean 3.0/day. The "Feb 28 – May 3 forward-streamer gap" is now data-not-needed (PortWatch covers the window). PortWatch's own documented limitation is vessel-AIS-darkness during the closure (vessels switching off transponders) — bounded, narrative-able as endogenous undercount sharpening rather than confounding the LP-IV first stage (see Amendment 3 §3.5 paragraph). |
| §5.2.1 | JWC Listed Areas — JWLA-029 through JWLA-040 covering 2024–2026 | INHERITED-LIMITATION | LMA SSO blocks bulk pull — see §4.1 row above. JWLA-033 single-PDF fetch is feasible from blueprint §12.2 URL. |
| §5.2.1 | JWC AP rate (war-risk premia) trained on Lloyd's List/Reuters quotes | GAP | Imputation target — see §6.2.3. No raw broker-quote archive in parent. |
| §5.2.1 | UKMTO incident logs (daily/weekly summaries) | SATISFIED | `../../Data/processed/block_g_replication/ukmto_events_2026.parquet`. Site has Sitecore JSS — bulk parsing for non-2026 incidents is INHERITED-LIMITATION (`../../Data/failed_sources.md` `ukmto_archive`). |
| §5.2.1 | MOVE index | INHERITED-LIMITATION | Not on FRED; ICE BofA proprietary — see `../../Data/failed_sources.md` `fred_move`. Substitute with VIX (SATISFIED) in headline; flag MOVE-specific specifications as deferred. |
| §5.2.1 | OVX index | SATISFIED | `../../Data/processed/master_block_a_daily.parquet` (FRED OVXCLS). |
| §5.2.1 | Brent intraday (5-minute via yfinance / Alpha Vantage) | GAP | Only required for hourly event study (§6.1 footnote); 60-day rolling window must be scraped early. Daily Brent SATISFIED in `master_block_a_daily.parquet`. |

### §5.2.2 Block B — Macro outcomes

| blueprint_ref | what_it_needs | status | notes |
|---|---|---|---|
| §5.2.2 | Bundesbank WAI (Weekly Activity Index) | INHERITED-LIMITATION | Enodia bot-challenge blocks programmatic pull — see `../../Data/failed_sources.md` `bundesbank_wai_sdmx`. Browser-authenticated manual download possible. Confirms blueprint §1.3 #4 / §3 forbidden-content cleanup (BBKI/SDMX-migration claim is hallucinated; the actual product is WAI). |
| §5.2.2 | Eurostat IPI (sts_inpr_m) | SATISFIED | `../../Data/processed/master_block_b_ipi_panel.parquet` (12 EU geos × 9 NACE sectors, 2018-01 → 2026-03). |
| §5.2.2 | Eurocoin (CEPR / Banca d'Italia) | GAP | Not in parent processed inventory; public monthly fetch needed. |
| §5.2.2 | HICP flash estimates (Eurostat) | SATISFIED | `master_block_b_hicp_panel.parquet` (12 EU geos × 7 COICOP, 2018–2025). |
| §5.2.2 | ECB Inflation Tracker (weekly Euro Area) | INHERITED-LIMITATION | `../../Data/failed_sources.md` `ecb_inflation_tracker_page` (no response after 3 retries). MIDAS imputation covariate (§6.2.2); fallback to monthly HICP only is acceptable but reduces fit. |
| §5.2.2 | STOXX 600 | GAP | Yahoo Finance `^STOXX` fetch; not in parent processed. |
| §5.2.2 | iTraxx Crossover | GAP | Markit/IHS public series (free with registration); not in parent processed. |

### §5.2.3 Block C — Production network primitives

| blueprint_ref | what_it_needs | status | notes |
|---|---|---|---|
| §5.2.3 | OECD ICIO 2025 (Ω matrix; spectral radius; Domar weights) | SATISFIED | `../../Data/processed/block_c_network/icio_2022_{Z,A,L,x,domar,meta}` (4050×4050; ρ(A)=0.5964; Domar sum=1.0000). 2020 vintage also present. |
| §5.2.3 | ADB MRIO 2024 cross-check on Ω | SATISFIED | `../../Data/processed/block_c_network/adb2024_{Z,A,L,x,domar,domar_xval,meta}` (2625×2625; Pearson r=0.9997 vs. ICIO 2022 Domar — see `../../README.md` Block C). |
| §5.2.3 | Iraq/Iran inclusion in MRIO | INHERITED-LIMITATION | Both aggregated to RoW in ICIO and ADB — see `../../Data/source_feasibility_report.md` §"Iraq (IRQ) and Iran (IRN) absent from MRIO tables". Workaround: JODI per-country (Iran ends 2018-07 — see `../../README.md` Block E). |
| §5.2.3 | OECD FIGARO | GAP | Not in parent; only required if EU-focused finer sectoral detail needed beyond ICIO. |
| §5.2.3 | OECD TiVA 2025 | GAP | Not in parent; supplementary to ICIO. |

### §5.2.4 Block D — Sectoral heterogeneity for theory tests

| blueprint_ref | what_it_needs | status | notes |
|---|---|---|---|
| §5.2.4 | Energy intensity by sector (Eurostat nrg_ind_ei) | SATISFIED | Underlies `master_block_d_energy_annual.parquet`; raw nrg_ind_ei in parent raw. |
| §5.2.4 | Substitution elasticities σ (Atalay 2017 AEJ Macro replication; Hassler–Krusell–Olovsson 2021 JPE; meta-analytic priors) | GAP | Atalay replication files and HKO calibration values not in parent processed. Vintage / variable mapping is VERIFY. |
| §5.2.4 | σ_eff construction | GAP | Theoretical aggregation (Team 1) + numerical mapping (Team 3); week-16 calibration document. |
| §5.2.4 | Engineering substitutability proxy from input HHI | SATISFIED | `../../Data/processed/block_d_sectoral/icio_hhi_2022.parquet` (4050 sector-level HHI + Hormuz exposure). |
| §5.2.4 | Binding-intensity diagonal Θ_ii ∈ [0,1] for chokepoint-centrality C^cp | GAP | Construction rule not in parent — must derive from physical capacity / observed transit utilization. |

### §5.2.5 Block E — Cross-country validation

| blueprint_ref | what_it_needs | status | notes |
|---|---|---|---|
| §5.2.5 | SPR levels (US) | SATISFIED | `master_block_a_weekly.parquet` (EIA weekly SAS + SAX). |
| §5.2.5 | SPR/IEA release frequency (daily or weekly?) | VERIFY | Blueprint says "real-time public" but does not specify frequency required for §4.4 D3 / §7.4 wk28 counterfactual. |
| §5.2.5 | Strategic stocks — other OECD (IEA Oil Stocks data tools) | INHERITED-LIMITATION | IEA pages Cloudflare-blocked — see `../../Data/failed_sources.md` `iea_hormuz_data`. EIA (US) covers main case; OECD-other coverage degraded. |
| §5.2.5 | Non-OECD strategic stocks (JODI Oil) | SATISFIED | `master_block_e_jodi_monthly.parquet` (107 countries, 2002-01 → 2026-02; Iran ends 2018-07 INHERITED-LIMITATION per `../../README.md` Block E). |
| §5.2.5 | Refinery configurations (Eni World Energy Review 24th ed.) | GAP | Not in parent processed; one-time PDF cross-section. |
| §5.2.5 | Energy-import basket H_c (Herfindahl-complement from UN Comtrade HS-6) | SATISFIED (partial) | `master_block_e_comtrade_hhi.parquet` (16 EU reporters, 2018–2023). Coverage outside EU is GAP. |
| §5.2.5 | Hormuz exporter supply share | SATISFIED | `master_block_e_hormuz_supply.parquet` (World + Hormuz production; mean share 28.3%, 2009-01 → 2026-02). |

### §5.2.6 Block F — Welfare analysis

| blueprint_ref | what_it_needs | status | notes |
|---|---|---|---|
| §5.2.6 | Household energy expenditure (Eurostat EU-SILC microdata) | INHERITED-LIMITATION | Eurostat application required (3–6 month wait) — see `../../README.md` "Known gaps" row 3 and `../../Data/source_feasibility_report.md` Block F. Blueprint allows shipping without distributional analysis and adding in revision. |
| §5.2.6 | Income/wealth distribution (WID.world) | SATISFIED | `master_block_f_wid_fr.parquet` (France 1800–2024) + `master_block_f_wid_panel.parquet` (10 countries 2010–2024). |
| §5.2.6 | Consumer expectations (ECB CES) | GAP | Not in parent processed; free monthly fetch. |
| §5.2.6 | Income distribution panel (OECD IDD) | SATISFIED | `master_block_f_oecd_idd.parquet` (43 countries 2015–2023). |
| §5.2.6 | Subjective energy poverty (Eurostat EU-SILC ad-hoc modules) | VERIFY | Blueprint does not specify module vintage / frequency. |

### §5.2.7 Block G — Placebo and out-of-sample replication events

| blueprint_ref | what_it_needs | status | notes |
|---|---|---|---|
| §5.2.7 | Suez 2021 (Ever Given) — EMSA AIS, SCA statements, news timeline; 11-day disruption (not 22) | SATISFIED | `../../Data/processed/block_g_replication/event_panel_suez2021.parquet` (Brent + OVX + VIX + blockage flag, 2021-02-01 → 2021-05-31). 11-day correction logged per blueprint §1.3. |
| §5.2.7 | Bab-el-Mandeb 2024 (Houthi) — UKMTO + ACLED + EMSA Red Sea | SATISFIED | `event_panel_bab2024.parquet` (Brent + OVX + VIX + Houthi phase flags, 216 rows, 2023-09-01 → 2024-06-28). |
| §5.2.7 | Russia–Ukraine 2022 gas — TTF + Eurostat + ENTSOG | SATISFIED | `entsog_ruua2022_daily.parquet` (7 transit points, full 2022). ENTSOG 20K-record cap is INHERITED-LIMITATION — see `../../Data/source_feasibility_report.md` Q6 answer. |

## §6 Imputation framework

| blueprint_ref | what_it_needs | status | notes |
|---|---|---|---|
| §6.1 | Catalog of series requiring imputation under zero-budget | GAP | Five rows: BDTI, BCTI, JWC AP rate, daily inflation, intraday Brent. None pre-built in parent (parent had no commercial maritime/inflation feeds). |
| §6.2.1 | State-space (Kalman) imputation for daily BDTI and daily BCTI; UNCTAD weekly + Brent + OVX + AIS transit covariates; pykalman / statsmodels.tsa.statespace / R MARSS | GAP | Headline Defense-3 input; high priority. BCTI training-window VERIFY (blueprint specifies 2018–2023 explicitly only for BDTI). |
| §6.2.2 | MIDAS daily inflation imputation (Almon/beta polynomial weighting); monthly HICP flash + ECB Inflation Tracker + daily Brent + EUR/USD; midas-pro / R midasr | GAP | ECB Inflation Tracker covariate is INHERITED-LIMITATION (see §5.2.2). |
| §6.2.3 | War-risk premium imputation: AP_t̂ = α + β₁·1{JWC listed} + β₂·OVX + β₃·regional VIX + β₄·log(days since event) + ε | GAP | Training data is Lloyd's List/Reuters published quotes — manual scraping required (legal with citation). |
| §6.3 T1 | In-sample R² > 0.85 on 2018–2023 training | GAP | Validation per imputed series. |
| §6.3 T2 | Out-of-sample 2024 holdout RMSE / σ ratio | GAP | Validation per imputed series. |
| §6.3 T3 | Sign-preserving ±25% LP-IV holdout | GAP | Requires LP-IV implementation (§4.2) plus periods where true series is available. |
| §6.3 T4 | Sensitivity to specification (state-space vs. MIDAS vs. simple regression) | GAP | Cross-method comparison. |
| §6.4 | Three-protocol robustness reporting (with imputation / without imputation / with selectively published broker quotes) | GAP | Headline-spec deliverable; ~200 days of broker-quote observations to be archived. |

## §7 Implementation timeline

| blueprint_ref | what_it_needs | status | notes |
|---|---|---|---|
| §7.1 wk1 | Theory writeup begin; EMSA / UN Global Platform / AISHub / MarineCadastre access | SATISFIED (data) / GAP (theory) | Resolved 2026-05-05 (Session 4.7) via IMF PortWatch — supersedes the AIS-access negotiations entirely (PortWatch is a free public ArcGIS Online product, no negotiation required). EMSA / UN Global Platform / AISHub / MarineCadastre individually rejected with one-line reasons in `../../Data/failed_sources.md` Session 4.7 section. Theory writeup remains a Team-1 deliverable. |
| §7.1 wk2 | First public-data ingestion (ICIO 2025, ADB MRIO 2024, Eurostat sts_inpr_m, FRED Brent/MOVE/OVX, EIA SPR) | SATISFIED | All present except MOVE (INHERITED-LIMITATION, see §5.2.1). |
| §7.1 wk3 | AIS transit panel for Hormuz from triangulated free sources; imputation prototyping for BDTI 2018–2023 | GAP | This repo's deliverable. |
| §7.1 wk4 | **Decision gate 1** | GAP | Checklist in §13.1; tracked via `/gate1` slash command. |
| §7.2 wk6 | Hourly Hormuz event calendar (Appendix A draft) | GAP (partial) | Daily-grain SATISFIED via UKMTO panel; hourly-grain reconstruction needed. |
| §7.2 wk8 | Theorem 1 with full proof + imputation methodology document + 2018–2023 validation tests | GAP | Team 1 + Team 4 deliverables. |
| §7.2 wk10 | Theorem 2 + Katz–Bonacich nesting; imputation production pipeline online | GAP | |
| §7.2 wk12 | Theorem 3 with spectral comparative-statics proof; **Decision gate 2** | GAP | Checklist in §13.2; `/gate2`. |
| §7.3 wk14 | Baseline LP-IV with MOP F-stat (τ = 10% and τ = 5%) and AR CIs; first-pass cross-sectional heterogeneity test | GAP | Team 2 headline deliverable. |
| §7.3 wk16 | Calibration document with Ω, σ_eff, Ē, Θ values and sources | GAP | Team 3; values are VERIFY since blueprint does not pin them numerically (governance §2 forbids agent-supplied calibration values). |
| §7.3 wk18 | Cross-country panel LP-IV (Prediction 2); HHI energy-diversity interaction; Conley–Hansen–Rossi sensitivity bounds | GAP | |
| §7.3 wk20 | Quant solver complete; reproduces reduced-form IRFs within ±20% | GAP | Team 3. |
| §7.3 wk22 | **Decision gate 3 — make-or-break** | GAP | Checklist §13.3; `/gate3`. |
| §7.4 wk24 | Out-of-sample replication on Suez 2021 | GAP (code) | Data SATISFIED (`event_panel_suez2021.parquet`). |
| §7.4 wk25 | Out-of-sample replication on Bab-el-Mandeb 2024 and RU–UA 2022 gas | GAP (code) | Data SATISFIED. |
| §7.4 wk26 | Robustness battery: 30+ specifications including the three imputation-protocol forms | GAP / VERIFY | Composition of the remaining 27+ specs not enumerated in blueprint. |
| §7.4 wk28 | SPR/IEA release counterfactual (model 11 Mar 2026 release as Ē expansion with 1.43 mbpd cap) | GAP | |
| §7.4 wk30 | ADCOP topological-rewiring counterfactual | GAP | |
| §7.4 wk32 | Welfare distributional analysis (EU-SILC + WID + ECB CES); **Decision gate 4** | GAP | EU-SILC may be deferred to revision (blueprint §5.2.6 contingency); `/gate4`. |
| §7.5 wk33–36 | Full manuscript draft; internal seminar | GAP | |
| §7.5 wk38 | Peer institution seminar revisions | GAP | |
| §7.5 wk40 | NBER SI / SED / EEA presentation | GAP | |
| §7.5 wk42 | Replication package: single-command rebuild from raw public data; AEA Data Editor checklist | GAP | This repo's `make all` plus parent `cd ../.. && python3 code/rebuild_all.py` per CLAUDE.md §9. |
| §7.5 wk44 | **Decision gate 5** — pre-submission referee pass | GAP | Checklist §13.5; `/gate5`. |
| §7.5 wk46–48 | Incorporate mock-referee revisions; submit to *Econometrica* | GAP | |

## §13 Gate checklists (cross-reference summary)

Gates are derivative — every box reduces to a row above. Tracked operationally via repo slash commands `/gate1` through `/gate5`.

| blueprint_ref | role |
|---|---|
| §13.1 | Gate 1 (week 4) summary checklist — references §7.1 rows. |
| §13.2 | Gate 2 (week 12) summary checklist — references §7.2 rows. |
| §13.3 | Gate 3 (week 22, make-or-break) summary checklist — references §7.3 rows. |
| §13.4 | Gate 4 (week 32) summary checklist — references §7.4 rows. |
| §13.5 | Gate 5 (week 44, pre-submission referee pass) summary checklist — references §7.5 rows. |

---

## Phase position

Per CLAUDE.md §0 the inheritance shifts the project ladder: parent has completed Phase 4 (raw acquisition, 62 datasets) and the structural portion of Phase 5 (43 processed parquet/numpy files plus IO matrices). This repo is currently in **Phase 1 (blueprint extraction)** — this very file. The next deliverable is the **Phase 2 pre-analysis plan** (`docs/pre_analysis_plan.md`, to be git-tagged `pap-v1.0` before any estimation code runs per CLAUDE.md §4–§5). Before drafting the PAP the human must resolve the items in `docs/open_questions.md` (every VERIFY row above plus the two preexisting questions about §3.4 / §9.3 hard-precondition status and the Econometrica-tier journal pivot rule). Phases 4 and 5 are reopened only for the GAP rows above whose remediation is clearly inside this repo's scope (chiefly §6 imputation series and the §5.2.1–§5.2.5 small-tail acquisitions); inherited limitations are acknowledged, not resolved.
