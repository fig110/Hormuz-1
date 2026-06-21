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

## Update (2026-06-21) — R environment RESOLVED (was an open item above)

The R tooling open item is resolved. R was provisioned in USERSPACE (no sudo;
apt needs a password this environment does not grant, and no conda/brew existed)
via a bootstrapped micromamba env, because conda-forge + CRAN egress is open here
(only FRED/Yahoo are blocked). Installed and **load-verified**:
- R 4.5.3; `ConnectednessApproach` 1.0.4 (TVP-VAR/QVAR), `rmgarch` 1.4.2 /
  `rugarch` 1.5.5 (DCC-GARCH), `frequencyConnectedness` 0.2.4 (Baruník-Křehlík
  frequency-domain), `xts` 0.14.2, `zoo` 1.8.15.
- A TVP-VAR `ConnectednessApproach()` smoke test ran end-to-end and returned a TCI.
Exact rebuild commands are in REPLICATION.md §0.2. The env lives at
`~/micromamba/envs/renv` (outside the compendium, as a system R would be); invoke
with `~/micromamba/bin/micromamba run -n renv Rscript ...`.

Consequence: Gate 1 no longer needs an external R environment or a Python TVP-VAR
substitute — the R estimation stack is available here. The remaining Gate-1
blocker is DATA egress only (FRED keyed API needs FRED_API_KEY; Yahoo `^VIX` and
matteoiacoviello GPR need open egress), per DATA_PROVENANCE §3.
