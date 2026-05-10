# Provenance: Romano & Wolf 2005

- **bibkey**: `romano_wolf_2005`
- **citation**: Romano, J.P., Wolf, M. (2005). "Stepwise Multiple Testing as Formalized Data Snooping." *Econometrica* 73 (4): 1237–1282.
- **url**: https://www.jstor.org/stable/3598845
- **fetch_date**: 2026-05-07
- **snippet**: "stepwise multiple testing procedure that asymptotically controls the familywise error rate"
- **cited_by**: papers/paper1/latex/sections/appendix_robustness.tex (Table 1b caption — acknowledgment that bootstrap-based RW step-down rejects zero hypotheses at α=0.10 in this T_eff regime, motivating the BH-FDR delivery)

The cited paper develops a step-down multiple-testing procedure that asymptotically controls the family-wise error rate while being more powerful than single-step methods. The procedure uses studentized test statistics and bootstrap-based critical values that implicitly capture the joint dependence structure of the test statistics across the family. It is the canonical reference for the FWER step-down attempts documented in `code/07_readiness/exp9b_romano_wolf.py` (K=66) and `code/07_readiness/exp9c_romano_wolf_visible_family.py` (K=24), both of which yielded 0 rejections at α=0.10 in this sample regime; Table 1b's caption acknowledges these attempts.
