# Flagship — Current State Index

- **Scope**: `flagship`
- **Index date**: 2026-06-02
- **Purpose**: a navigation document for a fresh research-lead instance. References the existing Phase-* reports by path and section; does **not** duplicate their content. The Phase-* reports remain the authoritative records of their findings.

---

## §1. Project identity

This repository is the single-flagship pivot of a former three-paper series, targeting **AEJ:Macroeconomics**. The flagship is a cross-sectional dose-response identification of the maritime-chokepoint supply shock created by the 28 February 2026 closure of the Strait of Hormuz. The locked empirical panel is **nine commodity price series** (Brent, WTI, diesel, Henry Hub, TTF [roll-clean Jun-2026 contract], JKM [naive continuous, ROLL-UNVERIFIED], CBOT wheat, iron-ore, COMEX gold). Fertilizer (urea, ammonia) and naphtha are documented out-of-panel for cause; the locked panel is what backs all empirical claims. The frozen single-asset Paper 1 (`papers/paper1/`) is read-only and folded into the flagship as the motivating time-series case. Governance: CLAUDE.md (root), with §15 the flagship-fork protocol.

---

## §2. Empirical pillars

| Pillar | Headline finding | Where it lives | Backing artifacts | Inference status | Load-bearing? |
|---|---|---|---|---|---|
| **Cross-sectional dose-response (real)** | STRONG under all three primary-sourced share definitions. β=+0.4074 (s_consumption), +0.2719 (s_seaborne), +0.3324 (s_central). Sign-consistent; CI excludes zero in every definition. | `papers/flagship/PHASE3_REAL.md` §1, §2, §4 | scripts: `code/08_cross_commodity/exposure_shares_real.py`, `code/08_cross_commodity/estimate_real.py`. Tables: `code/08_cross_commodity/outputs/table_real_cross_section.csv`, `regression_real_s_consumption.txt`, `regression_real_s_seaborne.txt`, `regression_real_s_central.txt`, `table_real_definition_sensitivity.csv`, `table_real_flagged_swing.csv`, `exposure_shares_real.csv`. Figures: `fig_real_doseresponse_s_consumption.pdf`, `fig_real_doseresponse_s_seaborne.pdf`, `fig_real_doseresponse_s_central.pdf` | Webb-6 wild-cluster bootstrap (J=9, B=10000, seed=20260501); WCR refinement via `wildboottest` external | LOAD-BEARING (paper §4.1 headline) |
| **Within-commodity gas placebo** | STRONG. HH +0.07%, TTF (roll-clean) +41.57%, JKM (naive) +34.14%. TTF − HH = +41.5 pp; JKM − HH = +34.1 pp. | `papers/flagship/PHASE3_REAL.md` §1; gas placebo line | `code/08_cross_commodity/outputs/gas_placebo_real.csv`, `fig_real_gas_placebo.pdf` | Fact of data (Δlog computed from pre-anchor/event-window means) | LOAD-BEARING (paper §4.2 identification defence) |
| **Term-structure / convenience-yield (Phase 4)** | YES. Backwardation intensifies dramatically: Brent Δpeak=+$9.14, WTI Δpeak=+$11.68 vs ≈+$0.8 pre-anchor. Partial reversal on the 2026-03-11 IEA-release day (Brent −$4.74 from peak; WTI −$6.31). TTF directionally consistent at smaller magnitude. | `papers/flagship/PHASE4_TERM_STRUCTURE.md` §1, §3 | scripts: `code/01_acquire/fetch_phase4_term_structure.py`, `code/08_cross_commodity/estimate_phase4_term_structure.py`. Tables: `code/08_cross_commodity/outputs/table_phase4_term_structure_event_study.csv`, `table_phase4_term_structure_dose_response.csv`. Figure: `fig_phase4_term_structure.pdf`. Raw: `data/raw/wti_term_structure_daily.parquet`, `data/raw/ttf_term_structure_daily.parquet`, `data/raw/brent_term_structure_daily.parquet` (pre-existing) | Fact of data (spread differentials at calendar windows) | LOAD-BEARING (paper §4.3) |
| **Gold non-result (mechanism)** | Gold post-Hormuz behaviour is monetary-policy-driven, not Hormuz-flow-driven; safe-haven channel did not engage as expected. | `papers/flagship/PHASE0_VERIFICATION.md` Claim 1; `docs/verification/morgan_stanley_gower_gold_2026.md` | Provenance file with ≤15-word Gower mechanism snippet; `gold_daily_comex` raw series; Phase 3 panel row | Fact of data + primary-source MS Insights citation (mechanism-confirmed) | LOAD-BEARING (gold is the s=0 anchor that disciplines the dose-response interpretation) |
| **Inference audit (wild-cluster bootstrap)** | VERIFIES with refinement. Implementation bit-correct vs CGM 2008 WCU; external `wildboottest` (Roodman 2019 / MacKinnon-Webb) agrees on t-statistics exactly. Under recommended WCR variant, p-values tighten across all three definitions (p ≤ 0.0087 vs WCU p ≤ 0.0375). Null-DGP rejection rate 7.6% (within [2%, 10%] tolerance band). | `papers/flagship/PHASE3_INFERENCE_AUDIT.md` §A1-§A6 | scripts: `code/scripts/audit_wild_cluster.py`, `code/07_readiness/wild_cluster.py` (additive sibling). Tables: `code/08_cross_commodity/outputs/audit_wild_cluster_real.csv`, `audit_wild_cluster_null_sim.csv` | Bootstrap (10000) + null simulation (1000 reps, B=999) + external cross-check | LOAD-BEARING (justifies WCR as the paper headline inference) |
| **Structural overlay (part 1)** | MATCHES the two calibration targets exactly (β, Brent Δpeak spread). Implied convenience yield: Brent total ψ at event peak = **+71.7 pp annualised** (baseline 20 pp + Δ +51.7 pp). WTI spread OOS-style fit misses by 5.5× (Cushing premium not captured); TTF cross-section residual +13 pp (no Europe-LNG term). | `papers/flagship/PHASE5_STRUCTURAL.md` §1-§6 | scripts: `code/09_structural/MODEL_SPEC.md`, `assemble_inputs.py`, `model.py`. Tables: `code/09_structural/outputs/calibration_parameters.csv`, `structural_objects.csv`, `spread_fit.csv`, `scatter_overlay.csv`. Figures: `fig_structural_scatter_overlay.pdf`, `fig_structural_spread_fit.pdf`. Inputs: `code/09_structural/inputs/calibration_inputs.csv` | Model-implied (single-period calibration, Considine 1997 / AK 2010 anchors) | LOAD-BEARING (convenience-yield interpretation in §5) |
| **Structural overlay (part 2) — channel decomposition** | (θ, λ) IDENTIFIED at three-moment system. Headline (f_restore=0.44): θ=+0.7138, λ=+0.0974, η_S=+1.8206. **Decomposition: 96.2 % continuous channel / 3.8 % binding-constraint channel.** ≥ 84 % continuous-channel share under any defensible mapping in [0.22, 0.50]. Pure-binding extreme ruled out. | `papers/flagship/PHASE5_STRUCTURAL_PART2.md` §1-§8 | scripts: `code/09_structural/MODEL_SPEC_PART2.md`, `model_part2.py`. Tables: `code/09_structural/outputs/calibration_parameters_part2.csv`, `decomposition_per_commodity.csv`. Figures: `fig_part2_decomposition.pdf`, `fig_part2_sensitivity.pdf` | Model-implied (two-period just-identified system; IEA-release moment as identifying instrument) | LOAD-BEARING (paper §5.2 counterfactual decomposition) |

