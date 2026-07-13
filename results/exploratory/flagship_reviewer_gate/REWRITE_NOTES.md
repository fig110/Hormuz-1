# Reviewer-gate II — diagnostics feeding the descriptive-scope rewrite

Exploratory. New diagnostics only; **no committed manuscript number changed.**
Artifacts in this directory. Reproduce via `code/scripts/diag_binary_contrasts.py`,
`diag_within_energy_ci.py`, `plot_within_energy_scatter.py`
(and the prior `diag_within_energy.py`, `diag_randomization_inference.py`).

## Task 1 — binary vs continuous RI (full 9-panel)
- **Binary** exposed/unexposed dummy (1 = s_c>0, 5 energy; 0 = 4 non-energy):
  β(mean-diff) = **+0.268**, exact RI two-sided p = **0.0079** (= 1/126; the observed
  split is the single most extreme partition — the five exposed are the five largest
  event-window returns).
- **Continuous** share RI p = **0.0013 / 0.0085 / 0.0033** (s_consumption/seaborne/central).
- **Honest read:** the exposed-vs-unexposed dichotomy already carries the signal
  (p≈0.008). The `s_consumption` continuous share is ~6× sharper than the binary split
  (0.0013 vs 0.0079) → **mild gradient evidence beyond the binary split**, but the other
  two definitions are no sharper than binary. Given the within-energy collapse, the
  **binary contrast is the honest headline specification**; the continuous gradient is a
  secondary, definition-sensitive sharpening.

## Task 2 — spot-only like-for-like (drop TTF M3 + JKM roll-dirty)
- 7 FRED-spot commodities: exposed = Brent/WTI/diesel; unexposed = Henry Hub/wheat/iron/gold.
  (Henry Hub is FRED-spot **but unexposed** — s_c=0 — so it sits on the unexposed side; that
  is the placebo logic, not a misassignment.)
- Binary β = **+0.191**, exact RI p = **0.0286**; continuous β = +0.319, RI p = 0.0143.
- **The contrast SURVIVES on homogeneous FRED-spot series → instrument heterogeneity
  (futures vs spot, roll convention) is NOT load-bearing.**

## Task 3 — direction-of-measurement-bias for TTF (M3) — signed, bounded

[FLAG-FOR-PI-REVIEW: measurement-economics argument destined for manuscript prose —
mechanical/definitional but confirm before it enters the rewrite.]

> The TTF response is measured on the June-2026 contract, which at the late-February /
> early-March event window sits roughly three months forward (an M3 tenor). The
> committed term-structure study shows the crude and gas curves were in **backwardation
> that deepened at the closure**: the Brent and WTI M1−M3 spreads widened from ≈+0.87 /
> +0.84 pre-anchor to ≈+6.2 in the event window (and to ≈+10–12 at the 9 March peak),
> and the TTF M3−M4 spread widened from +0.22 to +1.48. Under backwardation that
> intensifies with the shock, a **deferred (M3) contract rises by less than the front /
> spot**, because the incremental scarcity is concentrated at the near tenor. The
> measured TTF event-window return of **+41.6% (M3) is therefore a lower bound on the
> TTF spot repricing.** Crucially, the sign of this measurement error runs **against**
> the exposed-vs-unexposed contrast, not for it: it understates the exposed side, so the
> true spot-based contrast is at least as large as the one we report. The exposed-vs-
> unexposed gap is thus conservative with respect to the one instrument (TTF) where the
> spot/futures wedge could plausibly matter.

## Task 4 — JKM handling and the JKM-free headline
- Committed leave-one-out (`table_real_flagged_swing.csv`): dropping JKM moves the
  continuous s_consumption β from 0.4074 → **0.4374 (+7.38%)**, no sign flip, <20% swing.
- **JKM-free headline = the 8-commodity `no_jkm_8` panel:** binary β = **+0.249**, RI p =
  **0.0286**; continuous β = +0.4374, RI p = 0.0036. **Recommendation (per reviewer):
  make the JKM-free 8-commodity panel the headline; retain the 9-commodity version
  (with the roll-unverified JKM caveat) as an appendix row.**

## Task 5 — within-energy result reported as a NEGATIVE result (N=5)
- Point estimate positive under all three definitions but **not distinguishable from
  zero**: exact-RI two-sided p = 0.25 / 0.59 / 0.38.
- **95% CI (analytic, df=3):**
  - s_consumption: β=+0.2525, CI **[−0.288, +0.793]**
  - s_seaborne:    β=+0.1033, CI **[−0.475, +0.681]**
  - s_central:     β=+0.1773, CI **[−0.415, +0.769]**
  Under every definition the CI **spans zero AND its upper bound exceeds the full-panel
  slope** — the data cannot separate "no within-energy gradient" from "a gradient steeper
  than the headline." N=5 is underpowered; this is reported honestly, not buried.
- **Figure `fig_within_energy_scatter.pdf`** (committed here) shows the five energy points,
  the weak OLS fit, and the Brent-below / TTF-above tension at the shared s_c=0.20 — ready
  to promote into the paper so readers see the within-energy scatter directly.

## Net scope the evidence licenses (for the rewrite)
An **exposed-vs-unexposed repricing contrast** at descriptive scope: Hormuz-exposed
commodities repriced sharply relative to unexposed ones; the contrast is exact-RI
significant (p≈0.008 binary; ≤0.03 spot-only and JKM-free), robust to instrument
homogeneity, and conservative w.r.t. the TTF M3 measurement wedge. A **continuous
within-energy dose-response gradient is NOT established** at N=5 and is reported as a
negative result with its zero-spanning CI and scatter.
