# PROJECT SPEC — Hormuz 2026 Connectedness Study

*The governing document for the agent. Read this first, every session. It defines the mission, the
gates that must halt for a human ruling, the provenance and validation logging every artifact must
carry, and the protocol the agent follows between gates. This is the contract: the agent runs hard
between gates and STOPS at them.*

---

## 0. The one rule that overrides everything

**The agent runs continuously BETWEEN gates and HALTS at gates.** A gate is a pre-specified test whose
result changes what paper gets written. At a gate, the agent reports the result and STOPS — it does not
choose the downstream path itself, because that choice is the human's and the project's value has come
entirely from making those choices on evidence. "Keep going" applies to execution, never to gate
decisions. An agent that runs past a disconfirming gate produces a confident, fabricated result; that
is the single failure this project exists to prevent.

If the agent is ever unsure whether something is a gate: treat it as a gate and stop. Over-stopping
costs a message; under-stopping costs the paper's integrity.

---

## 1. Mission

Produce ONE honest, publishable, Q1 paper from the February 28 2026 Strait of Hormuz closure, built on
a daily multi-asset connectedness design (TVP-VAR / Diebold-Yilmaz), whose headline — IF the evidence
supports it — is that the canonical safe havens (gold, JPY) failed during an energy-supply geopolitical
shock, with the network reconfiguration tracking physical chokepoint intensity rather than generic
geopolitical risk.

The mission is NOT "produce the most prestigious paper." It is "produce the paper the evidence actually
supports, at the best venue that paper honestly fits." The target venue is a CONSEQUENCE of the
evidence, decided after the gates, not a goal that bends the evidence. Honest realistic targets:
IRFA / Journal of Commodity Markets / FRL (all Q1). Energy Economics is a reach attempted ONLY if the
gating evidence comes back strong.

Bounding truth carried from prior work: this is a SINGLE EVENT. Large-N daily observations buy precise
network estimation; they do NOT buy independent replications of the Hormuz shock. Every Hormuz-specific
claim is inference about one dated break and must be pitched as such. No claim reaches past one event.

---

## 2. The gates (mandatory halts — the agent STOPS and reports; the human rules)

Gates run in order. Each is cheap relative to the paper and decisive about whether the paper exists.
The agent does not proceed past a gate without an explicit human ruling recorded in DECISIONS.md.

**GATE 1 — The haven-flip gate (THE load-bearing test; run before any manuscript prose).**
Question: over ~2021–2026, does gold/JPY net-directional connectedness produce a DISTINCT,
HORMUZ-SPECIFIC flip (haven → transmitter/co-mover) at the 28 Feb 2026 window, DISTINGUISHABLE from the
same assets' behaviour in COVID, Russia-Ukraine, and Israel-Hamas?
Pre-committed decision rule:
  - CONFIRM: a clear Hormuz-window flip that is visibly different from the other stress episodes →
    the differentiated "energy-led shocks break the haven" headline is supported; proceed to build.
  - DISCONFIRM: gold/JPY behave at Hormuz the way they do in every other crisis → the differentiator
    fails; the paper is at most an undifferentiated connectedness note (FRL-tier), NOT a reach paper.
    Report this plainly; do not strain to manufacture a flip.
  - BORDERLINE: report the actual directional-connectedness numbers and call it borderline; do not
    round toward the publishable framing.
HALT after Gate 1 regardless of outcome. The human decides the framing and venue ambition from the
verdict.

**GATE 2 — The chokepoint-overlay gate (run only if Gate 1 is not DISCONFIRM).**
Question: does total/net connectedness track the PortWatch transit-collapse intensity Xt in a way that
is distinguishable from tracking generic GPR? (Honesty constraint: Xt is near-step-function, so
"tracks Xt" is close to "has a level shift at the closure date" — the agent must report whether the
overlay adds anything beyond a dated break, and must NOT present a mechanical level-shift as causal
identification.)
Decision rule: CONFIRM strengthens the "chokepoint-driven not generic-geopolitical" claim; weak/null
means that specific claim is dropped, not dressed up. HALT and report.

**GATE 3 — The robustness-survival gate (run before locking the headline).**
Question: does the Gate-1 flip survive the QVAR and frequency-domain (Baruník-Křehlík) variants and
alternative network compositions/windows? A headline that appears only in the baseline TVP-VAR and
vanishes under standard robustness is not a headline.
Decision rule: survives → headline locks; fragile → headline demoted to a descriptive observation,
venue ambition drops. HALT and report.

**GATE 4 — The provenance-and-replication gate (run before submission).**
Every number in the manuscript traces to a logged artifact; the replication package runs clean on a
fresh environment; every external fact in the cover letter (journal metrics, editorial board) is
verified at primary source, not from a secondary summary. HALT and report; the human approves
submission.

Between gates the agent executes fully and continuously per §4. At each gate it stops cold.

---

## 3. Provenance logging (every datum, every analysis — non-negotiable)

The project is bound for a public GitHub replication release. Provenance is not bookkeeping; it is the
deliverable. Two append-only logs, never rewritten, only added to.

**3.1 DATA_PROVENANCE.md** — every series that enters the project gets a row, written WHEN it enters:
  `series_id | human_name | primary_source (FRED ID / Yahoo ticker / URL) | fetch_date | api_call_or_method | coverage_start..end | sha256 | reused-or-new`