---

## §3. Locked decisions and their rationale

| Decision | Status | Rationale / pointer |
|---|---|---|
| **Locked panel of nine series** | LOCKED 2026-06-01 (closing session) | Agent-side acquisition exhausted; fertilizer (urea / ammonia) and naphtha out-of-panel for cause. See `PHASE1_ACQUISITION.md` §2.1c (naphtha — EIA v2 does not carry it), §2.1c1 (CME UFE/AMMF — Akamai IP block from agent network), §2.2 status table. |
| **Headline share definition: s_consumption** | LOCKED 2026-06-02 | Cleanest economic interpretation; β-ordering across the three definitions is mechanically driven by share-scaling, not a discretionary choice. See `PHASE3_REAL.md` §9 PI items + `MODEL_SPEC.md` §4. |
| **Paper framing: §4.1 full-panel dose-response headline; §4.2 gas placebo as identification defence; §4.3 term-structure** | LOCKED 2026-06-02 | The reduced-form scatter sells the paper; the gas placebo anticipates the macro-co-movement referee challenge (HH ≈ 0 rules it out); the term-structure is the structural-consistency check. See `PHASE3_REAL.md` §9; `PHASE4_TERM_STRUCTURE.md` §7. |
| **Wild-cluster headline inference: WCR p-values via `wildboottest`** | LOCKED 2026-06-01 (audit) | WCR is the CGM 2008-recommended variant at small J. WCR p ≤ 0.0087 across all three definitions; β / SE / t / 95 % CI unchanged from `PHASE3_REAL.md` §1. See `PHASE3_INFERENCE_AUDIT.md` §A4. |
| **Structural calibration: f_restore = 0.44 central; ≥ 84 % continuous channel under any defensible mapping** | LOCKED 2026-06-02 (part 2) | 400 mb / 90 days / 10 mb/d disruption (IEA OMR Mar-2026 denominator). Sensitivity bracket [0.22, 0.50] reported. See `PHASE5_STRUCTURAL_PART2.md` §2, §4. |
| **Gold mechanism: monetary-policy channel, not safe-haven channel** | LOCKED 2026-06-01 (closing session) | MS Insights / Gower 2026-05-05 article carries the load-bearing snippet ("Gold's sensitivity to monetary policy has taken over as the key price driver"). The −14.5 % kill-list magnitude is PARTIAL (matches "over 13 %" / "17 %" secondary reports, not the exact figure); mechanism confirmed. See `docs/verification/morgan_stanley_gower_gold_2026.md`. |
| **No AI-use disclosure** | PI decision, recorded | The session-prompt explicitly states "no AI-use disclosure (PI decision)" — AI used as a verified-output tool under PI proofreading; not disclosed per PI policy and no AEA / journal requirement breached. This is a PI judgement call recorded for the next agent's awareness; do not re-litigate. |
| **No Phase 5 part 3 this cycle** | DEFERRED | Channel proliferation (Brent-WTI Cushing channel, Europe-LNG-premium term, multi-period dynamics) is out-of-scope for the current submission cycle. The WTI spread miss and TTF residual stand as documented limitations. See `PHASE5_STRUCTURAL_PART2.md` §10. |

