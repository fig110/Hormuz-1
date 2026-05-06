# Provenance: Newey & West 1987

- **bibkey**: `neweywest1987`
- **citation**: Newey, W.K., West, K.D. (1987). "A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix." *Econometrica* 55 (3): 703–708.
- **url**: https://doi.org/10.2307/1913610
- **fetch_date**: 2026-05-06
- **snippet**: "Positive semi-definite covariance matrix consistent under heteroskedasticity and serial correlation."
- **cited_by**: papers/paper1/latex/sections/identification.tex (§4.2 HAC standard errors bandwidth specification)

The paper establishes the HAC covariance estimator used for LP standard errors. The Bartlett kernel with bandwidth $h+1$ is the baseline choice in the identification section; this reference backs the claim that Newey–West HAC SEs with bandwidth $h+1$ are the most conservative among the three rules tested.
