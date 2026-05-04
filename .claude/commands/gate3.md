<!-- Gate commands run the blueprint §13 decision-gate checklists. They are distinct from /verify (governance compliance check — run before every commit), /promote (frozen promotion workflow — moves exploratory results to frozen/), and /amend-pap (PAP amendment filing — documents specification changes). Use gate commands to determine whether the project is ready to advance to the next phase. Use /verify to check governance compliance; use gate commands to check scientific readiness. -->

Run the Gate 3 checklist from docs/pre_analysis_plan.md §13.

Gate 3 is the make-or-break identification gate (target: Week 22).

Steps:
1. Read docs/pre_analysis_plan.md §13 Gate 3 criteria
2. Read results/exploratory/estimation/ for headline specs S1–S5
3. Run code/gates/gate3_check.py
4. Check each criterion:

   G3.1: MOP effective F-statistic ≥ 23.109 (τ=10%) for WAI at h=h*=4w
         Evidence: results/exploratory/estimation/instrument_stats.json
         If F < 23.109 → FAIL; report AR CI fallback

   G3.2: δ₁ < 0 AND Romano-Wolf p ≤ 0.05 (joint family {G3.2, G3.3})
         Evidence: results/exploratory/estimation/s4_cross_section.parquet

   G3.3: φ^(h*) < 0 AND Romano-Wolf p ≤ 0.05 (joint family {G3.2, G3.3})
         Evidence: results/exploratory/estimation/s5_cross_country.parquet

   G3.4: Same sign + CI overlap for β^(h*) WAI across Protocol 1, 2, 3
         Evidence: s1_wai_headline.parquet, s6_wai_protocol2.parquet, s8_wai_protocol3.parquet

   G3.5: Model within ±20% of LP-IV IRFs at all 8 calibration moments
         Evidence: results/exploratory/estimation/calibration_moments.json

5. Verdict:
   ALL PASS → "GATE 3: PASS — proceed to frozen promotion and red-team"
   ANY FAIL → "GATE 3: FAIL — project stop; report to human with failure margins"

IMPORTANT: Gate 3 failure is a project stop. Do not proceed to frozen promotion or paper assembly.
Report the exact failure margin (how far from threshold) so the human can decide whether to continue.