---

## §4. Documented limitations (paper acknowledges honestly)

| Limitation | Where documented | Reading for the paper |
|---|---|---|
| **WTI Cushing-spread amplification not Hormuz-attributable.** WTI peak Δspread = +$11.68/bbl exceeds Brent +$9.14 despite s_WTI = 0.05 ≪ s_Brent = 0.20. Phase 5 model undershoots by 5.5×. | `PHASE4_TERM_STRUCTURE.md` §4 + `PHASE5_STRUCTURAL.md` §4.3 | Footnote in §4.3 and §5.2: WTI is a US-domestic delivery-point story; cross-section retains it for completeness but the term-structure response includes the Cushing premium documented in Phase 0 (`eia_brent_wti_q1_2026.md`, spread $4 → $25 over Q1 2026). Cross-section β is *not* WTI-driven (LOO drop moves β by ≤ 2.6 %). |
| **TTF +13 pp cross-section residual** (empirical +41.6 %, model +28.4 %) is the largest single-commodity miss. Reflects the lack of a TTF-specific Europe-LNG-premium term. | `PHASE5_STRUCTURAL.md` §4.1, §8 | Footnote in §5.1: model has a single channel scaled by `s_c · X_t`; TTF response exceeds it. Not a model failure; cost of having one channel rather than commodity-specific channels. |
| **JKM ROLL-UNVERIFIED** (naive continuous series; no free fixed-month JKM resolvable). Impact on β by LOO is ≤ 7.4 %. | `PHASE1_ACQUISITION.md` §9.4 + `PHASE3_REAL.md` §8 | Footnote in §3 (Data) and §4.1: explicit ROLL-UNVERIFIED caveat with the ≤ 7.4 % LOO bound; cited against PHASE1_ACQUISITION §9.4. |
| **Commodity-invariant decomposition** (96.2 % / 3.8 % for every non-zero-exposure commodity) is a *property of the model spec* (both channels linear in `s_c`), not a finding. | `PHASE5_STRUCTURAL_PART2.md` §5, §9 | Sentence in §5.2: "the model attributes the same continuous-vs-binding split to every commodity; this is a mechanical consequence of both channels entering linearly in `s_c`." |
| **λ sign-flips negative under conservative IEA-release mappings** (f_restore ≤ 0.43). Binding-constraint channel bounded at zero under conservative reading. | `PHASE5_STRUCTURAL_PART2.md` §4 | Reported as "≥ 84 % continuous channel under any defensible mapping" — the conservative-mapping result strengthens the substantive reading (the binding-constraint channel is at most small, and possibly zero). |
| **Three Phase 0 "CONFIRMED"s upgraded to true-primary in Phase 1**: IEA OMR Mar-2026 PDF, IEA GMR Q2-2026 PDF, MS Insights / Gower 2026-05-05 article (all directly fetched and committed / sha256-anchored). The remaining Phase 0 claims still rest on the documented-but-non-paywalled status they had at Phase 0 verification time. | `PHASE1_ACQUISITION.md` §3.1, §3.2; `docs/verification/iea_omr_march_2026.md`, `iea_gmr_q2_2026.md`, `morgan_stanley_gower_gold_2026.md` | The two IEA PDFs (`data/raw/F/iea_omr_march_2026.pdf` SHA-256 `938c…`, `iea_gmr_q2_2026.pdf` SHA-256 `4b90…`) are committed at primary status. The MS Gower article is anchored to the publicly accessible MS Insights URL. No further Phase 0 upgrades pending. |

