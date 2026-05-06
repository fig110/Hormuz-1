# Quick-Start: Phase 7 Quantitative Chokepoint Multiplier Model

> **Direction C** in `PROJECT_HANDOFF.md` §4. Build the Phase 7
> structural model that Paper 3 (target *Econometrica* / *JPE*)
> requires.

---

## Read in order before starting

1. `PROJECT_HANDOFF.md` (repo root)
2. `CLAUDE.md` — full constitution. **Pay particular attention to §2:
   the agent CAN write code for solver, calibration, and counterfactual
   analysis, but CANNOT supply calibration parameter values without PI
   sign-off, and CANNOT author Theorems 1–3 or their proofs.**
3. `docs/blueprint.pdf` — the project specification. Required reading:
   - §3 (chokepoint multiplier theory)
   - §5 (regime classification)
   - §9.3 (calibration moments)
   - The existing reduced-form Family B results from Paper 1 are the
     calibration anchor for the quant model.
4. `papers/SERIES_PLAN.md` — Paper 3 acceptance probability is the
   binding constraint on top-tier journal placement
5. `papers/paper3/description.md` — Paper 3 sketch
6. `code/03_estimate/daily_lp_iv/` — Paper 1's reduced-form estimation
   (the moments to calibrate against)
7. `../../Data/processed/block_c_network/` — inherited Leontief/IO
   stacks from FIGARO and TiVA (parent repo)

> **Note on path conventions.** The Session 7.11 input referenced
> `papers/paper_3_structural/README.md`; the actual path is
> `papers/paper3/description.md`. Use the actual path.

---

## Current state

