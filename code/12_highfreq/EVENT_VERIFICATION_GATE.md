# Hormuz HF — Phase B: Timestamp Verification Gate (Task 1)

- **Scope**: `flagship-highfreq` (new partition `code/12_highfreq/`, sibling-additive)
- **Session date**: 2026-06-09
- **Authoring agent**: Claude Code (Opus 4.8), under CLAUDE.md §15 + §15.5 verification-first discipline
- **Status**: **SURFACE-AND-STOP** — the gate does not pass to the standard the leak-adjusted design requires. See §4 verdict. No analysis window is drawn (correct: window-drawing is gated on this).

This document records a genuine verification attempt against the candidate
event list. It does **not** fabricate timestamps. Per the gate's own rule —
"if any event's timestamp cannot be authoritatively verified, flag it and DO
NOT pass it through the gate" — cells that could not be verified are marked
`UNVERIFIED`, not filled with plausible-looking numbers.

## 0. What "verify" means here, and the access limit (stated up front)

The gate demands, per event: (a) date, (b) **time-to-the-minute in UTC**,
(c) direction, (d) **documented pre-headline block-trade timestamp** if any,
(e) macro-release overlap. It names the authoritative source class:
**LSEG/Refinitiv, Bloomberg, exchange records, primary news wires with
timestamps**.

**Access reality of this session.** The agent has open web search/fetch but
**no access to LSEG/Refinitiv, Bloomberg terminal, exchange tick records, or
CFTC block-trade records.** Open web reliably corroborates each event at the
**day + direction** level (multiple reputable outlets: Al Jazeera, S&P
Global, CNBC, CNN, Reuters-derived, Wikipedia "2026 Strait of Hormuz crisis").
It does **not** deliver minute-level UTC headline timestamps, and it delivers
**zero** of the claimed pre-headline block-trade timestamps. The block-trade
times in the candidate list (`~10:49-10:50 UTC`, `~6:49-6:50 NY`,
`~19:54 UTC`, "block ~20 min prior") trace **only** to the prompt's
"feasibility research" and could not be matched to any accessible record.
They are the exact confabulation-risk class that §15.5 exists to catch, and
they are **load-bearing**: the leak-adjusted window anchors on them.

## 1. Per-event verification table

Columns: Day = calendar date corroborated; Dir = direction corroborated;
Min-UTC = headline time-to-the-minute in UTC verified against an authoritative
timestamped source; Block = pre-headline block-trade timestamp verified;
Macro = same-day major macro release overlap; Class = gate classification.

| # | Event (candidate) | Day | Dir | Min-UTC | Block-trade | Macro overlap | Class |
|---|---|:--:|:--:|:--:|:--:|---|---|
| 1 | Feb 28 2026 conflict onset (war begins; IRGC closure) | ✅ (Sat) | ✅ escalation | ❌ UNVERIFIED | n/a | none (FOMC Mar 17-18, +18d) | **ENTANGLED** |
| 2 | Mar 2 2026 Qatar gas-facility attack / IRGC "closed" | ✅ (Mon) | ✅ escalation | ❌ UNVERIFIED | none | **ENTANGLED** (onset composite) |
| 3 | Mar 3 2026 QatarEnergy force majeure | ⚠️ DATE AMBIGUOUS | ✅ escalation | ❌ UNVERIFIED | none | **ENTANGLED** + date conflict |
| 4 | Mar 11 2026 IEA 400 mb emergency release | ✅ (Wed) | ✅ supply-relief (price-down) | ❌ UNVERIFIED | ⚠️ **US Feb-CPI ~Mar 11-12 (FLAG)** | **DROP-pending-minute** |
| 5 | Mar 23 2026 Trump pause + Iran denial | ✅ (Mon) | ✅ de-escalation (Brent ~$114→$102) | ❌ UNVERIFIED | ❌ block ~10:49 UTC UNVERIFIED | none same-day (FOMC Mar 17-18, −5d) | **DAY-CLEAN; gate-FAIL** |
| 6 | Apr 7-8 2026 US-Iran ceasefire | ✅ (Tue) | ✅ de-escalation | ❌ UNVERIFIED | ❌ block ~6:49 NY UNVERIFIED | none | **DAY-CLEAN; gate-FAIL** |
| 7 | Apr 17 2026 Araghchi "Strait completely open" | ✅ (Fri) | ✅ de-escalation | ⚠️ X-post exists, not fetched/authoritative | ❌ block "~20 min prior" UNVERIFIED | none | **DAY-CLEAN; gate-FAIL** |
| 8 | Apr 21 2026 ceasefire extension | ✅ (Tue) | ✅ de-escalation | ❌ UNVERIFIED | ❌ block ~19:54 UTC UNVERIFIED | none; TTF dark at ~20:10 UTC (crude-only — operational note correct) | **DAY-CLEAN; gate-FAIL** |

### Day + direction corroboration (web sources, ≤15-word snippets)

These establish the events are **real at day level** — the project is not
built on fiction at the event-existence layer. They are **not** minute-level
gate clearance.

