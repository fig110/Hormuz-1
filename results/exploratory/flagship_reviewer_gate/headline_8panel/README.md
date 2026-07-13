# JKM-free 8-commodity headline — frozen numeric base

Committed-but-exploratory. This is the numeric base the descriptive-scope rewrite
points at. **No manuscript prose authored yet; formal §6 promotion to
`results/frozen/` happens at rewrite time (PAP match + tag + PI sign-off).**
Panel = 8 commodities, JKM dropped: Brent, WTI, diesel, Henry Hub, TTF, wheat,
iron ore, gold. The 9-commodity version (with roll-unverified JKM) is the appendix.

Reproduce: `code/scripts/diag_8panel_headline.py`, `diag_test_floors.py`,
`diag_consumption_sharpness_loo.py` (all read the committed panel; SEED=20260501,
N_BOOT=10,000, same machinery as `estimate_real.py`).

## Headline statistic set (8-panel)

| definition | β | R² | share-RI p (2-sided) | binary-RI p | WCR p (restricted) | WCU p (unrestricted) |
|---|---|---|---|---|---|---|
| s_consumption | 0.4374 | 0.766 | 0.0036 | 0.0286 | **0.0139** | 0.316 |
| s_seaborne | 0.2561 | 0.642 | 0.0149 | 0.0286 | **0.0141** | 0.467 |
| s_central | 0.3280 | 0.698 | 0.0101 | 0.0286 | **0.0137** | 0.473 |

Binary exposed/unexposed (4 exposed = Brent/WTI/diesel/TTF vs 4 unexposed):
β(mean-diff) = **+0.2485**, exact two-sided **p = 0.0286 = 2/70** (the floor;
observed split is the most extreme partition).

## Inference caveat (honest — RESOLVED by the N=8 WCB diagnosis, reviewer-gate IV)

Two distinct wild-cluster bootstraps must not be conflated:

- **WCR (restricted null)** — the paper's *actual* headline bootstrap (Appendix C;
  9-panel 0.0087/0.0078/0.0075). At N=8 it is **0.0139/0.0141/0.0137 — stable,
  significant, and external-confirmed** by the `wildboottest` package
  (0.0132/0.0135/0.0134, |Δ|<0.001). **KEEP WCR as corroboration in the rewrite.**
- **WCU (unrestricted)** — the 0.32/0.47/0.47 values above. This swing from the
  committed 9-panel 0.0/0.0375/0.0 is **genuine small-G WCU pathology** (fat-tailed
  WCU t-statistic at G≈8), **reproduced by the external package** (0.31/0.45/0.46),
  i.e. not an implementation bug. **DROP WCU** from reporting.

Headline inference: **exact randomization test** (share-RI 0.0036/0.0149/0.0101;
binary-RI 2/70), corroborated by **WCR** (~0.014) and the external cross-check.
Diagnosis artifact: `wcb_n8_diagnosis.csv`/`.txt` (`code/scripts/diag_wcb_n8.py`;
harness validated against the committed 9-panel audit).

## Test-specification floors (referee-proofing)

| test | statistic | sided | partitions | observed p | floor | obs=floor? |
|---|---|---|---|---|---|---|
| binary 9-panel (5v4) | mean-diff | two-sided | C(9,5)=126 | 1/126 = 0.00794 | 1/126 | yes |
| binary 8-panel (4v4) | mean-diff | two-sided | C(8,4)=70 | 2/70 = 0.02857 | 2/70 | yes |
| binary spot-7 (3v4) | mean-diff | two-sided | C(7,3)=35 | 1/35 = 0.02857 | 1/35 | yes |

"1/126" verified explicitly: statistic = mean-difference of Δlog (exposed −
unexposed); two-sided (|β_perm| ≥ |β_obs|); ties counted as-extreme (≥, 1e-12 tol).
The 5-vs-4 split is asymmetric, so the mirror partition is *strictly* less extreme
→ exactly one partition (the observed) is as extreme → p = 1/126. Balanced splits
(8-panel 4v4) have complementation symmetry (every |β| in pairs) → floor = 2/70.

## Consumption-share sharpness — leave-one-out

The continuous s_consumption RI (0.0013 on full-9) is ~6× sharper than binary
(0.0079). LOO: continuous stays **strictly sharper than binary under all 9 drops**
(ratio 3×–16×; worst case dropping Henry Hub/wheat/iron/gold → continuous 0.0060 vs
binary 0.0179; dropping WTI → 0.0048 vs 0.0286). **The sharpness is LOO-robust — not
driven by any single point (incl. WTI).**

**But read it correctly:** this "sharpness" is a full-panel permutation-test property
(the continuous exposure magnitude orders the whole cross-section slightly better than
a binary split); it is **NOT** within-energy gradient evidence — the within-energy
slope is null at N=5 (RI p 0.25–0.59, CI spans zero). So the rewrite may note the
continuous measure orders the cross-section modestly better than a binary flag, but
must carry the within-energy-null caveat and must not present it as a dose-response
gradient among exposed commodities.
