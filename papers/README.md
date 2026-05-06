# Binding Bottlenecks — Paper Program

Three papers emerge from this research program. All descriptions below are
**initial sketches**; research direction evolves as empirical results land.

---

## Paper 1 — Financial Market Responses to Chokepoint Disruption
`papers/paper1/`

**Working title:** "Chokepoint Shocks and Financial Markets: LP-IV Evidence from the
2026 Strait of Hormuz Crisis"

**Core result:** LP-IV estimation identifies a +2.07% Brent crude response per unit of
PortWatch transit collapse intensity at h=1 trading day (95% CI [+0.51, +3.63]).
Five additional outcomes (OVX, VIX, MOVE, STOXX 600, EUR/USD) respond in
blueprint-expected directions. Cross-event consistency holds across 4 chokepoint
events (Suez 2021, BAM 2024, RU-UA 2022, Hormuz 2026).

**Target:** Journal of Financial Economics or Review of Financial Studies.

**Status:** Empirics complete (Sessions 4.14–5.7). Writing in progress.

---

## Paper 2 — Production Network Multipliers and Real Activity
`papers/paper2/`

**Working title:** "Binding Bottlenecks: Chokepoint Closures, Supply Chain
Disruptions, and the Macroeconomic Multiplier"

**Core result (planned):** IO/Leontief production network model yields sector-specific
GDP multipliers for Hormuz-type chokepoint closure. Uses FIGARO TiVA matrices
(inherited from parent repo). Quantifies €-billion real activity loss per unit
transit collapse.

**Target:** American Economic Review or Quarterly Journal of Economics.

**Status:** Phase 7 (quantification) not yet started. Empirical foundation from
Paper 1 provides the causal financial-market moments to calibrate.

---

## Paper 3 — Energy Security Policy and Welfare
`papers/paper3/`

**Working title:** "Optimal SPR Release and Welfare Costs under Chokepoint
Uncertainty"

**Core result (planned):** Structural model (building on Paper 2 network) evaluates
SPR release timing against counterfactual Brent trajectory. Distributional welfare
analysis using EUROSTAT household budget shares.

**Target:** Review of Economic Studies or AEJ: Macroeconomics.

**Status:** Requires Paper 2 calibration + welfare module. Deferred to Phase 8+.

---

## Shared infrastructure

- `results/exploratory/` — all current artifacts (locked figures, LP-IV parquets)
- `docs/pre_analysis_plan.md` — frozen PAP v1.0
- `docs/pap_amendments.md` — Amendments 1–9
- `docs/paper_use_catalog.md` — claim→artifact registry
- `papers/paper1/dashboard.html` — traceable claim map (Paper 1)