- **Onset (Feb 28 / Mar 2)**: S&P Global, "Iran claims Hormuz is shut down after IRGC threat to shipping" (2026-02-28); Wikipedia *2026 Strait of Hormuz crisis*: "blocked by Iran since 28 February 2026"; IRGC "officially confirmed that the strait was closed" on 2 March.
- **Mar 3 force majeure — DATE CONFLICT**: FDD 2026-03-03; Euronews 2026-03-04 ("QatarEnergy declares force majeure as attacks halt LNG"); CNBC 2026-03-19 ("17% of Qatar's LNG capacity"); Al Jazeera 2026-03-24 ("force majeure on some LNG contracts"). The formal contract-level force majeure and the physical production halt are **different dates**; the lead "Mar 3" is one of at least four candidate dates.
- **Mar 11 IEA release**: already provenance-anchored at `docs/verification/iea_400mb_release_march_11_2026.md` ("make 400 million barrels … available"). Day CONFIRMED; minute UNVERIFIED.
- **Mar 23 Trump pause**: web — "On March 23, Trump postponed his attack … Brent crude prices fell from US$114 to US$102"; Fars News "denied there had been any negotiations." Day + direction CONFIRMED; **exact time not provided by any source searched.**
- **Apr 7 ceasefire**: Al Jazeera 2026-04-07, "Trump announces two-week ceasefire as Iran agrees to reopen Hormuz." Day + direction CONFIRMED.
- **Apr 17 Araghchi**: Al Jazeera / CNBC / Euronews 2026-04-17, "Strait of Hormuz 'completely open'"; an X post (`x.com/araghchi/status/…`) exists and would carry a timestamp but was not fetched and is not an authoritative financial-tape record.
- **Apr 21 extension**: CNBC / CNN 2026-04-21, "Trump extends ceasefire in Iran." Day + direction CONFIRMED.

## 2. The Feb 28 – Mar 3 composite (per design decision 3)

Feb 28 2026 is a **Saturday**; Mar 1 a Sunday. The onset headline lands on a
weekend market gap, so its price realization is entangled with the Monday
Mar 2 open and the Mar 2-3 Qatar attack / force-majeure cluster. Combined with
the Mar 3 force-majeure **date ambiguity** (Mar 3 / 4 / 19 / 24 across
sources), the entire Feb 28 – Mar 3 window is **ONE ENTANGLED composite**, not
separable intraday events. This matches design decision 3 and is **not** a
clean minute-anchored event. It does not enter the clean-event list.

## 3. Macro-overlap flags

FOMC 2026 (verified, `docs/verification/fomc_calendar_2026.md`): Jan 27-28,
Mar 17-18, Apr 28-29, Jun 16-17, … **No candidate intraday window shares a
day with an FOMC meeting** (Mar 23 is +5 days after Mar 17-18; Apr events
precede Apr 28-29). FOMC overlap: clean for all.

**CPI flag (Mar 11):** US CPI for February is conventionally released ~Mar
11-12. The Mar 11 IEA-release event therefore carries a **potential same-day
CPI overlap** that must be checked against the BLS release calendar before any
Mar 11 window is drawn. No verified BLS-calendar provenance exists in-repo;
flagged, not resolved.

## 4. GATE VERDICT — SURFACE-AND-STOP

- **Events verified at the full gate standard (day + minute-UTC + block-trade): 0.** No event's headline time-to-the-minute, and **none** of the block-trade timestamps, could be verified against the authoritative source class the gate names.
- **Events corroborated at day + direction: 5 usable** (Mar 23, Apr 7-8, Apr 17, Apr 21 de-escalations; Mar 11 IEA-release escalation/relief) **+ 1 entangled composite** (Feb 28 – Mar 3).
- The **leak-adjusted window design anchors on block-trade timestamps that are entirely unverified** (and bear the hallmarks of confabulated precision). Drawing a leak-adjusted window now would repeat the exact failure mode the gate exists to prevent (the prior "Mar 4 anchor wrong by 19 days and wrong in sign").

**No event passes the gate this session.** This is the correct fail-closed
outcome, not a shortfall: a padded list with unverified minute/block-trade
anchors is failure; an honest "day-real, minute-unverified, block-trade-
unverified" record is success.

### What is required to clear the gate (PI action)

1. **Minute-level UTC headline timestamps** from an authoritative timestamped wire (LSEG/Refinitiv news, Bloomberg, or the primary outlet's machine-readable timestamp) for the 4 de-escalation events + Mar 11.
2. **Block-trade records** — the CFTC-review block trades are the anchor of the leak-adjusted design; their existence and timestamps must come from the CFTC review record or exchange block-trade reporting, not from secondary "feasibility research." If they cannot be sourced, the leak-adjusted design reverts to a public-headline anchor with the pre-window drift model as the contamination diagnostic (design decision 1 still runs, but anchored at the verified headline minute).
3. **BLS CPI release calendar** to resolve the Mar 11 overlap flag.
4. **Resolution of the Mar 3 force-majeure date** (physical halt vs contractual FM) — but this event is inside the entangled composite regardless.

Until 1-2 are provided, the clean-event list is **empty at the gate standard**;
at a relaxed day+direction standard it is the 5 events above, which can be
carried into design discussion but **not** into a leak-adjusted window.
