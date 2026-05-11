# Provenance: Driscoll & Kraay 1998

- **bibkey**: `driscoll_kraay_1998`
- **citation**: Driscoll, J.C., Kraay, A.C. (1998). "Consistent Covariance Matrix Estimation with Spatially Dependent Panel Data." *Review of Economics and Statistics* 80 (4): 549–560.
- **url**: https://direct.mit.edu/rest/article/80/4/549/57104/Consistent-Covariance-Matrix-Estimation-with
- **fetch_date**: 2026-05-11
- **snippet**: "standard error estimates that are robust to very general forms of spatial and temporal dependence"
- **cited_by**: papers/paper1/latex/sections/identification.tex (§4.4 pooled-cross-event paragraph, Item #2); papers/paper1/latex/sections/appendix_robustness.tex (Table 9 caption — Driscoll-Kraay HAC SE secondary inference)

The cited paper introduces a covariance estimator robust to spatial (cross-sectional) and temporal dependence under panel data: the cross-sectional sum h_t = Σ_e X_{e,t} ε_{e,t} is computed at each time point, and Newey-West HAC is applied to the time series {h_t}. In this paper's pooled cross-event regression, the four event panels are disjoint in time (no date appears in two events simultaneously), so the cross-sectional sum at each date reduces to a single event's residual contribution; the Driscoll-Kraay estimator nevertheless mechanically applies and is reported as a secondary inference reference alongside the wild-cluster bootstrap primary. Implementation: `code/07_readiness/exp10_pooled_cross_event.py::driscoll_kraay_se` with HAC bandwidth h+1 (project HAC convention).