---

## §5. Open items deferred but not closed

| Item | Status | Where to find it |
|---|---|---|
| **PI may pursue manual urea / ammonia CME settlement downloads.** Agent-side acquisition is closed (CME IP-blocked from agent network); PI's institutional network can in principle reach the CME settlement pages but no manual download has been provided. The locked panel stands without these; the items are functionally closed. | EFFECTIVELY CLOSED (agent-side); held theoretically | `PHASE1_ACQUISITION.md` §2.1b, §2.1c1, §2.2 (status table rows 10, 11) |
| **Pre-§15.4 catalog row retroactive scope-tagging.** The catalog contains many rows (mostly pre-pivot Paper-1 rows) that pre-date the §15.4 scope-tagging discipline. Tagging them retroactively is a separate scoped operation that has been deferred across several sessions and remains deferred. **Out of scope for this consolidation.** | DEFERRED (cross-session) | `CLAUDE.md` §15.4; `docs/paper_use_catalog.md` (the pre-§15.4 rows lack a `scope` column and instead start with `claim_id`) |
| **MS Gower underlying Research note** (the institutional MS Research note `7275232` cited by the public MS Insights piece) is not retrievable — Sharif has no Bloomberg / Refinitiv / CapitalIQ access. The mechanism is captured from the public MS Insights piece (≤15-word snippet committed); the specific −14.5 % kill-list magnitude remains PARTIAL. | EFFECTIVELY CLOSED | `docs/verification/morgan_stanley_gower_gold_2026.md` |
| **Naphtha via paid feeds** (Platts / Argus / ICE) remains an option if PI later approves a paid feed. Without that, naphtha stays out-of-panel. | EFFECTIVELY CLOSED (agent-side); held theoretically | `PHASE1_ACQUISITION.md` §2.1c, §2.2 (row 12) |
| **Phase 5 part 3 channel additions** (Brent-WTI Cushing channel, Europe-LNG-premium term, multi-period dynamics, robustness across s_seaborne / s_central). | DEFERRED (out-of-scope this submission cycle) | `PHASE5_STRUCTURAL_PART2.md` §10 |

---

## §6. Pointer for when new analysis resumes

A fresh research-lead session should read these in order:

1. `CLAUDE.md` (root) — full session-start checklist, §15 flagship-fork protocol.
2. This document (`CURRENT_STATE.md`) — the index.
3. The relevant Phase-* report for the specific question (see §2 pillars table).
4. The catalog row for any artifact being touched (`docs/paper_use_catalog.md`).
5. The lineage sidecar for any artifact being read (every artifact under `code/08_cross_commodity/outputs/` and `code/09_structural/outputs/` carries a `.lineage.yaml` next to it).

For specific entry points by question:
- **Empirical results question** → §2 pillars table, then the named PHASE\*.md.
- **Inference / robustness question** → `PHASE3_INFERENCE_AUDIT.md` + `PHASE3_REAL.md` §1.
- **Structural / convenience-yield question** → `PHASE5_STRUCTURAL.md` (part 1), then `PHASE5_STRUCTURAL_PART2.md` (channel decomposition).
- **Data / panel composition question** → `PHASE1_ACQUISITION.md` (especially §1 inventory and §2 surface-and-stops).
- **Phase 0 claim validation question** → `PHASE0_VERIFICATION.md` + `docs/verification/<bibkey>.md`.
- **Anything not covered above** → ask the PI; this index does not speculate on future work scope.

Do not start new analysis without an explicit session prompt from the PI specifying its scope and surface-and-stop conditions.

---

## §7. Catalog hygiene report (this session)

Audit of `docs/paper_use_catalog.md` performed 2026-06-02. Findings:

