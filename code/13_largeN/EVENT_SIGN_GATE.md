# Hormuz — 1D Event-Sign Gate (count CLEAN sign-unambiguous events by direction)

- **Scope**: `flagship-largeN` (new partition `code/13_largeN/`, sibling-additive)
- **Session date**: 2026-06-09
- **Authoring agent**: Claude Code (Opus 4.8), under CLAUDE.md §15 + §15.5
- **Purpose**: the single fork-governing fact for Path 4 (large-N exposure event study, identified by an escalation/de-escalation **sign-flip**) vs Shape B (ship the verified single-event daily paper at honest scope). Path 4's identification needs **both arms populated by ≥2 CLEAN, sign-unambiguous, non-entangled events.** This gate counts them. It does **not** acquire data, probe vendors, pre-register, or estimate.
- **Relation to prior gate**: extends `code/12_highfreq/EVENT_VERIFICATION_GATE.md` (which established day+direction corroboration for 5 usable events + 1 entangled onset composite, and that minute-UTC/block-trade anchors are unverifiable). This gate applies a **different, coarser** standard — daily-frequency day + direction + **sign-unambiguity** + non-entanglement — and adds the new Mar 26 Tangsiri lead.

## LEAD RESULT (the governing count)

```
CLEAN escalation events (verified, sign-unambiguous, not entangled):   N = 0   []
CLEAN de-escalation events:                                            N = 4   [Mar 23, Apr 7-8, Apr 17, Apr 21]
ENTANGLED:        [Feb 28 onset, Mar 2 Qatar strike, Mar 3 QatarEnergy FM  (ONE composite)]
SET-PIECE (excl): [Mar 11 IEA release (counterintuitive sign), Mar 26 Tangsiri (sign-ambiguous)]
DROP (unverifiable): []
SIGN-FLIP VIABLE (both arms >= 2 clean events)?   NO.
```

The de-escalation arm is well populated (4 clean). **The escalation arm has zero clean, sign-unambiguous events**: the onset is one entangled composite, the IEA release is a counterintuitive set-piece, and the only escalation candidate outside the composite — the Mar 26 Tangsiri assassination — is **sign-ambiguous** (escalation-in-war vs removal-of-the-blockade-architect; see row 6). A sign-flip identification cannot rest on a one-sided design. **Path 4 inherits the single-event fragility regardless of cross-section row count.** The fork points to Shape B.

## Per-event verification table

Sign-unambiguity = is the predicted crude-price sign theoretically unambiguous ex ante? Entanglement = overlapping same-window market mover. All dates verified against primary/wire sources below.

| # | Event | Date | Direction | Sign unambiguous? | Entanglement | Class |
|---|---|---|---|---|---|---|
| 1 | Conflict onset (war begins, IRGC closure) | Feb 28 2026 (Sat) | escalation | yes (crude up) | **weekend gap**; composite | ENTANGLED |
| 2 | Qatar gas-facility strike / IRGC "closed" | Mar 2 2026 (Mon) | escalation | yes | onset composite | ENTANGLED |
| 3 | QatarEnergy force majeure | Mar 3 2026 (date ambiguous 3/4/19/24) | escalation | yes | onset composite + date conflict | ENTANGLED |
| 4 | IEA 400 mb emergency release | Mar 11 2026 (Wed) | escalation-signed | **NO — counterintuitive** (supply release that *raised* crude, read as prolonged-conflict signal) | possible same-day US CPI | **SET-PIECE (excl)** |
| 5 | Trump strike-pause post + Iran denial | Mar 23 2026 (Mon) | de-escalation | yes (crude fell ~$114->$102) | FOMC Mar 17-18 is -5d (not same-day); Iran/Fars denial mutes but does not flip | **CLEAN** |
| 6 | IRGC Navy cmdr Tangsiri killed | Mar 26 2026 (Thu, ~03:00 IRST Bandar Abbas) | nominally escalation | **NO — sign-ambiguous** (war-escalation [crude up] vs removal of the Hormuz-blockade architect + US "abandon posts or die" de-blockade coercion [crude down]) | 3 days after Mar 23 de-escalation; Iran confirmation lagged to Mar 30 | **SET-PIECE (excl)** |
| 7 | US-Iran ceasefire (Iran agrees reopen Hormuz) | Apr 7-8 2026 (Tue) | de-escalation | yes | none material | **CLEAN** |
| 8 | Araghchi "Strait completely open" | Apr 17 2026 (Fri) | de-escalation | yes (strait reopening) | Lebanon-ceasefire co-timing (minor; Hormuz-open is the dominant Hormuz signal) | **CLEAN** |
| 9 | Ceasefire extension | Apr 21 2026 (Tue) | de-escalation | yes | blockade-stays caveat (minor; net de-escalation) | **CLEAN** |

