# DECISIONS — Hormuz 2026 Connectedness Study

Append-only record of (a) human rulings at gates, (b) direction-of-truth
corrections (PROJECT_SPEC §3.3: when manuscript and artifact disagree, the
artifact/primary source wins and the correction is logged here with old→new and
the source that won), and (c) procedural calls the agent took between gates.

> **APPEND-ONLY.** Gate/framing/venue decisions are the human's and are recorded
> verbatim when given. The agent records only procedural calls here.

---

## Gate rulings (human)

*(none yet — Gate 1 has not run. This is the SETUP session; Gate 1 is next.)*

## Direction-of-truth corrections (artifact/source wins)

*(none yet.)*

## Procedural calls taken by the agent (setup session, 2026-06-16)

- **Compendium name:** `connectedness/` (sibling of `gold_pivot/` under
  `Route 0 - scratch/`). Separate, self-contained compendium so the connectedness
  paper's GitHub release is clean of the set-aside safe-haven framing.
- **Commodity panel scope:** copied the 7 series named in the setup task (Brent,
  WTI, diesel, Henry Hub, TTF Jun-26, JKM, wheat). `iron_ore` (present in
  gold_pivot) was **not** copied — not in the network node list for this study;
  it can be added with provenance if Gate 1's design calls for it.
- **Assembly tooling:** `code/build_connectedness_compendium.py` lives inside the
  compendium for auditability; it reads `../gold_pivot/` (read-only) and writes
  only inside `connectedness/`.
- **Reused short-history series retained:** the 2024+ FX and 2022+ gold copies are
  kept for the Hormuz window and hash-continuity, but flagged insufficient for the
  Gate-1 multi-episode window (DATA_PROVENANCE §2); long-history refetch is PENDING.

## Open items deferred to the human (PI)

- **Gate 1 verdict + framing/venue ambition** — the agent runs Gate 1 next and
  HALTS; the PI rules (PROJECT_SPEC §2).
- **R environment** — `R`/`Rscript` are NOT available in this environment. The
  ConnectednessApproach (TVP-VAR) + rmgarch (DCC-GARCH) estimation needs an
  R-capable environment, or the PI approves a Python TVP-VAR equivalent. See
  REPLICATION.md.
- **Network access for Gate-1 fetches** — VIX, GPRD, and long-history gold/FX/TTF
  require network egress the sandbox lacks (FRED keyed API is reachable with
  `FRED_API_KEY`; Yahoo/matteoiacoviello may not be). The PI provisions
  credentials/egress or a network-enabled run.
- **Duplicate PI planning docs** in `gold_pivot/` (root vs `paper/`) — unrelated
  to this compendium; noted for cleanup at the PI's discretion.
