# Open Questions — Pre-PAP-v1.0

> **Archived 2026-05-05; resolutions in `docs/pap_decisions.md` and Amendment 1.** Original Session 0 file preserved unchanged below for the historical record.

These items must be resolved by the human PI before `docs/pre_analysis_plan.md` is git-tagged `pap-v1.0`. They block PAP freeze. Each VERIFY row below is sourced from `docs/blueprint_map.md`; the two preexisting questions (A) and (B) are policy decisions stated by the human in the Session 0 brief.

The agent does not propose answers to these questions (CLAUDE.md §2 — calibration values, identification narrative, headline framing, and journal-tier decisions are not agent-producible). The agent's role here is to surface them and stop.

---

## A. Hard-precondition status of §3.4 / §9.3

Are the following two items **hard preconditions** for proceeding past Phase 6 (Decision gate 3, week 22), or are they **targets to attempt and report**?

1. The §3.4 cross-sectional heterogeneity defense (Defense 1: granular sectoral identification with significant negative δ₁ on σ_eff, blueprint §3.5 / §4.4).
2. The §9.3 headline structural number (a specific magnitude such as "the chokepoint multiplier in the binding regime is 4.2× the Hulten–Domar approximation").

This determines week-22 decision-gate behavior: if hard precondition, gate failure forces a rescope to AEJ:Macro tier or a pivot of the contribution (per blueprint §13.3); if target-to-report, a null finding is itself publishable and the project continues to counterfactuals.

**Required from human:** binary decision per item, with rationale logged.

## B. Journal-tier pivot rule

Blueprint §1.1 targets *Econometrica* with *JPE* as backup. §9.4 admits the modal outcome without recommended cuts is an R&R at *JME*, *RES*, or *AEJ:Macro*. The PAP must commit ex ante to a pivot rule:

- If headline results land at AEJ:Macro / RES tier (i.e., gate 3 passes some but not all five items in §13.3), do we **pivot the framing/contribution** to that tier and submit there in week 48, or **hold and resubmit** to *Econometrica* / *JPE* with revisions?

**Required from human:** pivot rule stated as a decision tree, registered in PAP §1.

---

## C. VERIFY items from the blueprint map

These are points where the blueprint is silent or ambiguous and a human decision is required before specifications can be locked.

### C1. Headline outcome variable list y_{t+h} (blueprint §4.2)

Blueprint §5.2.2 references Bundesbank WAI, Eurostat IPI, and STOXX 600 as macro outcome candidates, but does not enumerate the complete set of outcome series for the headline LP-IV table. Candidates include: Brent log-return, OVX, VIX, EU nat gas, HICP YoY, EA inflation expectations, sectoral IPI by NACE, sovereign CDS, equity index. The PAP must list which y_{t+h} appear in the headline table vs. robustness appendix, and at which horizons h.

**Required from human:** explicit headline outcome list with horizons.

### C2. Global financial-cycle proxy (blueprint §4.2 W_{t−k})

Blueprint §4.2 specifies controls W include "global financial-cycle proxy" without naming the series. Standard candidates: Miranda-Agrippino–Rey (2020) GFCy index, BIS dollar credit, GSCI commodity index, broad dollar index DXY.

**Required from human:** named series with public source.

### C3. Calibrated transit-volume threshold for Prediction 3 regime classification (blueprint §3.5)

> "Episodes where transit volumes drop below a calibrated threshold should produce IRFs proportional to C^cp_i, not λ_i alone."

Blueprint does not specify the threshold value or the calibration procedure. This is bound up with the §7.3 wk16 calibration document.

**Required from human:** threshold definition rule (e.g., "transits < X% of trailing-365-day mean" with X chosen to maximize discriminative power on the calibration sample) — *not* a numerical value (calibration values are agent-prohibited per CLAUDE.md §2).

### C4. SPR / strategic-stocks frequency (blueprint §5.2.5)

Blueprint says SPR is "EIA, real-time public" but does not specify whether the §4.4 D3 intra-day window argument and the §7.4 wk28 SPR/IEA counterfactual require daily, weekly, or monthly SPR data. EIA publishes weekly (`master_block_a_weekly.parquet`).

**Required from human:** confirmation that EIA weekly is sufficient; or, if daily is required, sourcing decision.

### C5. Substitution-elasticity source vintage and variable mapping (blueprint §5.2.4)

Blueprint cites Atalay (2017 *AEJ Macro*) replication files, Hassler–Krusell–Olovsson (2021 *JPE*) calibration, and meta-analytic priors but does not specify exact vintages, variables, or how the three are combined into σ_eff_i for each ICIO sector. This is partly a calibration question (§7.3 wk16) and partly a pre-PAP definition question.

**Required from human:** named source vintages and an aggregation rule. Calibration *values* themselves remain a Team 3 deliverable (forbidden to agent).

### C6. BCTI training window (blueprint §6.2.1)

Blueprint specifies 2018–2023 as the training window only for BDTI; it is silent on whether BCTI uses the same window or a different one (BCTI may have different archived-data availability).

**Required from human:** explicit BCTI training window.

### C7. Subjective energy poverty module vintage (blueprint §5.2.6)

Eurostat EU-SILC ad-hoc modules vary by year. Blueprint does not specify which module(s) feed the subjective energy-poverty dimension.

**Required from human:** module vintage(s) and variable list. May be deferred if EU-SILC access is itself deferred to revision.

### C8. Composition of the 30+ robustness battery (blueprint §7.4 wk26 / §13.4)

Blueprint specifies "30+ specifications including the three imputation-protocol forms (§6.4)" but does not enumerate the remaining 27+. Standard candidates: alternative lag length P, alternative weak-IV thresholds (τ = 5% vs. 10%), alternative sample windows, alternative outcome transformations (log vs. level, YoY vs. MoM), alternative control sets, alternative country panels, alternative IO matrix vintage (ICIO 2020 vs. 2022 vs. ADB), alternative AIS triangulation source weighting, etc.

**Required from human:** ex-ante list of robustness specifications with brief rationale per item, registered in PAP appendix.

---

## D. Process

1. Human reviews each item (A, B, C1–C8) and writes resolutions into `docs/pap_decisions.md` (the existing decisions ledger) with timestamp and rationale per CLAUDE.md §5.
2. PAP draft is updated to reflect every resolution.
3. Once zero VERIFY markers remain in the PAP and the open-questions ledger is closed, the PAP is git-tagged `pap-v1.0` and Phase 6 (estimation) becomes available per CLAUDE.md §4.

No estimation code may be written before this gate passes.
