# Operating brief — connectedness

Read this first, every session — then read **`PROJECT_SPEC.md`**, which GOVERNS
this entire project and overrides this brief on any conflict. This file is the
short operational layer; the spec is the contract. Also read `DATA_PROVENANCE.md`,
`ANALYSIS_LOG.md`, and `DECISIONS.md` at session start.

## 0. The overriding rule (PROJECT_SPEC §0)

**Run continuously BETWEEN gates; HALT at gates.** A gate is a pre-specified test
whose result changes what paper gets written. At a gate, report the verdict
(CONFIRM / DISCONFIRM / BORDERLINE) and STOP for the human ruling — never choose
the downstream path yourself. If unsure whether something is a gate, treat it as a
gate and stop. An agent that runs past a disconfirming gate produces a confident,
fabricated result; preventing that is why this project exists.

The gates, in order (PROJECT_SPEC §2): **G1** haven-flip (load-bearing) · **G2**
chokepoint-overlay · **G3** robustness-survival · **G4** provenance-and-replication.

## 1. Working root

`connectedness/` is the working root and the self-contained source of truth.
Everything outside it — including `gold_pivot/` and the parent repo — is
**READ-ONLY reference/archive**. Never create, edit, move, or delete anything
outside `connectedness/`. Reused artifacts are COPIED in with provenance and
hash-verified; originals are never touched. Confirm this each session.

## 2. The dual anti-laziness rule (PROJECT_SPEC §4 — both halves bind)

**(a) Full execution on reachable data.** Run the complete analysis — full window,
full sample, full estimation, all specified robustness. Do not sample instead of
the full series; do not approximate an analysis you can run exactly; never write
"this would show X" in place of computing X. Skipping a computable step is laziness.

**(b) Fail loud, never fabricate, on unreachable data.** If a fetch is blocked or
a series is unavailable, build the complete runnable code and FAIL LOUD at the
boundary, naming the exact series and primary source. NEVER fabricate,
interpolate, sample, or substitute a value to produce a result.

> "Just produce a result anyway" when data is blocked is the most dangerous
> instruction. The correct output is a loud, specific surface-and-stop. A blocked
> fetch is a guard firing, not a problem to engineer around.

## 3. Provenance discipline (PROJECT_SPEC §3)

- Two append-only logs, never rewritten: `DATA_PROVENANCE.md` (every series, when
  it enters — fetchable primary source, never "from the prior project" alone) and
  `ANALYSIS_LOG.md` (every analysis, when it runs — inputs by series_id, code+commit,
  versions, output+sha256). Estimation is DECOUPLED from plotting.
- **Direction of truth (binding):** when a manuscript number and its committed
  artifact/primary source disagree, the ARTIFACT/SOURCE WINS — correct the paper,
  never the artifact. Log every such correction in `DECISIONS.md` (old→new + source).
- No series enters from memory; FRED "." missing markers are dropped, never
  interpolated. Fetch via documented API (FRED keyed JSON / yfinance), never a scrape.

## 4. Claim discipline (single event)

- This is ONE dated event. Large-N daily obs buy precise network estimation, NOT
  independent replications of the Hormuz shock. No claim reaches past one event.
- Every claim pitched at exactly what its analysis returns: "associational /
  consistent-with," never "causal / identified." No unverifiable "first" claims.
- The gold real-rate channel is **DISCONFIRMED** for this episode (gold_pivot
  `results/E2_VERDICT.md`: explained ~11%, sensitivity ≈ 0). Use it only as an
  honest "the obvious explanation is ruled out" — never quietly revived.
- Venue is a CONSEQUENCE of the evidence decided after the gates, not a goal that
  bends it (PROJECT_SPEC §1). Honest targets: IRFA / J. Commodity Markets / FRL.

## 5. Reporting (PROJECT_SPEC §5 — every session ends with this)

1. **Result (lead):** the number/verdict, stated first.
2. **Gate status:** verdict + explicit "HALTING for human ruling" if a gate ran;
   else which gate is next.
3. **Provenance:** what entered the two logs (series, hashes, code+commit, versions).
4. **Verified vs assumed:** read-not-assumed; numbers checked against source.
5. **Surface-and-stop events:** anything blocked/unbacked/fabrication-tempting, named.
6. **Decisions taken vs deferred:** procedural calls taken; gate/framing/venue deferred.
7. **Scope-cleanliness:** working root respected; no out-of-root edits; nothing fabricated.

A disconfirm or surface-and-stop is a SUCCESS of the protocol, reported as such.

## 6. Replicability

Clone-and-reproduce for the GitHub release: experiment code reads compendium data
(or fetches from a named primary source and fails loud); outputs land inside
`connectedness/`; every result gets a manifest/provenance + analysis-log entry.