**Phase 7 has not started.** The blueprint's structural framework
(Theorems 1–3, regime classification, calibration moments using
Paper 2's reduced-form $\hat{\beta}$) is theoretical; no code exists
in `code/04_quantify/` (the directory may even be empty or unborn).

The blueprint already specifies the model structure; the agent's job
is to implement it, not redesign it.

---

## Constraints (HEAVY — read carefully)

1. **CLAUDE.md §2 (Amendment-10 traceability-discipline version)
   applies in full.** The agent has explicit authorization to write
   code for solver, calibration assembly, and counterfactual analysis.
2. **Calibration parameter values are PI-only.** Per CLAUDE.md §2
   point 4: *"Calibration parameter values (Phase 7) are never written
   without PI sign-off."* This is the single PI-only judgment area in
   the agent's scope. The agent prepares a parameter-request table
   and waits for PI input before running the calibrated solver.
3. **Theorems 1–3 are PI authorship.** Per the blueprint's design
   intent, theorem statements and proofs requiring non-mechanical
   reasoning are flagged for PI; the agent scaffolds the logical
   structure but does not author. CLAUDE.md §2 point 3 governs.
4. **Network inputs are inherited, not re-built.** The Leontief
   stack is at `../../Data/processed/block_c_network/`. Do not rebuild
   it from scratch; consume it.
5. **Counterfactuals require policy-relevant assumptions.** Any
   counterfactual scenario (SPR/IEA release, ADCOP rewiring,
   alternative-route capacity) requires PI input on the assumed
   intervention parameters. Do not invent.

---

## First 5 tasks (in order)

**Task 1 — Build `code/04_quantify/` with subdirectories.** Structure:

```
code/04_quantify/
  solver/
    equilibrium.py            ← regime-dependent network model with
                                chokepoint capacity constraint
    state_space.py            ← state variables, decision rules
    boundary_conditions.py    ← regime-classification boundaries (§5)
  calibration/
    moments.py                ← Paper 1/2 reduced-form moments to match
    parameter_table.md        ← REQUEST DOC for PI-supplied values
    estimate.py               ← any agent-estimable parameters
  counterfactuals/
    spr_iea.py                ← SPR/IEA release counterfactual
    adcop_rewiring.py         ← Abu Dhabi Crude Oil Pipeline expansion
    placeholder_other.py      ← scaffolding for future scenarios
  output/
    baseline/                 ← calibrated equilibrium result
    counterfactuals/          ← per-scenario welfare statements
```

Add `code/04_quantify/README.md` documenting the workflow:
solver → calibration request → PI input → calibrated baseline →
counterfactuals.

**Task 2 — Implement the equilibrium solver.** Code only — no
calibrated parameter values yet. Follow blueprint §3 mathematics
exactly. The solver should:

  - Take Leontief matrix $L$ from inherited
    `../../Data/processed/block_c_network/leontief_eu27.parquet`.
  - Take chokepoint capacity constraint $\bar{q}_t$ as a parameter.
  - Solve for equilibrium price vector $p^*$ and quantity vector $q^*$
    satisfying market clearing + capacity constraint per blueprint §3.
  - Return regime classification (binding vs slack) per §5 mapping.

Document every assumption inherited from the blueprint as a comment.
Do not author theorems; the solver is the implementation of theorem
results, not the derivation.

**Task 3 — Document calibration parameter requirements.** Write
`code/04_quantify/calibration/parameter_table.md` with three columns:

  - **PI-supplied:** parameters that require PI judgment (e.g., elasticity of
    substitution σ, regime-boundary thresholds, demand-side
    behavioural parameters).
  - **Data-estimated:** parameters that can be estimated from data the
    repo already has (e.g., baseline transit capacity from PortWatch,
    pre-event price means from FRED Brent).
  - **Literature-standard:** parameters with citations to standard
    values (e.g., consumer discount rate, oil-share-of-GDP per
    Hamilton 1983 or follow-up).

For PI-supplied items, the table includes a brief reasoning column
showing why the agent cannot estimate the value autonomously. For
literature-standard items, the citation must already exist in
`docs/verification/` or be queued for provenance creation.

**Task 4 — Surface to PI: parameter table requesting calibration
values.** Wait for PI input. Format the request as a session reply
item: "PI input requested on N parameters" with the table inline.

**Task 5 — After PI provides calibration values: run baseline,
SPR/IEA, ADCOP.** Execute in order:

  - **Baseline:** the calibrated equilibrium replicating Paper 1's
    moments. Output `output/baseline/equilibrium.parquet` with
    `.lineage.yaml`.
  - **SPR/IEA counterfactual:** equilibrium under counterfactual
    capacity expansion mimicking SPR/IEA coordinated release.
    Output a welfare-difference statement (e.g., "SPR coordinated
    release in scenario X recovers Y% of Hormuz-closure consumer
    surplus loss").
  - **ADCOP rewiring counterfactual:** equilibrium under counterfactual
    pipeline-route expansion (Abu Dhabi Crude Oil Pipeline).
    Output a welfare-difference statement.

Each counterfactual gets its own subdirectory with parquet output,
welfare CSV, and `.lineage.yaml` sidecar.

---

## What success looks like

The Phase 7 quant model produces:

- A **calibrated baseline** matching Paper 1/2 reduced-form moments
  within target tolerance.
- An **SPR counterfactual welfare statement** (expressed in
  consumer-surplus or compensating-variation terms per the blueprint).
- An **ADCOP counterfactual welfare statement** (likewise).
- **Full lineage** for each output: every parquet has a `.lineage.yaml`
  sidecar listing input artifacts and code commit SHA.

Paper 3 then has its empirical anchor: the structural multiplier as a
calibrated object with welfare counterfactuals attached.

---

## Surface to PI before proceeding when…

- **Any calibration value is needed.** The agent does not write
  calibration values — surface the parameter table and wait.
- **Any structural assumption requires choosing between alternative
  theory specifications.** The blueprint may underspecify some
  modelling choices (e.g., which Cournot/Bertrand assumption applies
  to the supply side); PI judgment.
- **Any counterfactual requires policy-relevant assumptions.** SPR
  release size, ADCOP capacity expansion magnitude, post-2026
  geopolitical persistence — all PI input required.
- **Any theorem statement is needed.** Theorems 1–3 are PI authorship
  per blueprint design intent. The agent scaffolds the logical
  structure (assumptions → claim → what would need to be established);
  PI authors.
- **Any unexpected convergence failure** in the solver. Could indicate
  a bug, a numerical issue, or a deeper specification problem; PI
  judgment on how to diagnose.
- **Any disagreement between calibrated baseline and Paper 1/2 reduced
  form moments.** If the calibrated model can't match the empirical
  $\hat{\beta}$, that's a finding (or a bug); PI judgment on whether
  to revise the model, the calibration, or the moments-to-match.

---

## Out-of-scope for this direction

- **Drafting Paper 3.** The quant model is Paper 3's prerequisite; once
  the model produces baseline + counterfactual welfare statements,
  Paper 3 drafting is a separate direction (not yet scoped in a
  quickstart).
- **Authoring Theorems 1–3.** PI-only.
- **Re-deriving the blueprint's theory.** The blueprint is the spec;
  the agent implements, not redesigns.
