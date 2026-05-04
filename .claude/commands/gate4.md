<!-- Gate commands run the blueprint §13 decision-gate checklists. They are distinct from /verify (governance compliance check — run before every commit), /promote (frozen promotion workflow — moves exploratory results to frozen/), and /amend-pap (PAP amendment filing — documents specification changes). Use gate commands to determine whether the project is ready to advance to the next phase. Use /verify to check governance compliance; use gate commands to check scientific readiness. -->

Run the Gate 4 checklist from docs/pre_analysis_plan.md §13.

Gate 4 is the frozen promotion and red-team gate (target: Week 32).

Steps:
1. Read docs/pre_analysis_plan.md §13 Gate 4 criteria
2. Read docs/redteam_report.md (must exist — run red-team-agent first if missing)
3. Run code/gates/gate4_check.py
4. Check each criterion:

   G4.1: All headline and robustness results promoted to results/frozen/
         Check: ls results/frozen/ — must contain all S1–S43 result files
         Check: each file has metadata header with code_commit_sha, pap_version, raw_data_hashes, produced_at

   G4.2: Git tag exists for each frozen artifact
         Check: git tag -l 'frozen-*'

   G4.3: Red-team verdict is PASS or CONCERNS (not FATAL)
         Check: docs/redteam_report.md summary verdict field
         FATAL verdict → GATE 4 FAIL; do not proceed

   G4.4: docs/redteam_responses.md exists and addresses every HIGH/FATAL concern
         Check: each "severity: HIGH" item in redteam_report has a response entry

   G4.5: Zero [VERIFY] markers in all frozen artifacts
         Check: grep -r '[VERIFY' results/frozen/ → must be empty

5. Verdict:
   ALL PASS → "GATE 4: PASS — proceed to manuscript assembly"
   ANY FAIL → "GATE 4: FAIL" with blocker list

Do not proceed to paper assembly until Gate 4 passes.
Frozen artifacts are append-only — never overwrite or force-push.
