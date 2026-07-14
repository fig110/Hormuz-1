# BAM European-benchmark acquisition — status report (Deliverable, A1 directed sequence step 1)

2026-07-15. Per PI ruling: acquire ICE Low-Sulphur Gasoil and a contemporaneous
European gas contract for the BAM onset window (2024-02-21 + 5 sessions), under
standard manifest/provenance discipline, before writing any assembly code.
**Full attempt log:** `docs/acquisition_failures.md` §"BAM Object-1 European-benchmark
acquisition". Nothing below has been written to the manifest yet — see disposition.

## Leg 1 — Gasoil: FAILED, no acquirable free instrument

Probed yfinance (`QS=F`, `LGO=F`, `ULSD=F`, `GAS.L`) and stooq (`lgo.f`, `qs.f`) — no
reachable ICE Gasoil series. Yahoo's tickers for these symbols don't resolve; stooq
returns a JavaScript proof-of-work challenge that a documented HTTP GET cannot pass
(not attempted to defeat — that would cross from "fetch" into "scrape/evade", outside
this project's acquisition discipline). `HO=F` (NY Harbor Heating Oil) does resolve but
is the same US-Atlantic-basin instrument PI already rejected in principle for diesel —
not substituted.

**Per A1's directed sequence step 4: this leg has no acquirable instrument under
agent-network access. It drops from BAM's exposed set unless PI can source it (paid
feed, institutional access, or a different free venue not tried here).**

## Leg 2 — European gas: PARTIAL — a series exists, but not the roll-clean kind PI asked for

The flagship's method (a specific fixed-month contract with no in-window roll, e.g.
`TTFM26.NYM`) is **not reproducible for a 2024 window**: Yahoo only lists currently-
active futures contracts, and every fixed-month TTF contract that covered Feb 2024 has
since expired and been delisted. Probed `TTFH24.NYM`/`TTFJ24.NYM`/`TTFK24.NYM` — all
404.

What **is** available: the continuous front-month series `TTF=F`, which covers both
the onset window (61 rows, 2024-02-01→03-08) and the fixed 2023-06→10 baseline (106
rows) cleanly. But this is precisely the naive-continuous construction the flagship's
own Phase 1 §9 integrity diagnostic warned against for its own (2026) event — a
continuous front-month can over-state an event-window move by several points when a
contract-boundary roll falls near the window. I did not run an equivalent boundary-date
diagnostic for the BAM window (that would require sourcing ICE's public delivery-month
calendar and is a further acquisition step, not yet taken); a visual scan of daily
closes around 2024-02-21→28 shows no jump that looks like a roll artifact, but that is
observation, not a diagnostic, and I am not treating it as sufficient verification.

## Disposition — HALTING, not deciding

Per PI's directed sequence: "If either fails → the leg drops, logged as A2, resubmit."
Gasoil clearly fails this bar. TTF is genuinely ambiguous — it is NOT a clean pass (no
roll-clean fixed contract exists to fetch) but it is not a hard fail either (a
continuous series with unknown-but-plausibly-small roll contamination is available).
**I am not resolving this myself.** Options for PI:
(a) Accept `TTF=F` continuous with the roll-contamination limitation disclosed as an
    A2 caveat (parallel to how the flagship disclosed diesel's construction-only status)
    — proceed to acquire and manifest it.
(b) Require a roll-boundary diagnostic first (source ICE's TTF delivery calendar,
    check whether a front-month expiry falls inside or near 2024-02-21→02-28) before
    accepting it — I can run this if authorized; it needs one more external fetch (the
    ICE contract-specifications page or a secondary calendar source).
(c) Drop TTF too (both legs empty) — BAM's exposed set for Object-1 becomes empty,
    meaning H1 cannot be tested for BAM at all under the current instrument
    constraints; BAM's contribution to H2–H4 would then be undefined rather than a
    weak/null contrast, a different situation from A1.5's "attenuated or null"
    prediction and one the amendment doesn't currently cover.
(d) Pursue the gasoil leg via PI's paid/institutional access, in which case both legs
    could eventually be genuine and this report is provisional.

Nothing acquired here has been written to `data/raw/` or the manifest. No BAM price
data has been assembled. No estimation code has been written for BAM Object 1.
