# Provenance: Benjamini & Hochberg 1995

- **bibkey**: `benjamini_hochberg_1995`
- **citation**: Benjamini, Y., Hochberg, Y. (1995). "Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing." *Journal of the Royal Statistical Society: Series B (Methodological)* 57 (1): 289–300.
- **url**: https://academic.oup.com/jrsssb/article/57/1/289/7035855
- **fetch_date**: 2026-05-07
- **snippet**: "calls for controlling the expected proportion of falsely rejected hypotheses --- the false discovery rate"
- **cited_by**: papers/paper1/latex/sections/appendix_robustness.tex (Table 1b BH-FDR companion caption); papers/paper1/latex/sections/results.tex (body-text cross-reference)

The cited paper introduces the false discovery rate (FDR) as an alternative to family-wise error rate (FWER) control, defined as the expected proportion of falsely rejected hypotheses among the rejections. The Benjamini-Hochberg step-up procedure provably controls FDR at level α under independence (and more generally under positive regression dependence). It is the canonical reference for the BH-FDR multiple-testing correction implemented in `code/07_readiness/exp9d_bh_fdr.py` and reported in Table 1b for the K=24 visible Family B family.
