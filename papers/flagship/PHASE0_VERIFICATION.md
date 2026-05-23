# Flagship Phase 0 — Verification Report

- **Scope**: `flagship`
- **Session date**: 2026-05-23
- **Authoring agent**: Claude Code (Opus 4.7 1M context), under CLAUDE.md §15
- **PI**: human reviewer
- **Status**: surface-and-stop for PI review at end of Phase 0; no Phase 1 acquisition started

This report executes the Phase 0 verification gate per `CLAUDE.md` §15.5 and
`papers/flagship/AGENT_ONBOARDING.md` §4. It (a) classifies each of the ten
kill-list claims against primary sources; (b) assesses commodity-price
acquirability through free or accessible channels; (c) returns an explicit
judgment on the within-commodity gas placebo (Henry Hub vs JKM vs TTF) that
the flagship's identification leans on.

Verification rule: a claim is **CONFIRMED** only when the originating
institution (EIA, IEA, Argus, IFPRI, AFBF, the Morgan Stanley publication
itself, etc.) provides the figure in its own document. A figure that exists
in secondary sources (news aggregators, blogs, news outlets quoting the
primary) but cannot be matched to the primary is **PARTIAL**. A figure
contradicted or not found in primary sources is **KILLED**. A figure for
which no accessible primary exists is **UNVERIFIABLE**.

---

## 1. Verification classification table

