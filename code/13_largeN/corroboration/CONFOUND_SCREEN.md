# De-escalation corroboration — per-window confound screen (Task 1)

- **Scope**: `flagship-corroboration` (new file; does not rewrite the read-only gate docs)
- **Session date**: 2026-06-09 (Shape B build session 3)
- **Status**: **SURFACE-AND-STOP.** The screen yields **2 clean independent windows** — below the ~3 threshold the spec sets. **No slopes were computed** (Task 2 is gated on ≥3 clean windows; the screen runs first, by design). No pooled statistic of any kind was computed. The PI decides whether the daily exhibit ships at all, or whether intraday acquisition is the only way to get a defensible corroboration.
- **Built to** `code/13_largeN/CORROBORATION_SPEC.md` and the session claim ceiling.

## Claim ceiling (governs everything; reproduced so it cannot drift)

> "Even at daily resolution, the Hormuz-exposure ordering is preserved across [X] de-escalation days with controls flat — CONSISTENT WITH, and NOT independent confirmation of, the chokepoint reading."

Forbidden anywhere: "identifies," "confirms," "establishes," "proves," "demonstrates the chokepoint effect." This screen returns before the ceiling is ever tested, because the exhibit does not clear the viability gate.

## Window construction ([-1,+1] business days; pre-specified, not shopped)

| Event | Date (wd) | Window [-1,+1] bdays |
|---|---|---|
| Mar 23 (Trump pause) | 2026-03-23 (Mon) | 2026-03-20 .. 2026-03-24 |
| Apr 7-8 (ceasefire) | 2026-04-07/08 (Tue/Wed) | 2026-04-06 .. 2026-04-09 |
| Apr 17 (Araghchi "open") | 2026-04-17 (Fri) | 2026-04-16 .. 2026-04-20 |
| Apr 21 (ceasefire extension) | 2026-04-21 (Tue) | 2026-04-20 .. 2026-04-22 |

## (a) Window-overlap check — **FAIL for Apr 17 / Apr 21**

The Apr 17 window ends **2026-04-20 (Mon)** (the +1 business day after Fri Apr 17). The Apr 21 window begins **2026-04-20 (Mon)** (the −1 business day before Tue Apr 21). **The two windows share 2026-04-20 — they touch.** At the pre-specified [-1,+1] resolution, Apr 17 and Apr 21 are **not independent**: they collapse to a single ~one-week de-escalation window (2026-04-16 .. 2026-04-22), not two. Narrowing the windows post hoc to separate them would be window-shopping and is forbidden. Mar 23 and Apr 7-8 do not overlap any other window.

→ **Independent windows: 3, not 4** (Mar 23; Apr 7-8; Apr 17∪Apr 21 composite).

## (b) Same-day large-mover check (primary/timestamped sources)

| Window | Large non-Hormuz oil mover in window? | Source (≤15-word snippet) | Routine inventory prints (standing caveat) |
|---|---|---|---|
| **Mar 23** [03-20..03-24] | None found. De-escalation (Trump pause; Brent ~$114→$102) is the dominant mover. No OPEC decision, no FOMC/CPI (FOMC Mar 17-18 ended −5d; minutes ≈ Apr 8; Feb CPI was Mar 11). | — | API Tue 03-24 (routine; not a verified large surprise) |
| **Apr 7-8** [04-06..04-09] | **YES — OPEC+ production decision.** OPEC+ met **Apr 5 2026** and agreed a **+206 kb/d output hike for May**; impact lands on the Apr 6 (Mon) open = the window's −1 boundary. Bearish-crude, the **same direction** as the de-escalation → unseparable same-direction confound. | Al Jazeera 2026-04-05: "OPEC+ agrees to hike oil output, warns of slow recovery after attacks"; opec.org pr 5-april-2026 | API Tue 04-07 + EIA Wed 04-08 (routine) |
| **Apr 17** [04-16..04-20] | None found. Araghchi "Strait completely open" (de-escalation) dominant. No OPEC decision (next OPEC+ ≈ May 3). No FOMC/CPI. | Al Jazeera 2026-04-17: "Strait of Hormuz 'completely open'" | none in window (Thu-Fri-Mon: no API-Tue / EIA-Wed) |
| **Apr 21** [04-20..04-22] | None found beyond routine prints. Ceasefire extension (de-escalation) dominant. | CNBC 2026-04-21: "Trump extends ceasefire in Iran" | API Tue 04-21 + EIA Wed 04-22 (routine) |

Routine weekly inventory prints (API Tue / EIA Wed) recur in almost every daily oil window; they are recorded as a **standing daily-frequency caveat** (part of why the daily claim is bounded — the claim ceiling's "refiner margins, broad risk sentiment, the dollar" point made concrete), not as per-window flags, *unless* a verified large surprise is found. None was found this session. The OPEC+ Apr 5 decision is a different class — a scheduled production-policy event with a documented direction — and **is** a flag.

## (c) Classification

| Window | Class | Reason |
|---|---|---|
| Mar 23 | **CLEAN** | no large non-Hormuz mover; standing inventory caveat only |
| Apr 7-8 | **FLAGGED** | OPEC+ Apr 5 +206 kb/d hike contaminates the Apr 6 boundary, same-direction |
| Apr 17 ∪ Apr 21 | **CLEAN (as one composite)** | no large mover; but the two are non-independent (overlap at Apr 20) and count as **one** window, not two |

**Clean independent windows: 2** (Mar 23; the Apr 17/Apr 21 composite). Apr 7-8 is FLAGGED. The fourth nominal window (Apr 21) is absorbed into the Apr 17 composite by the overlap.

## Verdict — SURFACE-AND-STOP (2 clean < ~3)

Two clean independent windows is below the spec's "~3 clean windows" viability floor. Per the spec: *"a corroboration exhibit on <3 clean windows is too thin and the PI decides whether it ships at all."* Two structural facts drive this, neither shoppable:
1. **Apr 17 and Apr 21 overlap** at the pre-specified [-1,+1] resolution → they are one window, not two.
2. **OPEC+ Apr 5 +206 kb/d hike** contaminates the Apr 7-8 window in the same (bearish-crude) direction as the de-escalation → not cleanly attributable to Hormuz.

No slopes were computed (the screen gates the build). No pooled statistic was computed anywhere.

### PI decision points
- **Ship a 2-window daily exhibit, heavily caveated?** Possible but thin — two clean windows is a weak corroboration even under the "consistent with, not confirmation" ceiling, and a referee will note the OPEC+ Apr 5 confound on the one April-onset event and the Apr 17/21 collapse.
- **Go intraday?** Intraday windows (minutes, not days) could (i) separate the Apr 5 OPEC+ impact from the Apr 7-8 ceasefire if their minute-stamps differ, and (ii) separate Apr 17 from Apr 21 cleanly. But intraday acquisition is **blocked pending vendor credentials** (`DATA_ACQUISITION_SPEC.md`), and the minute/block-trade timestamps remain unverified (`EVENT_VERIFICATION_GATE.md`). Intraday raises the ceiling but is not free.
- **Drop the de-escalation corroboration entirely** and rest Shape B on the headline cross-section + term-structure + gas concession (without the de-escalation turn). The gas-placebo turn draft (`GAS_PLACEBO_TURN_DRAFT.md`) presupposes this exhibit; if the exhibit does not ship, the turn's de-escalation clauses must be cut or the concession must not lock.

This screen is surfaced for the PI fork decision. Nothing downstream is built.
