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

## Update (2026-06-21) — Pre-Gate-1 egress probe: data egress is largely OPEN

Reachability probe only (no series fetched, no gate run). Findings:
- **FRED keyless CSV** (`fred.stlouisfed.org/graph/fredgraph.csv?id=…`): **REACHABLE
  (HTTP 200, no API key needed)** — a change from the prior sessions where it was
  blocked. Confirmed existing + pullable: VIXCLS (from 1990), DEXJPUS (from 1971),
  DEXUSEU, DEXCAUS, DEXUSUK, DEXSZUS, DEXUSAL (all 200; H.10 long histories ≫ 2019),
  and IR14270 (LBMA long-history gold) 200. So VIX, the 6 long FX, long gold, and
  the FRED-native energy nodes (DCOILBRENTEU/DCOILWTICO/DDFUELNYH/DHHNGSP) are all
  reachable WITHOUT the key.
- **FRED keyed API** (`api.stlouisfed.org`): host LIVE (proper 400 on a dummy key)
  but `FRED_API_KEY` is NOT set this session (the E2 run passed it inline). Not
  needed given the keyless route works; the key remains the robust fallback.
- **GPR daily NOT on FRED** (GPRD/GPR/GPRC all 404). Its primary source
  `matteoiacoviello.com` is **REACHABLE (200)**, incl. `data_gpr_daily_recent.xls`
  (200) — so GPR daily is fetchable from its primary source directly.
- **Yahoo** (`query1.finance.yahoo.com`): **HTTP 429 (throttled)** — reachable but
  rate-limited. Only needed for nodes FRED lacks (continuous TTF/JKM LNG); the
  multi-year haven-flip network can run on FRED-native nodes + GPR without Yahoo.

**Consequence:** Gate 1's tooling (R) AND data egress are now both available.
What runs TODAY: VIX (VIXCLS), long FX (DEX*), long gold (IR14270), FRED energy
nodes, GPR daily (matteoiacoviello) — all from primary sources. What still needs
a decision: continuous long-history LNG (TTF/JKM) depends on throttled Yahoo and
is optional for the network; FRED_API_KEY can be supplied as the keyless-route
fallback. No hard blocker remains for the Gate-1 haven-flip test.

## Update (2026-06-21) — GATE 1 ran to the data boundary, then SURFACE-AND-STOP

Gate 1 (haven-flip) could not produce a verdict: the data fetch is blocked. The
keyless FRED graph host throttles/flaps under automated bulk access (0/13 across
multiple runs; interactive curl succeeds in good windows but the unattended script
does not). NO data and NO verdict were fabricated — per PROJECT_SPEC §4b/§5 a
blocked fetch is a loud surface-and-stop, reported as a protocol success.

The complete pipeline (fetch → TVP-VAR estimate → gate-test) is built and
synthetic-smoke-tested, ready to run end-to-end once data is reachable.

Procedural calls taken:
- Node set for the gate: gold (IR14270 long LBMA), JPY + 5 FX, 4 FRED energy nodes,
  VIX, GPR (13 nodes); LNG (TTF/JKM) omitted per the session task (Yahoo-throttled,
  not load-bearing for the gold/JPY flip).
- curl HTTP-version finding logged: forcing --http1.1 hangs this host; HTTP/2 works
  in good windows but the host still throttles automated bursts.

Deferred to the PI (blocker — please action):
- **Provision `FRED_API_KEY`** (the stable api.stlouisfed.org route; used for E2)
  OR open stable egress to fred.stlouisfed.org's graph CSV host. With the key set,
  re-running the three Gate-1 scripts produces the verdict. The agent HALTS until
  then; it will not run the gate on fabricated or substituted data.
- The Gate-1 framing/venue ruling remains the PI's, to be made FROM the verdict
  once the data is fetched.

## Update (2026-06-21) — GATE 1 RAN on real data → BORDERLINE (leans DISCONFIRM); HALT

PI provided FRED_API_KEY; the keyed FRED API resolved the §5 fetch blocker. Gate 1
ran end-to-end on real 2018-2026 data (1597 common trading days, 13-node TVP-VAR).

**Verdict: BORDERLINE** by the pre-committed rule; substantively **leans DISCONFIRM
of the strong twin-haven-flip headline** — at Hormuz neither gold nor JPY becomes a
net transmitter (both stay net receivers); JPY moves *more* haven-like (delta −5.0,
opposite of the predicted flip, vs +1.1 in Ukraine / +0.6 in Red Sea); gold shows
only a mild non-sign-changing rise (+3.0, the largest across episodes but no zero
crossing). Numbers reported un-rounded in results/GATE1_VERDICT.md. **HALTING** —
the framing/venue ruling is the PI's (per PROJECT_SPEC §2: do not proceed past a
gate without a recorded human ruling).

**Direction-of-truth correction** (PROJECT_SPEC §3.3): planned gold node IR14270
was the MONTHLY nonmonetary-gold import price index (101 obs), not a daily gold
spot → corrected to the source: gold node = Yahoo GC=F daily (GOLD_GCF). The
artifact won; the plan was corrected, not the data.

Procedural: LNG (TTF/JKM) omitted from the gate network per the session task;
node set = gold + JPY + 5 FX + 4 FRED energy + VIX + GPR (13).
