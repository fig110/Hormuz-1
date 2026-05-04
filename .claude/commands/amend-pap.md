Append a PAP amendment to docs/pap_amendments.md.

This command is required whenever estimation code in code/03_estimate/ deviates from docs/pre_analysis_plan.md (pap-v1.0). The amendment MUST be filed BEFORE the offending code is committed.

## Usage

```
/amend-pap
```

Then provide the three required pieces of information when prompted.

## Required inputs (all three mandatory — refuse if any is missing)

1. **Specification change** — exactly what changed from the PAP spec (outcome variable, horizon, control set, SE choice, sample window, lag length, instrument definition, etc.)

2. **Rationale** — why the change was necessary (e.g., "data availability gap revealed at estimation time", "first-stage F collapses under original spec", "BCTI validation failed T2")

3. **What was learned** — what the exploratory result taught us that justified the change (e.g., "PAP spec produces near-singular first stage because X_t has < 5% variation in 2020-21; trimming to 2022+ restores F to 28.4")

## Steps

1. Confirm all three required inputs are present. If any is missing, stop and ask for it.

2. Read `docs/pap_amendments.md` if it exists; append at the end. If it doesn't exist, create it with a header.

3. Append the following block:

```markdown
---

## Amendment <N+1>
**Date:** <YYYY-MM-DD>
**Filed by:** <session context>
**Affects spec:** <spec ID(s) from PAP, e.g. S1, S4>

**Change from PAP:**
<what changed>

**Rationale:**
<why it was necessary>

**What was learned:**
<what the exploratory result taught us>

**Verifier note:** This amendment covers commits to code/03_estimate/ that implement
the above change. The verifier will not block those commits provided this entry exists
and references the correct spec ID.
```

4. Report: "Amendment <N+1> filed. You may now commit the estimation code."

## Rules

- Never backdate an amendment
- Never file an amendment after the fact (post-commit retroactive amendments are not valid)
- The amendment does not need verifier approval — it IS the approval mechanism
- Do not file amendments for changes to code/02_impute/, code/04_quantify/, or code/05_figures/ — those are not PAP-locked
- If the change is so large it constitutes a new estimand, escalate to the human PI before filing
