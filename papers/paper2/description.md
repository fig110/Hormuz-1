# Paper 2 — Production Network Multipliers and Real Activity

> **Initial sketch — direction may change as empirical results evolve.**

## Working title

"Binding Bottlenecks: Chokepoint Closures, Supply Chain Disruptions,
and the Macroeconomic Multiplier"

## Central question

What is the GDP multiplier of a Hormuz-scale chokepoint closure through
the production network? How does it compare to a supply shock entering
only through oil prices?

## Planned methodology

1. **Leontief IO model** using FIGARO TiVA matrices (inherited: `block_c_network/`)
   — sector-by-sector propagation of tanker transit collapse X_t
2. **Calibration target**: Paper 1 LP-IV Brent β̂ pins the oil price moment
3. **Counterfactual**: simulate 60-day closure at various X_t intensities
4. **Output**: GDP multiplier table by sector and country

## Key dependencies

- Paper 1 LP-IV results (causal financial-market moments) ← available now
- Phase 7 calibration (quant-agent) ← not yet started
- Human sign-off on calibration parameter values (CLAUDE.md §2)

## Status

Phase 7 not started. Awaiting Paper 1 first submission.