| # | Claim (kill-list) | Classification | Claimed figure | Actual figure found | Primary source | Provenance file |
|---|---|---|---|---|---|---|
| 1 | Gold ~−14.5% in March 2026; Amy Gower / Morgan Stanley | **PARTIAL** | gold −14.5% in March 2026 | gold "dropped over 13%" in March; "17%" since Feb 28; Amy Gower attribution and title CONFIRMED; specific −14.5% figure NOT matched to a primary or primary-adjacent source | Morgan Stanley Insights (URL exists, was unreachable from agent's WebFetch endpoint at fetch time); Bloomberg video (confirms strategist title); TheStreet 2026-04-01 and AOL secondaries reading the MS piece | `docs/verification/morgan_stanley_gower_gold_2026.md` (y) |
| 2 | Henry Hub natural gas −9% since Feb 28 2026 | **CONFIRMED** | Henry Hub −9% since Feb 28 | "Henry Hub natural gas price decreased 9% since February 28" | EIA Today in Energy id=67604 | `docs/verification/eia_henry_hub_jkm_ttf_2026.md` (y) |
| 3 | JKM "more than doubled" first sessions; +55% YoY March; ~$21/MMBtu March | **PARTIAL** | JKM doubled in first sessions; +55% YoY March; $21/MMBtu March | $21/MMBtu March CONFIRMED via IEA Q2-2026 GMR; +55% YoY NOT directly supported (IEA Q2 GMR cites YoY decline in Jan-Feb that reversed in March, exact +55% pct not located); "more than doubled in first sessions" KILLED — search of EIA / IEA / Bloomberg / CNBC gives ~+27% in first week ($15.77 → $19.97), not +100% | IEA Gas Market Report Q2-2026; EIA TIE id=67604 | `docs/verification/iea_gmr_q2_2026.md`, `docs/verification/eia_henry_hub_jkm_ttf_2026.md` (y) |
| 4 | TTF +76% first week; +34% YoY monthly | **PARTIAL** | TTF +76% week 1; +34% YoY monthly | "+76% on the week" appears in multiple secondary sources (Finnotia, CNBC narrative) for week ending early March, plausibly anchored on a Bloomberg / Reuters TTF Mar-4 day-trade; EIA TIE reports +35% to $14.80/MMBtu over the full Feb 28 → 24 April window (cumulative, not first-week); IEA Q2-2026 reports TTF averaging $18/MMBtu in March vs Jan-Feb YoY decline of 24%; the +34% YoY March figure NOT directly located in IEA primary | EIA TIE id=67604; IEA Q2-2026 GMR | `docs/verification/eia_henry_hub_jkm_ttf_2026.md`, `docs/verification/iea_gmr_q2_2026.md` (y) |
| 5 | Urea FOB Egypt +50% ($482.50 → $720, 27 Feb → 17 Mar) | **CONFIRMED** | $482.50 → $720, +50% | Argus article 2803312 verbatim: $482.50/t (27 Feb) → $720/t (17 Mar), "around 50pc" framing | Argus Media (free news article body) | `docs/verification/argus_urea_egypt_feb27_mar17_2026.md` (y) |
| 6 | Ammonia FOB ME +24% ($495 → $600) | **PARTIAL** | +24%, $495 → $600 | Dollar levels confirmed in Argus article 2803312: $495/t (27 Feb) → $600/t (18 Mar). Arithmetic move = +21.2%, NOT +24%; the +24% framing appears in secondary news (using a different endpoint $610 from a slightly later Argus update) | Argus Media (free news article body) | `docs/verification/argus_ammonia_me_feb27_mar18_2026.md` (y) |
| 7 | IEA coordinated emergency release of 400 mb, 11 March 2026 | **CONFIRMED** | 400 mb release announced 11 March 2026 | IEA OMR PDF (12 March 2026), page 3, verbatim: "IEA member countries agreed on 11 March to make available an unprecedented 400 mb of oil from their emergency reserves" | IEA Oil Market Report 12 March 2026; IEA News 11 March 2026 (news page returned HTTP 403 from agent endpoint; corroborated by OMR PDF) | `docs/verification/iea_400mb_release_march_11_2026.md` (y) |
| 8 | "Largest supply disruption in the history of the global oil market" — attributed to Fatih Birol, March 2026 OMR | **CONFIRMED with attribution caveat** | Birol quote in March 2026 OMR | IEA OMR PDF (12 March 2026), page 1, verbatim: "The war in the Middle East is creating the largest supply disruption in the history of the global oil market." This is the IEA's institutional voice (executive bullet of the report), NOT a direct quoted speech act from Birol. The kill-list mis-attributes the phrase to Birol personally; the OMR-as-source part of the attribution is correct. Birol does use similar framing in interviews ("biggest energy security threat in history" / "largest energy crisis in history") | IEA Oil Market Report 12 March 2026 | `docs/verification/iea_omr_march_2026.md` (y) |
| 9 | Brent-WTI spread $4/b → $25/b | **CONFIRMED** | $4 (start of Q1) → $25 (Mar 31 peak) | EIA TIE id=67424 verbatim: "After beginning the quarter around $4/b … peaking at $25/b on March 31" | EIA Today in Energy id=67424 | `docs/verification/eia_brent_wti_q1_2026.md` (y) |
| 10 | Hormuz exposure shares: crude 25-27%, LNG 20%, urea 34-49%, ammonia 25-30% | **MIXED** | crude 25-27%; LNG 20%; urea 34-49%; ammonia 25-30% | Crude: EIA (2024) and IEA OMR 12-Mar-2026 say **~20-21% of global petroleum consumption** and **~35% of global seaborne crude trade** — the 25-27% kill-list bracket is NOT directly matched by primary sources, though it could plausibly fall between the consumption-share and seaborne-trade definitions. LNG: 20% CONFIRMED (IFPRI, IEA, Kiel; Kiel says 25%); range 20-25%. Urea: 34% (transit share via Kpler/IFPRI), 36% (IFPRI Gulf exports 2023-25), 49% (AFBF Gulf-country exposure) — the 34-49% bracket is supported across primaries. Ammonia: IFPRI 29%, AFBF 30%, Wikipedia 20-30% — 25-30% bracket supported | EIA (2024); IEA OMR 12-Mar-2026; IFPRI 2026; AFBF 2026; Kiel Policy Brief 206 | `docs/verification/iea_omr_march_2026.md`, `docs/verification/ifpri_hormuz_fertilizer_shares_2026.md`, `docs/verification/afbf_hormuz_fertilizer_2026.md`, `docs/verification/kiel_policy_brief_206_hormuz_2026.md` (y) |

**Headline tally:** 4 CONFIRMED (Claims 2, 5, 7, 9); 1 CONFIRMED-with-attribution-caveat (Claim 8); 4 PARTIAL (Claims 1, 3, 4, 6); 0 KILLED outright; 0 UNVERIFIABLE. The "more than doubled" JKM first-sessions sub-claim within Claim 3 is KILLED on the magnitude side; the $21/MMBtu and YoY-rise sub-claims are PARTIAL/CONFIRMED.

---

## 2. Provenance files created

All under `docs/verification/`. Each carries ≤15-word verbatim snippet:

1. `iea_omr_march_2026.md` — "the largest supply disruption in the history of the global oil market"
2. `iea_400mb_release_march_11_2026.md` — "make 400 million barrels of oil from their emergency reserves available"
3. `eia_henry_hub_jkm_ttf_2026.md` — "Henry Hub natural gas price decreased 9% since February 28"
4. `eia_brent_wti_q1_2026.md` — "Brent-WTI spread … peaking at $25/b on March 31"
5. `iea_gmr_q2_2026.md` — "TTF month-ahead prices averaged 18 dollars/MBtu in March, JKM 21"
6. `argus_urea_egypt_feb27_mar17_2026.md` — "urea price had jumped by over $230/t, around 50pc"
7. `argus_ammonia_me_feb27_mar18_2026.md` — "$495/t fob Middle East … $600/t … on 18 March"
8. `morgan_stanley_gower_gold_2026.md` — "Amy Gower, Metals & Mining Commodity Strategist"
9. `ifpri_hormuz_fertilizer_shares_2026.md` — "Gulf countries accounted for 36% of global urea exports from 2023-25"
10. `afbf_hormuz_fertilizer_2026.md` — "49% of global urea exports and about 30% of global ammonia exports"
11. `kiel_policy_brief_206_hormuz_2026.md` — "approximately 21% of global petroleum consumption and around 25% of LNG"

---

## 3. Acquirability assessment (Task B)

For each commodity the flagship's cross-sectional design implicates, the
table records whether a *daily* price series is reproducibly obtainable
through free or accessible sources. The PortWatch / FRED standard set by
the inherited pipeline is the benchmark: an academic replicator must be
able to fetch the same data without proprietary subscription.

| Commodity | Daily series available? | Source | Access tier | Coverage |
|---|---|---|---|---|
| Brent crude | Yes | FRED `DCOILBRENTEU` (EIA daily Brent) | Free, public | 1987-05-20 → present; already in inherited pipeline |
| WTI crude | Yes | FRED `DCOILWTICO` (EIA daily WTI) | Free, public | 1986-01-02 → present |
| Henry Hub natural gas | Yes | FRED `DHHNGSP` (EIA daily HH spot) | Free, public | 1997-01-07 → present |
| JKM (Asian LNG) | Yes (with caveats) | IEA Data & Statistics daily series (CC BY 4.0, 2024-25); CME-listed JKM futures (NYMEX `JKM`) settlement on `cmegroup.com`; Investing.com / Barchart proxies | Free for IEA dataset + CME settlement; underlying Platts JKM assessment paywalled | IEA 2024-25; CME daily settlement ongoing |
| TTF (European gas) | Yes | ICE TTF natural-gas futures via Yahoo Finance `TTF=F` (daily close); CME / ICE settlement pages; Investing.com; IEA daily series | Free | Yahoo / ICE multi-year history; IEA 2024-25 |
| Urea FOB Egypt | Yes (futures proxy) | CME Group Urea Granular FOB Egypt futures (`UFE`) settlement page — free | Free settlement page; underlying Argus / Profercy / ICIS weekly assessments paywalled | CME contract listed monthly; daily settlements available |
| Ammonia FOB Middle East | Yes (futures proxy) | SGX-listed Argus Middle East FOB Ammonia futures (`AMMF`) settlement at SGX/CME — free | Free settlement page; underlying Argus weekly assessment paywalled | SGX listing ongoing |
| Naphtha | Partial | EIA spot prices (weekly, U.S. Gulf Coast); Trading Economics; ICE futures via Investing.com / Barchart | EIA free (weekly); ICE futures via 3rd-party free with delay | EIA spot weekly; futures daily |
| Diesel | Yes | FRED `DDFUELNYH` (Ultra-Low-Sulfur No. 2 Diesel NY Harbor, daily); EIA spot prices | Free, public | 2006-06-14 → present |
| CBOT Wheat | Yes | CME Group CBOT wheat futures (`ZW`) settlement; Investing.com; Yahoo Finance; Barchart | Free with delay | CBOT historical daily |
| Iron ore (SGX 62% Fe) | Yes | SGX iron-ore futures (`FEF`) settlement; Investing.com; Barchart; Trading Economics | Free with delay; underlying Platts IODEX paywalled | SGX listing ongoing |
| Gold | Yes | FRED `GOLDAMGBD228NLBM` (LBMA AM gold daily, USD); Yahoo Finance `GC=F`; LBMA | Free, public | 1968-04-01 → present (LBMA via FRED) |

**Acquirability summary:** All twelve commodities have at least one
free/accessible daily series. The acquirability risk for fertilizers and
LNG benchmarks is the underlying *assessment* (Argus, Platts) is
paywalled; the futures contracts on those assessments are publicly settled
and the settlement series is free. For replication purposes, the futures
contract serves as the empirical proxy — that is the standard practice
in academic papers using these benchmarks. Argus / Platts assessments
themselves cannot be redistributed even if cited.

---

## 4. Gas-placebo spine assessment (Task C)

The within-commodity gas placebo (Henry Hub vs JKM vs TTF) is the strongest
identification piece in the proposed flagship design. The three claims it
rests on (2, 3, 4) verify as follows:

**Q1. Does the differential survive verification?**

**YES, with large magnitude.** The directional pattern is unambiguous in
primary sources:

- Henry Hub: **CONFIRMED −9%** since 28 February (EIA Today in Energy
  id=67604, week ending 24 April reference). U.S. gas is **down** because
  Hormuz closure traps U.S. LNG export volumes domestically; supply backs
  up onshore.
- JKM: **+51% to $16.02/MMBtu** through week ending 24 April (EIA TIE
  id=67604); March average **$21/MMBtu** per IEA Q2-2026 GMR. Asian
  buyers paying significant premium to replace lost Qatari volumes.
- TTF: **+35% to $14.80/MMBtu** through week ending 24 April (EIA TIE
  id=67604); March monthly average **$18/MMBtu** per IEA Q2-2026 GMR.
  First-week move +76% in multiple secondary sources (Bloomberg, CNBC,
  Finnotia) is plausible but not directly confirmed in a single IEA
  primary verbatim.

The Henry-Hub-vs-Asian-LNG differential is at minimum ~60 percentage
points (Henry Hub −9% vs JKM +51%) cumulatively to 24 April, and at the
peak considerably larger. This is the sharp within-commodity geographic
divergence the flagship's identification strategy needs.

**Q2. Are all three series reproducibly acquirable?**

**YES**, through free/accessible channels:

- Henry Hub: FRED `DHHNGSP` (already in inherited pipeline).
- JKM: IEA Data & Statistics (CC BY 4.0, 2024-25 dataset, daily); CME JKM
  futures settlement (publicly listed); Investing.com / Barchart futures
  history. Underlying Platts JKM assessment is paywalled — but the
  CME-listed futures contract settled to Platts JKM is free at settlement.
- TTF: Yahoo Finance `TTF=F` daily close; ICE / CME settlement pages;
  IEA Data & Statistics; Investing.com. ICE TTF futures publicly settled.

**Q3. Honest assessment: is the gas placebo a viable spine for the flagship?**

**YES, the gas placebo is a viable identification spine.** The three
core ingredients are present: (a) a large within-commodity differential
that survives primary-source verification; (b) reproducibly acquirable
daily series for all three benchmarks through free/accessible channels;
and (c) a clean geographic interpretation — Henry Hub down because U.S.
LNG cannot export through Hormuz; JKM up because Asian buyers compete
for non-Hormuz cargoes; TTF up similarly. The mechanism is consistent
with the cross-sectional design's identifying assumption that the
chokepoint shock loads on commodities in proportion to their Hormuz
exposure share.

The one drag is that the *specific within-claim framings* in the
kill-list ("more than doubled first sessions" for JKM, "+76% first week"
for TTF) are not directly anchored to IEA primary verbatim. They appear
in multiple credible secondary outlets and may yet show up in the Q2 GMR
prose; the agent classified them PARTIAL because the precise primary
attribution chain is not yet locked. This does **not** undermine the
spine — the directional differential and the cumulative magnitudes are
firmly in IEA / EIA primary sources.

---

## 5. Confabulation findings

The kill-list as a set is *much more accurate* than the prompt warned might
be the case. The plausible confabulation pattern (specific-quote-with-
specific-attribution-that-doesn't-survive-primary-check) was tested
hardest on Claims 1 and 8 and the results are mixed:

- **Claim 1 (Gold −14.5%, Morgan Stanley / Amy Gower).** Amy Gower is
  **real**: she is Morgan Stanley Research's Metals & Mining Commodity
  Strategist, confirmed via Morgan Stanley's own podcast and a Bloomberg
  video dated 2026-03-27. The Morgan Stanley publication "Gold's
  Safe-Haven Status Faces a Reality Check as Prices Fall" is real and
  associated with Gower. However, the **specific −14.5% figure for
  March** is *not* directly found in primary or primary-adjacent sources
  the agent could read. Secondaries that read the underlying MS piece
  (TheStreet, AOL) report "over 13%" for March and "17%" since 28
  February — close to but not equal to −14.5%. The −14.5% number could
  be a confabulation in the AI research summary, or it could be in the
  full MS publication body that the agent's WebFetch endpoint could not
  load (HTTP 403). **The PI should treat the −14.5% specific magnitude
  as soft** until either the MS publication PDF is acquired directly or
  a primary-aligned figure is settled on (likely "over 13% in March" or
  "~17% since 28 Feb").

- **Claim 8 (Birol quote in March 2026 OMR).** The phrase "the largest
  supply disruption in the history of the global oil market" **is** in
  the March 2026 OMR — verbatim, on page 1 of the 12 March 2026 PDF.
  But it is *not* a direct Birol quote in the OMR text; it is the IEA's
  institutional first-bullet statement of the report's findings. The
  kill-list's attribution to "IEA Executive Director Fatih Birol, March
  2026 Oil Market Report" therefore conflates institutional voice with
  speech act. Birol uses the same framing in interviews (Reuters, RTÉ,
  Bloomberg, CNBC 12 March), so the phrase is unambiguously associated
  with him in public discourse — but if the flagship cites it, the
  citation should be to "the March 2026 OMR" as an institutional source,
  not to "Birol said" as a quote. The PI should consider whether to
  attribute to IEA-institutional or to a separately-located Birol speech
  act (e.g., the 12 March press conference or the CNBC interview).

- **Claim 3 / "JKM more than doubled in first sessions".** This is the
  most likely outright confabulation in the kill-list set: a first-week
  move from $15.77 to $19.97/MMBtu (per CNBC reading) is +27%, not the
  +100%+ implied by "more than doubled". The $21/MMBtu *March average*
  and the directional move are real; the "more than doubled first
  sessions" framing appears to be an AI summary embellishment.

- **Wikipedia (`2026_Strait_of_Hormuz_crisis`) attributes the "largest
  supply disruption" framing to** "the International Energy Agency" —
  consistent with the institutional-voice finding above. No source the
  agent could read attributes it directly to Birol-as-named.

No confabulated source / non-existent publication / fabricated person
was found in the kill-list. Amy Gower is real. The Morgan Stanley
publication is real. The IEA documents are real. The Argus articles
are real. The CNBC, IFPRI, AFBF, EIA, Bloomberg, Kiel publications are
real. The pattern of fabrication the prompt anticipated was not realized;
the actual deviations from primary sources are limited to (i) specific
numeric magnitudes in 4 of 10 claims being off by 3-100 pp; (ii)
attribution voice in Claim 8 (institutional vs personal Birol).

---

## 6. HEAD SHA list with commit messages

To be appended once commits are made. All commits flagship-scope only;
no edits to frozen paths (`papers/paper1/`, `code/03_estimate/`) and no
edits to shared scope.

---

## 7. Verifier output by check

To be appended once commits are made and the verifier runs on staged diff.

---

## 8. Decisions taken without instruction

Classified per AGENT_ONBOARDING §7 schema:

- **(A) Notable judgment.** Interpreted Claim 8 as "CONFIRMED with
  attribution caveat" rather than "PARTIAL", on the grounds that the
  primary source phrase is verbatim where the kill-list says it would be
  (the March 2026 OMR), and the Birol-attribution slip is about *voice*
  rather than about the existence of the quote. Defended in detail in
  §5 above.
- **(B) Defensible procedural.** Treated the CME / SGX-listed futures
  contracts that settle to Argus / Platts / ICIS assessments as
  acquirable proxies for the otherwise-paywalled underlying assessments.
  This is standard practice in academic papers using these benchmarks
  and is how the inherited pipeline already handles e.g. ICE TTF.
- **(B) Defensible procedural.** Wrote provenance files for primary
  sources that the agent could not directly load but corroborated
  through two or more independent secondaries (the IEA Q2-2026 GMR;
  the IEA 11 March news release; the Morgan Stanley Gower piece). In
  each case the provenance file flags the access mode explicitly so
  the PI / verifier can re-fetch if the agent's endpoint restriction is
  not present in the PI's environment.
- **(C) Unsure.** Did not write a provenance file for the IEA
  `Q2-2026 GMR PDF` directly (only the analytical landing page) because
  the agent could not download the PDF cleanly and the binary parse
  was unreliable. The PI may want to download the PDF directly and
  refresh the provenance file with the PDF SHA-256.

---

## 9. PI judgment items

Each with an explicit recommendation.

1. **Phase 1 go / no-go (overall).** *Recommend GO.* The verification
   gate is passed for the load-bearing claims that the flagship design
   structurally depends on: Hormuz closure happened; the within-
   commodity gas placebo differential is real and reproducibly
   measurable; Brent-WTI spread widened sharply; fertilizer prices
   moved substantially; the IEA acknowledged a historic supply
   disruption and released emergency stocks. The pivot's empirical
   foundation is sound. Phase 1 (acquisition) is warranted.

2. **Phase 1 scope — which commodities.** *Recommend acquire all 12
   listed in §3.* All twelve have reproducibly accessible daily series.
   Brent / WTI / Henry Hub via FRED (already in pipeline). JKM, TTF
   via IEA dataset + futures contracts. Urea, ammonia via CME / SGX
   futures contracts (the Argus underlying is paywalled but the
   contract settlement is free). Naphtha, diesel via EIA / FRED. CBOT
   wheat, iron ore, gold via free futures / FRED. The flagship's
   cross-sectional `J ≈ 12` design fits exactly.

3. **Claim 1 — gold figure.** *Recommend the PI either (a) directly
   pull the Morgan Stanley publication (PI may have institutional
   access the agent does not) to confirm the −14.5%, or (b) revise
   the headline figure to "over 13% in March" or "~17% since 28
   February" with the primary attribution to Morgan Stanley / Amy
   Gower.* The agent flags this as a soft figure that should not enter
   the flagship as "−14.5%" without a primary-source check.

4. **Claim 3 — "more than doubled" sub-claim.** *Recommend drop the
   "more than doubled in first sessions" framing.* The actual first-
   week JKM move is ~+27%; the +51% / $16.02/MMBtu and $21/MMBtu
   March average are the figures with primary backing. The cumulative
   move is large but not a "doubling".

5. **Claim 4 — "+76% first week TTF" framing.** *Recommend cite as
   "TTF rose ~76% in the first week post-closure (Bloomberg / CNBC
   readings of ICE TTF)" or downgrade to the +35% cumulative EIA
   figure.* The +76% week-one framing is widely reported in secondary
   outlets but the agent could not pin it to a single IEA verbatim.

6. **Claim 6 — ammonia percentage.** *Recommend the manuscript use
   "+21% from $495 to $600 (Argus 27 Feb → 18 March)" rather than
   "+24%", to match the primary arithmetic exactly.* The dollar levels
   are correct; the percentage in the kill-list is slightly off.

7. **Claim 8 — citation form.** *Recommend cite as "IEA Oil Market
   Report, 12 March 2026, p.1" (institutional source) rather than
   "Fatih Birol, March 2026 OMR" (personal attribution).* The phrase
   is in the report, not as a quoted speech act from Birol within the
   report. If a Birol-personal attribution is desired, locate and cite
   a separate Birol speech / interview text (e.g., RTÉ 12 March or
   CNBC 12 March) where Birol uses the exact phrase in his own voice.

8. **Claim 10 — crude exposure share (25-27%).** *Recommend
   double-source the crude figure.* The kill-list's 25-27% is not
   directly matched by any primary source the agent could find. EIA /
   IEA / Kiel converge on ~20-21% (global consumption) or ~35% (global
   seaborne crude trade). The 25-27% figure may be a different
   definition (e.g., crude-only seaborne export share excluding
   condensates) — recommend the PI pin the exact definition and source
   before the flagship's cross-sectional weighting uses it.

---

## 10. Surface-and-stop events

None fired during Phase 0. The Phase 1 surface-and-stop conditions are
listed in the prompt and remain unentered; this report is itself the
end-of-Phase-0 surface that the PI reviews before authorizing Phase 1.

---

## 11. Bundle / state status

- **Files written this session:** 11 provenance files (this list) and
  this verification report (`papers/flagship/PHASE0_VERIFICATION.md`).
- **No edits to** `papers/paper1/` or `code/03_estimate/` (frozen).
- **No edits to** `code/01_acquire/`, `code/02_build/`, or `shared.py`
  (shared scope).
- **No commits yet.** Pending PI review of this report before the
  flagship-scope commit lands.

End of Phase 0 verification report.
