# Provenance: Jordà 2005

- **bibkey**: `jorda2005estimation`
- **citation**: Jordà, Ò. (2005). "Estimation and Inference of Impulse Responses by Local Projections." *American Economic Review* 95 (1): 161–182.
- **url**: https://www.aeaweb.org/articles?id=10.1257/0002828053828518
- **fetch_date**: 2026-05-06
- **snippet**: "Local projections estimate impulse responses directly without inverting an autoregressive model."
- **cited_by**: papers/paper1/latex/sections/identification.tex (§4.2 LP specification method reference)

The paper introduces local projections as a direct, flexible alternative to VAR-based impulse response estimation. The LP estimator regresses $y_{t+h} - y_t$ on $X_t$ and controls for each horizon $h$ separately, avoiding the compounding misspecification of multi-step VAR forecasts. This is the foundational method reference for equation (2) in the identification section.
