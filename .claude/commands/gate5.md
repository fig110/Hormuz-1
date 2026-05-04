<!-- Gate commands run the blueprint §13 decision-gate checklists. They are distinct from /verify (governance compliance check — run before every commit), /promote (frozen promotion workflow — moves exploratory results to frozen/), and /amend-pap (PAP amendment filing — documents specification changes). Use gate commands to determine whether the project is ready to advance to the next phase. Use /verify to check governance compliance; use gate commands to check scientific readiness. -->

Run the Gate 5 checklist from docs/pre_analysis_plan.md §13.

Gate 5 is the submission readiness gate (target: Week 44).

Steps:
1. Read docs/pre_analysis_plan.md §13 Gate 5 criteria
2. Run code/gates/gate5_check.py
3. Check each criterion:

   G5.1: Every \cite{key} in paper/ has docs/verification/<key>.md
         Check: extract all \cite{} keys from paper/**/*.tex or paper/**/*.md
         For each key: confirm docs/verification/<key>.md exists
         Confirm it contains: url:, fetch_date:, snippet: (≤15 words), cited_by:
         Any missing or malformed → FAIL

   G5.2: All human-only sections have human review markers
         Human-only sections: theorems, proofs, identification narrative, abstract, introduction, conclusion
         Check: paper/ sections for "# human-reviewed: <date>" marker
         Any missing → FAIL with section name

   G5.3: environment.yml or pyproject.toml + lockfile exists and is complete
         Check: pip list or conda list reproducible from lockfile
         SEED = 20260501 documented

   G5.4: make all runs to completion with zero errors from raw data
         Evidence: run make all --dry-run; confirm all targets have rules
         Actual run if requested by human

   G5.5: Referee report (reports/referee_report_v<n>.md) exists
         All "rejection-level" concerns addressed in a response document
         Evidence: reports/referee_responses_v<n>.md

   G5.6: PAP pre-registration confirmed
         If pap-v1.0 was pre-registered externally (OSF, AEA RCT), confirm registration number logged in docs/
         If not pre-registered externally: note this in the submission cover letter

4. Verdict:
   ALL PASS → "GATE 5: PASS — manuscript ready for submission"
   ANY FAIL → "GATE 5: FAIL" with blocker list

Gate 5 pass is required before any external submission, conference circulation, or SSRN posting.
