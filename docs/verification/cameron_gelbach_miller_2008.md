# Provenance: Cameron, Gelbach & Miller 2008

- **bibkey**: `cameron_gelbach_miller_2008`
- **citation**: Cameron, A.C., Gelbach, J.B., Miller, D.L. (2008). "Bootstrap-Based Improvements for Inference with Clustered Errors." *Review of Economics and Statistics* 90 (3): 414–427.
- **url**: https://direct.mit.edu/rest/article/90/3/414/57731/Bootstrap-Based-Improvements-for-Inference-with
- **fetch_date**: 2026-05-11
- **snippet**: "We investigate inference using cluster bootstrap-t procedures that provide asymptotic refinement"
- **cited_by**: papers/paper1/latex/sections/identification.tex (§4.4 pooled-cross-event paragraph, Item #2); papers/paper1/latex/sections/appendix_robustness.tex (Table 9 caption — wild-cluster-bootstrap SE primary inference)

The cited paper develops cluster bootstrap-t procedures that provide asymptotic refinement under cluster-robust inference, with explicit small-cluster simulation evidence (G ∈ {5, ..., 30}) showing that standard cluster-robust asymptotic tests over-reject. It is the canonical reference for the unrestricted wild cluster bootstrap implemented in `code/07_readiness/exp10_pooled_cross_event.py`: residuals are scaled by cluster-level weights, the bootstrap design replays the regression with multiplied residuals, and bootstrap-T statistics drive the p-value computation against the original t-statistic.