| Check | Result | Action |
|---|---|---|
| Duplicate `claim_id` (excluding markdown table-header rows) | none | — |
| Duplicate `supporting_artifact_id` (excluding header rows / placeholders / shared upstream artifacts) | the X_t artifact `transit_collapse_intensity_daily` legitimately backs multiple claims (1 flagship + 1 pre-§15.4 paper1 row); other duplicates are confined to pre-§15.4 rows and are out-of-scope per the consolidation prompt | none required |
| `flagship_*` claim_ids missing `scope: flagship` tag | 0 of 57 flagship rows missing the tag | none required |
| Flagship-scope rows with missing artifact files | 0 broken; 3 rows (`flagship_urea_egypt_daily`, `flagship_ammonia_me_daily`, `flagship_naphtha`) carry `(not produced — surface-and-stop)` as `artifact_path` by design with `status: pending` — these are the documented SAS placeholders, not broken lineage | none required (the SAS rows are the documentation mechanism) |
| Preliminary Phase 3 catalog rows superseded by REAL Phase 3 artifacts | 12 rows superseded but not deleted | **APPLIED**: status updated `exploratory` → `superseded` on all 12 rows with cross-reference to the replacing `flagship_real_*` row in the notes column. Underlying artifacts remain on disk for audit trail per CLAUDE.md §15.2. |
| Pre-§15.4 catalog rows lacking the `scope` column | many (the Paper-1 era catalog rows pre-date §15.4) | **OUT OF SCOPE this session** per prompt — deferred to a separate dedicated migration. |

The 12 `status` updates landed in this commit. No row deleted; no pre-§15.4 row touched.

**Catalog hygiene verdict: CLEAN** (modulo the documented out-of-scope pre-§15.4 migration).

---

## §8. Lineage audit report (this session)

Audit of every figure and table referenced in §2's empirical-pillars table, performed 2026-06-02 via `python3 -c <inline-audit-script>` reading `.lineage.yaml` sidecars across `code/08_cross_commodity/outputs/`, `code/09_structural/outputs/`, `code/09_structural/inputs/`. The sidecar index built across the repo found 110 unique `artifact_id`s — every upstream reference in every audited sidecar resolved to one of them.

| Artifact (path relative to repo) | Kind | File exists? | Sidecar exists? | Upstreams resolve? | Verdict |
|---|---|:---:|:---:|:---:|:---:|
| `code/08_cross_commodity/outputs/fig_real_doseresponse_s_consumption.pdf` | figure | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/fig_real_doseresponse_s_seaborne.pdf` | figure | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/fig_real_doseresponse_s_central.pdf` | figure | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/fig_real_gas_placebo.pdf` | figure | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/fig_phase4_term_structure.pdf` | figure | YES | YES | YES | PASS |
| `code/09_structural/outputs/fig_structural_scatter_overlay.pdf` | figure | YES | YES | YES | PASS |
| `code/09_structural/outputs/fig_structural_spread_fit.pdf` | figure | YES | YES | YES | PASS |
| `code/09_structural/outputs/fig_part2_decomposition.pdf` | figure | YES | YES | YES | PASS |
| `code/09_structural/outputs/fig_part2_sensitivity.pdf` | figure | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/table_real_cross_section.csv` | table | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/table_real_definition_sensitivity.csv` | table | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/table_real_flagged_swing.csv` | table | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/gas_placebo_real.csv` | table | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/regression_real_s_consumption.txt` | table | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/regression_real_s_seaborne.txt` | table | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/regression_real_s_central.txt` | table | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/table_phase4_term_structure_event_study.csv` | table | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/table_phase4_term_structure_dose_response.csv` | table | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/audit_wild_cluster_real.csv` | table | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/audit_wild_cluster_null_sim.csv` | table | YES | YES | YES | PASS |
| `code/09_structural/outputs/calibration_parameters.csv` | table | YES | YES | YES | PASS |
| `code/09_structural/outputs/structural_objects.csv` | table | YES | YES | YES | PASS |
| `code/09_structural/outputs/spread_fit.csv` | table | YES | YES | YES | PASS |
| `code/09_structural/outputs/scatter_overlay.csv` | table | YES | YES | YES | PASS |
| `code/09_structural/outputs/calibration_parameters_part2.csv` | table | YES | YES | YES | PASS |
| `code/09_structural/outputs/decomposition_per_commodity.csv` | table | YES | YES | YES | PASS |
| `code/08_cross_commodity/outputs/exposure_shares_real.csv` | table | YES | YES | YES | PASS |
| `code/09_structural/inputs/calibration_inputs.csv` | table | YES | YES | YES | PASS |

**Lineage audit verdict: ALL CLEAN — 28 / 28 PASS.** Every figure / table referenced in §2 exists on disk, carries a `.lineage.yaml` sidecar with a parseable `artifact_id`, and every `upstream_artifact_id:*` reference inside those sidecars resolves to another sidecar present on disk. No dangling references, no missing files, no broken upstream chains.

---

## §9. Surface-and-stop status (this session)

None fired. Catalog hygiene + lineage audit + index-build completed clean.