### Primary sources + <=15-word snippets (verified dates)

- **Onset / closure (Feb 28 / Mar 2)** — S&P Global, 2026-02-28: "Iran claims Hormuz is shut down after IRGC threat to shipping." Wikipedia *2026 Strait of Hormuz crisis*: "blocked by Iran since 28 February 2026"; IRGC "officially confirmed … closed" on Mar 2.
- **Mar 3 force majeure (DATE CONFLICT)** — FDD 2026-03-03; Euronews 2026-03-04 "force majeure as attacks halt LNG"; CNBC 2026-03-19 "17% of Qatar's LNG capacity"; Al Jazeera 2026-03-24 "force majeure on some LNG contracts." Four candidate dates.
- **Mar 11 IEA release** — provenance-anchored `docs/verification/iea_400mb_release_march_11_2026.md`: "make 400 million barrels … available." Counterintuitive price response (crude rose) = SET-PIECE.
- **Mar 23 Trump pause** — web/wire: "On March 23, Trump postponed his attack … Brent crude prices fell from US$114 to US$102"; Fars News "denied there had been any negotiations."
- **Mar 26 Tangsiri** — Al Jazeera 2026-03-26: "Iranian naval commander Alireza Tangsiri killed in attack, Israel says"; JPost: IRGC Navy chief "behind blocking of Strait of Hormuz"; strike ~3 a.m. local Bandar Abbas; IRGC (PressTV) confirmed martyrdom 2026-03-30.
- **Apr 7-8 ceasefire** — Al Jazeera 2026-04-07: "Trump announces two-week ceasefire as Iran agrees to reopen Hormuz."
- **Apr 17 Araghchi** — Al Jazeera / CNBC / Euronews 2026-04-17: "Strait of Hormuz 'completely open'."
- **Apr 21 extension** — CNBC / CNN 2026-04-21: "Trump extends ceasefire in Iran."

## Why the escalation arm cannot be populated

1. **Onset (Feb 28 – Mar 2 – Mar 3) is one entangled composite** — Feb 28 is a Saturday (weekend price gap), the Mar 2 IRGC closure and Mar 2-3 Qatar strike/force-majeure land on the same Monday open, and the force-majeure date itself is reported across Mar 3/4/19/24. These cannot be separated into independent clean events; together they are a single onset shock.
2. **Mar 11 IEA release is a counterintuitive set-piece** — a supply *release* that *raised* crude (read as a prolonged-conflict signal). Its sign is argued-after-the-fact; by the gate's own rule such events cannot enter a sign-consistency test.
3. **Mar 26 Tangsiri is sign-ambiguous** — killing the commander who personally ran the Hormuz blockade is double-signed: war escalates (crude up) vs the blockade's architect is removed under explicit US de-blockade coercion (crude down). Not theoretically unambiguous ex ante; excluded.

There is **no fourth escalation candidate** in the lead list. The escalation arm is structurally one entangled onset event plus two sign-disqualified events. It cannot reach the >=2 clean threshold a sign-flip test requires.

## GATE VERDICT

**SIGN-FLIP NOT VIABLE.** De-escalation arm: 4 clean. Escalation arm: 0 clean. A sign-flip identification needs both arms; this design is one-armed. Path 4's identification does not clear this gate **regardless of how many commodity rows the cross-section contains** — the row count was never the binding constraint; the sign-flip across clean both-direction events is, and it fails on the escalation side. This is the decisive fact for the Path-4-vs-Shape-B fork: **it favours Shape B** (ship the verified single-event daily paper at honest scope, with the intraday/PortWatch layers as corroboration), not Path 4.

This is a fail-closed result on Path 4's identification, surfaced for the PI fork decision. No data acquired; no design pre-registered; no estimation run.
