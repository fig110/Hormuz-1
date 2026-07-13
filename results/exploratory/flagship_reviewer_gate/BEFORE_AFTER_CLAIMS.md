# Flagship rearticulation — before → after claims map (2026-07-13)

Every headline claim now points at `results/frozen/flagship_headline_8panel/`. No
committed number changed; the change is scope/framing + JKM-drop headline.

| Locus | BEFORE (9-panel dose-response) | AFTER (8-panel descriptive) |
|---|---|---|
| **Headline object** | continuous cross-sectional dose-response ("dial not switch") | exposed-vs-unexposed **binary contrast** (event study) |
| **Headline inference** | WCR bootstrap p ≈ 0.009 ("reject at 1%") | **exact permutation p = 0.0286 = 2/70**, the attained floor (most extreme of 70 partitions) |
| **Panel** | 9 commodities (JKM in headline) | **8 commodities** (JKM → appendix); 9-panel pre-spec in Appendix |
| **β / R² (consumption)** | 0.4074 / 0.806 | **0.4374 / 0.766** |
| **Corroborating inference** | WCR headline | share-RI 0.0036/0.0149/0.0101 + **WCR 0.0139/0.0141/0.0137** (stable, external-confirmed); **WCU dropped** (one sentence) |
| **Abstract** | "cross-sectional dose-response … holds across definitions" | binary contrast, exact floor, exposed +16–42% / unexposed ±2%, n=4/4, + **observational-equivalence paragraph** |
| **Within-energy** | (implicit, not reported) | **prominent NEGATIVE result**: β>0 but RI p 0.25–0.59, 95% CI [−0.29,+0.79] spans 0 and headline; **N=5 scatter figure** |
| **Consumption-share sharpness** | (n/a) | may note ordering advantage (LOO-robust) **with within-energy-null caveat; not a gradient** |
| **Gas 3-way** | "placebo / identification check" (own subsection + figure) | **within-market texture, one paragraph**, no standalone-check claim; figure removed |
| **Instrument heterogeneity** | (n/a) | **spot-only subset** β=+0.191, RI p=0.0286=1/35 floor → not load-bearing |
| **TTF M3 measurement** | (n/a) | **signed lower-bound**: backwardation ⇒ M3 understates spot ⇒ contrast conservative |
| **Structural §5** | "continuous-dial structural reading", channel split ~96/4 | **explicitly illustrative**, calibrated to the pre-specified 9-panel; λ sign-flips ⇒ split **unidentified**; no headline rests on it |
| **Gold / yen** | results "gold non-result" subsection | moved to **Discussion as corroboration** of the energy-supply reading (not a coefficient) |
| **FX figure** | `fig_fx_placebo` ("Within-FX placebo") | `fig_fx_safehaven` ("Safe-haven check") |
| **Method contribution** | "AIS-shift Bartik design" (general method) | **open AIS measurement design + replication package**, demonstrated on one event; generality = future work |
| **Conclusion** | "chokepoint is a dial, not a switch" | **second event = the identification**; within-energy null sets the power requirement; pipeline makes event #2 cheap |
| **Title / JEL** | unchanged / Q02,G13,G14,Q41,F14 | unchanged / unchanged |
| **Keywords** | shift-share; convenience yield; wild-cluster bootstrap | **cross-sectional event study; randomization inference; energy supply shocks** |

## Governance
- PAP **Amendment 12**: JKM-drop headline is a referee-requested post-PAP amendment
  (NOT a PAP match); 9-panel retained as appendix spec. Frozen base promoted under
  `pap_version: amendment-12`.
- Appendix C reframed: audits the pre-specified 9-panel (numbers correct in-context,
  not orphans) + N=8 WCR/WCU diagnosis.

## Verification (final)
0 banned phrases in rendered prose and in figure PDFs; 8/8 figures resolve; 36/36
cross-refs resolve; all cites resolve; ASCII-clean; 0 `\todo`/watermark; no orphaned
9-panel headline numbers; every headline number matches the frozen base.
