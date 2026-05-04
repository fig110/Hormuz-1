<!-- Gate commands run the blueprint §13 decision-gate checklists. They are distinct from /verify (governance compliance check — run before every commit), /promote (frozen promotion workflow — moves exploratory results to frozen/), and /amend-pap (PAP amendment filing — documents specification changes). Use gate commands to determine whether the project is ready to advance to the next phase. Use /verify to check governance compliance; use gate commands to check scientific readiness. -->

Run the Gate 2 checklist from docs/pre_analysis_plan.md §13.

Gate 2 is the imputation quality gate (target: Week 12).

Steps:
1. Read docs/pre_analysis_plan.md §13 Gate 2 criteria
2. Read results/exploratory/imputation/validation_report.json
3. Run code/gates/gate2_check.py
4. For each imputed series, check all four §6.3 tests:
   - Test 1: In-sample R² > 0.85
   - Test 2: OOS RMSE ≤ 120% of in-sample RMSE
   - Test 3: Sign-preserving IRF within ±25%
   - Test 4: Protocol 1 vs Protocol 3 estimates overlap at 90% CI
5. Report each criterion as PASS or FAIL with evidence
6. If all pass: output "GATE 2: PASS — proceed to Phase 3 (estimation)"
7. If any fail: output "GATE 2: FAIL" and list blockers

Series that fail validation must be flagged as "robustness-only" and cannot be used in Protocol 1.
Do not proceed to estimation until Gate 2 passes.
