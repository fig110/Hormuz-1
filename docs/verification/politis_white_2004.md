# Provenance: Politis & White 2004

- **bibkey**: `politis_white_2004`
- **citation**: Politis, D.N., White, H. (2004). "Automatic Block-Length Selection for the Dependent Bootstrap." *Econometric Reviews* 23 (1): 53–70.
- **url**: https://www.tandfonline.com/doi/abs/10.1081/ETC-120028836
- **fetch_date**: 2026-05-07
- **snippet**: "We review the different block bootstrap methods for time series."
- **cited_by**: papers/paper1/latex/sections/appendix_robustness.tex (Table 6 caption — block-bootstrap SE rows for Brent h=1, Item 2)

The cited paper reviews block bootstrap methods for dependent time-series data, presents the moving-blocks and stationary bootstrap in a unified framework, and proposes data-driven block-length selection. It is the canonical reference for dependent-data resampling that supports the corrected (regression-matrix-row) moving-block pair bootstrap implemented in `code/07_readiness/exp8b_block_bootstrap_regmat.py` and the block-length-sensitivity rows (L = 5, 10, 20) added to Table 6.
