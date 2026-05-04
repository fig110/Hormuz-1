<!-- Gate commands run the blueprint §13 decision-gate checklists. They are distinct from /verify (governance compliance check — run before every commit), /promote (frozen promotion workflow — moves exploratory results to frozen/), and /amend-pap (PAP amendment filing — documents specification changes). Use gate commands to determine whether the project is ready to advance to the next phase. Use /verify to check governance compliance; use gate commands to check scientific readiness. -->

Run the Gate 1 checklist from docs/pre_analysis_plan.md §13.

Gate 1 is the data readiness gate (target: Week 4).

Steps:
1. Read docs/pre_analysis_plan.md §13 Gate 1 criteria
2. Run code/gates/gate1_check.py
3. Report each criterion as PASS or FAIL with evidence
4. If all pass: output "GATE 1: PASS — proceed to Phase 2 (imputation)"
5. If any fail: output "GATE 1: FAIL" and list blockers with remediation steps

Do not proceed to imputation until Gate 1 passes.
