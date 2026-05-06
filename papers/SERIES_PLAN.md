# Three-Paper Series Plan — Strait of Hormuz Closure

> **Subject to revision.** This plan reflects the strategic state at
> Session 7.11 (2026-05-07). Empirical and structural findings can
> shift target journals, scope, and contribution framing. Update this
> file whenever the series strategy materially changes.

The three-paper series exploits a layered division of labour:
**reduced-form daily** (Paper 1) → **reduced-form extended-window with
interpretive layer** (Paper 2) → **structural with welfare counterfactuals**
(Paper 3). Each paper is independently submittable but cites the next
in line.

---

## Paper 1 — Local Projection Evidence (methodology + reduced-form)

| | |
|---|---|
| **Path** | `papers/paper1/` |
| **Working title** | "Chokepoint Shocks and Financial Markets: Local Projection Evidence from the 2026 Strait of Hormuz Crisis" |
| **Sketch** | `papers/paper1/description.md` |
| **Status doc** | `papers/paper1/MANUSCRIPT_STATUS.md` |
| **Target journal** | *Journal of Applied Econometrics* (primary). Secondary: *Journal of Financial Economics*, *Review of Financial Studies*. |
| **State** | Submission-ready draft. PI v2 read-through pending. |
| **Headline result** | Brent $\hat{\beta}_{h=1} = +2.067$ (HAC SE 0.848); 4/4 cross-event sign agreement; 23.6× chokepoint placebo separation. |
| **Acceptance probability (estimate)** | Moderate-to-high at JAE (40–55%) given the methodology contribution and the eight-chokepoint placebo as a transferable validation tool. The reduced-form scope and absence of structural welfare claims are journal-fit features at JAE specifically. |
| **Forward pointer** | Defers structural interpretation of $h=15$/$h=25$ reversals to Paper 3. |

---

## Paper 2 — Extended-Window Empirical Paper (interpretive)

| | |
|---|---|
| **Path** | `papers/paper2/` |
| **Working title** | "Persistence and Reversal in Chokepoint Shock Transmission: Extended-Window Evidence" (working) |
| **Sketch** | `papers/paper2/description.md` |
| **Target journal** | *AEJ:Macroeconomics* (primary). Secondary: *Review of Economic Studies*. |
| **State** | Not started. Awaits Paper 1 in submission and accumulation of post-event data. |
| **Planned contribution** | Re-estimate Family B with extended post-event window (~6–12 months more data than Paper 1's 2026-05-04 cut); document whether the $h=15$/$h=25$ reversals strengthen or attenuate; begin to interpret the policy-response window (SPR/IEA, vessel seizure) as a candidate mechanism. Less aggressive than Paper 3 — no welfare statements. |
| **Acceptance probability (estimate)** | Moderate at AEJ:Macro (30–45%) conditional on the extended-window result preserving the two-period structure. If the reversals attenuate with more data, the paper becomes a "documenting an empirical regularity" paper without the policy-response framing — still publishable but with reduced impact. |
| **Forward pointer** | Defers structural identification, multiplier calibration, and welfare counterfactuals to Paper 3. |

---

## Paper 3 — Structural Multiplier and Welfare (theory + counterfactuals)

| | |
|---|---|
| **Path** | `papers/paper3/` |
| **Working title** | "Optimal SPR Release and Welfare Costs under Chokepoint Uncertainty" (working) |
| **Sketch** | `papers/paper3/description.md` |
| **Target journal** | *Econometrica* (primary). Secondary: *Journal of Political Economy*, *Quarterly Journal of Economics*. |
| **State** | Not started. Requires Phase 7 quantitative model (see `docs/handoff/phase7_quant_model_quickstart.md`). |
| **Planned contribution** | Structural production-network model (FIGARO/TiVA Leontief-stack inheritance from parent repo); chokepoint capacity-constraint identification; SPR/IEA counterfactual welfare; ADCOP-rewiring counterfactual welfare. Theorems 1–3 from blueprint §3 (PI authorship, not agent-drafted). Calibration to Paper 1/2 reduced-form moments. |
| **Acceptance probability (estimate)** | Conditional on Phase 7 quant model producing a clean baseline + at least one counterfactual welfare statement: low-to-moderate at Econometrica (10–20%); moderate at JPE (20–35%). The structural identification strategy is the binding constraint on top-tier acceptance. |
| **Forward pointer** | Final paper of the series. |

---

## Cross-paper dependencies

```
                Paper 1 (reduced-form daily)        ← in submission
                         │
                         ▼ headline moments (β̂_h=1, IRF shape)
                Paper 2 (extended-window)           ← drafting after Paper 1
                         │
                         ▼ revised reduced-form (longer window)
                Paper 3 (structural)                ← needs Phase 7 quant model
```

Paper 1's contributions (freely-accessible PortWatch architecture,
eight-chokepoint placebo, two-period IRF regularity, amendment audit
trail) are the methodological foundation each downstream paper builds
on. The Phase 7 quant model is the binding precondition for Paper 3.

---

## Shared infrastructure

| Resource | Path | Used by |
|---|---|---|
| Pre-analysis plan | `docs/pre_analysis_plan.md` | All three papers |
| Amendments | `docs/pap_amendments.md` (9 amendments) | All three papers |
| Claim catalog | `docs/paper_use_catalog.md` (88 rows) | All three papers |
| Citation provenance | `docs/verification/` (16 files) | All three papers |
| Dashboard (Paper 1) | `papers/paper1/dashboard.html` | Paper 1; Paper 2/3 will get their own |
| Bundle generator | `code/scripts/build_overleaf_bundle.py` | All three papers |
| Lineage discipline | `CLAUDE.md` §13 | All three papers |
| Verifier checks 1–9 | `.claude/agents/verifier-agent.md` | Every commit |

---

## When to update this file

Update `SERIES_PLAN.md` when any of these change:

- Target journal selection for any paper.
- Acceptance-probability estimate (after PI feedback, after referee
  reports, after a strategic-positioning decision).
- Cross-paper dependency structure.
- A new paper enters the series, or one is dropped.
- A paper transitions submission stage (drafting → submitted →
  R&R → accepted/rejected).

This file is the single strategic-summary doc for the series. The
per-paper `description.md` files are operational sketches; this file
is strategic.