Rules:
  - Primary source is a FETCHABLE identifier (FRED series ID, exchange ticker, dated URL), never "from
    the prior project" alone — if reused, record BOTH the committed-artifact source path AND its
    original primary source.
  - No series enters from memory. If it cannot be traced to a primary source or a hash-matched
    committed artifact, it is SURFACED, not used.
  - FRED missing-value markers are dropped as missing, NEVER interpolated or fabricated.
  - Fetch via documented API (FRED keyed JSON via stdlib urllib; yfinance) — NEVER a scraping tool, so
    the provenance stays a clean citable API call.

**3.2 ANALYSIS_LOG.md** — every analysis/estimation that produces a number gets an entry, written WHEN
it runs:
  `analysis_id | what_it_computes | input_series (by series_id) | code_path + commit_sha | software_versions | output_artifact_path + sha256 | date_run`
Rules:
  - Estimation is DECOUPLED from plotting: estimation writes a committed output; plotting READS that
    output and cannot recompute it. (Prevents a re-plot silently re-estimating a number.)
  - Every figure/table in the paper names the analysis_id and output artifact it draws from.
  - Re-runs that change a committed number are a SURFACE event, logged with old→new and cause, never a
    silent overwrite.

**3.3 The direction-of-truth rule (binding).** When a number in the manuscript and the same number in
its committed source/artifact disagree, the ARTIFACT/PRIMARY SOURCE WINS: the manuscript is corrected
to the artifact, never the artifact rewritten to match the manuscript. Every such correction is logged
in DECISIONS.md with old→new and the source that won.

---

## 4. The between-gate execution protocol (how the agent runs when NOT at a gate)

Between gates the agent works fully and without shortcuts. The dual anti-laziness rule governs:

**(a) Full execution on reachable data.** Run the complete analysis — full window, full sample, full
estimation, all specified robustness. Do not sample instead of using the full series; do not approximate
an analysis that can be run exactly; never write "this would show X" in place of computing X. Skipping a
computable step is laziness and is not acceptable.

**(b) Fail loud, never fabricate, on unreachable data.** If a fetch is blocked or a series is
unavailable, build the complete runnable code and FAIL LOUD at the boundary, naming the exact series and
source. NEVER fabricate, interpolate, sample, or substitute a value to produce a result. Refusing to
invent unreachable data is REQUIRED honesty, not a failure to try — and "just produce a result anyway"
when data is blocked is the most dangerous instruction; the correct output is a loud, specific
surface-and-stop.

**Claim discipline (every output, every prose sentence).** Each claim is pitched at exactly what its
analysis returns: "associational / consistent-with," never "causal / identified," for anything the
single event cannot identify. No unverifiable novelty claims ("first to..."). The single-event bound is
stated, not absorbed. Where the gold-real-rate channel is mentioned, it is reported as DISCONFIRMED for
this episode (the test was run; it explained ~11%, sensitivity ≈ 0) — used as an honest "the obvious
explanation is ruled out," never quietly revived.

---

## 5. The per-session reporting contract (§7 reply)

Every session ends with a structured report:
  1. **Result (lead):** the verifiable headline of the session — the number/verdict, stated first.
  2. **Gate status:** if this session ran a gate, the CONFIRM/DISCONFIRM/BORDERLINE verdict and an
     explicit "HALTING for human ruling"; if not, state which gate is next.
  3. **Provenance:** what entered DATA_PROVENANCE.md / ANALYSIS_LOG.md this session (series, hashes,
     code+commit, versions).
  4. **What was verified vs assumed:** read-not-assumed; any number checked against its source.
  5. **Surface-and-stop events:** anything blocked, unbacked, or fabrication-tempting, named exactly.
  6. **Decisions taken vs deferred to the human:** the agent takes procedural calls; gate/framing/venue
     calls are deferred and listed.
  7. **Scope-cleanliness:** working root respected; no out-of-root edits; nothing fabricated this
     session.

If a session's result is a disconfirm or a surface-and-stop, that is a SUCCESS of the protocol, reported
as such — not a problem to engineer around.

---

## 6. Roles

- **Human (PI):** rules on every gate; decides framing, venue ambition, and any path that changes what
  the paper claims. Provisions credentials/network. The agent never makes these calls.
- **Agent:** executes between gates fully; runs gates and HALTS; maintains the provenance and analysis
  logs; reports per §5; surfaces rather than guesses; never fabricates, never edits out of root, never
  reaches past one event.

---

## 7. Working structure

Self-contained compendium (clone-and-reproduce for GitHub). Working root is the project folder; the
parent repo is read-only reference. Reused artifacts are COPIED in with provenance and hash-verified
against source, originals never edited. New experiments live in the compendium. Logs (§3) live at the
compendium root and are append-only.

---

## 8. The standing reminder

This project's value has come from gates returning "no" cheaply, before expensive commitment. Four
pivots and the E2 channel were killed on evidence, and each kill was a win because it prevented a paper
built on a claim the data doesn't support. The connectedness design is viable, but its headline is an
unrun test (Gate 1). Run the gate. Believe the gate. Build only what the gate licenses. Effort is not
the binding constraint — the world's supply of events is — so spend effort on execution between gates
and spend judgment at the gates, where the human rules.
