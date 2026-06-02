# Flagship Phase 4 — Term-Structure / Convenience-Yield Event Study

- **Scope**: `flagship`
- **Session date**: 2026-06-02
- **Authoring agent**: Claude Code (Opus 4.7 1M context), under CLAUDE.md §15
- **PI**: human reviewer
- **Sibling to**: `PHASE3_REAL.md` (cross-section), `PHASE3_INFERENCE_AUDIT.md` (audit). This is the term-structure complement to the spot dose-response.

Tests the Alquist-Kilian 2010 prediction: a supply shock at a chokepoint should generate front-month backwardation (M1 > deferred) that intensifies at the closure and partially reverses around the policy-response announcement.

---

## 1. Verdict — **YES** (with structural nuance)

**Backwardation intensifies dramatically in Brent and WTI at the 2026-02-28 Hormuz closure, and partially reverses on the 2026-03-11 IEA emergency-release announcement day.** TTF shows the same direction at smaller absolute magnitude (M3 − M4 is an adjacent-month spread). The pattern matches Alquist-Kilian (2010); the reversal is partial and the curve re-strengthens by 03-12/03-13, consistent with markets pricing the IEA release as temporary / insufficient relief.

| Commodity | Pair | pre-anchor 02-27 | event 03-02→03-06 mean | peak 03-09 | release-day 03-11 | Δ peak vs pre | Δ release vs peak |
|---|---|---:|---:|---:|---:|---:|---:|
| Brent | M1 − M3 (BZ=F − BZN26) | +$0.87 | +$6.16 | **+$10.01** | +$5.27 | **+$9.14** | **−$4.74** |
| WTI | M1 − M3 (CL=F − CLN26) | +$0.84 | +$6.28 | **+$12.52** | +$6.21 | **+$11.68** | **−$6.31** |
| TTF | M3 − M4 (TTFM26 − TTFN26) | +$0.22 | +$1.48 | **+$1.09** | +$0.59 | **+$0.87** | **−$0.49** |

(positive spread = backwardation; sign convention is uniform "front − deferred")

Brent and WTI both: backwardation surges from <$1/bbl on 2026-02-27 to >$10/bbl by 2026-03-09 (≈12× larger), then partially reverses to ~$5–6/bbl on 2026-03-11. By late April (2026-04-20→04-24), the spread settles at ~+$5/bbl — five-times the pre-anchor level, consistent with persistent disruption.

---

## 2. Qualifying commodities (Task B1 inventory)

| Commodity | Front contract | Deferred contract | Acquired? | Reason |
|---|---|---|:---:|---|
| Brent | BZ=F (continuous M1) | BZN26.NYM (Jul-2026, M3 at event) | **YES** — pre-existing `data/raw/brent_term_structure_daily.parquet` (acquired in earlier session via `fetch_brent_term_structure.py`) | Liquid daily M1, M3, M6 series; 105 sessions Dec-01 → May-01. |
| WTI | CL=F (continuous M1) | CLN26.NYM (Jul-2026, ≈M3 at event) | **YES — this session** | New fetcher `code/01_acquire/fetch_phase4_term_structure.py`; 105 sessions; event-window coverage 97.0%. |
| TTF | TTFM26.NYM (Jun-2026, M3 at event; pre-existing flagship roll-clean primitive) | TTFN26.NYM (Jul-2026, M4) | **YES — this session** | TTFM26 reused from `data/raw/commodities/ttf_jun26_daily.parquet` (PHASE1_ACQUISITION §9); TTFN26 newly acquired; event-window coverage 97.0%. |
| JKM | (naive continuous JKM=F only) | — | **NO** | PHASE1_ACQUISITION §9.4 — no fixed-month JKM contract obtainable from any free public source. Term-structure test not feasible. |
| Iron ore | (naive continuous TIO=F only) | — | **NO** | Same reason as JKM; PHASE1_ACQUISITION §9.4. |
| Henry Hub, diesel, wheat, gold | not central to the Hormuz term-structure story | — | not pursued | Per prompt scope: "report only if data is trivially available." Future extension. |

Three commodities qualify: Brent, WTI, TTF. JKM and iron ore are disqualified for the same reason their preliminary roll-clean status is `ROLL-UNVERIFIED`.

---

## 3. Event-study mechanics (Task B3)

Sign convention: `spread = front − deferred`. Positive = backwardation.

Reference windows:

| Window | Dates | Rationale |
|---|---|---|
| pre-anchor | last close ≤ 2026-02-27 | Phase 3 alignment |
| event mean | 2026-03-02 → 2026-03-06 | Phase 3 alignment |
| **peak** | 2026-03-09 (Brent and WTI both peaked) | Day before IEA release announcement |
| **release day** | 2026-03-11 (IEA announcement) | Announcement-effect window |
| iea-window mean | 2026-03-09 → 2026-03-13 | Full IEA-week behaviour |
| late-April mean | 2026-04-20 → 2026-04-24 | Phase 0 EIA framing reference |

The interesting structural sub-story (visible in the daily series but obscured by the IEA-week mean): backwardation peaks on 2026-03-09, partially reverses on 2026-03-10 → 03-11 (the announcement-day effect), then re-strengthens 03-12 → 03-13 as markets re-price the disruption durability. **The IEA-week MEAN is therefore *higher* than the event-week mean** (Brent +7.31 vs +6.16; WTI +8.83 vs +6.28) even though the announcement-day single-point reversal is real and large.

This is consistent with the read that the IEA emergency release provided only a transient calming effect — markets initially priced the policy response as binding (03-10/03-11 reversal), then re-priced when post-release fundamentals revealed the release was insufficient relative to the disruption magnitude (03-12 onward).

---

## 4. Cross-commodity convenience-yield interpretation (Task B4)

| Commodity | s_consumption | Δspread peak vs pre | Δspread event vs pre | Δspread release vs peak |
|---|---:|---:|---:|---:|
| brent | 0.20 | +$9.14 | +$5.29 | −$4.74 |
| wti | 0.05 | +$11.68 | +$5.44 | −$6.31 |
| ttf | 0.20 | +$0.87 | +$1.27 | −$0.49 |

The cross-commodity pattern is qualitatively consistent (all three positive backwardation at closure; all three partially reverse at the IEA release) but **not strictly monotone in `s_consumption`**:

- WTI (s=0.05) shows the *largest* absolute backwardation move at the peak (+$11.68). This is consistent with the Phase 0 finding that the Brent–WTI spread blew out from $4 to $25 over Q1 2026: WTI's *price* response was muted (lower s in the spot dose-response) but its *curve* response was sharper, plausibly because the WTI deferred contracts have lower nominal absolute prices and the US-domestic Cushing-WTI complex experienced specific deliverability constraints. The dollar-denominated spread magnitude is therefore not a clean s-scaled object across crude grades.
- TTF M3 − M4 is an *adjacent-month* spread by construction (M3 vs M4 vs Brent/WTI's M1 vs M3), so the absolute spread magnitude is mechanically smaller. The percentage-equivalent peak intensification, normalized by the M3 pre-anchor level, is +0.87 / 0.215 ≈ 4× the pre-anchor — comparable in *relative* terms to Brent's +9.14 / 0.870 ≈ 10.5× and WTI's +11.68 / 0.840 ≈ 14×.

The honest take: the **direction-and-existence** of the backwardation intensification + partial reversal is consistent across all three commodities (the structural test passes), but the **magnitude scaling** with `s_consumption` does not generalise cleanly across the M1-vs-M3 (crude) vs M3-vs-M4 (TTF) construction.

---

## 5. Artifacts produced

Under `code/08_cross_commodity/outputs/`:

- `table_phase4_term_structure_event_study.csv` — per-commodity pre/event/peak/release/iea/late-April spread values + Δs
- `table_phase4_term_structure_dose_response.csv` — Δspread vs `s_consumption` cross-commodity table (§4)
- `fig_phase4_term_structure.pdf` — three-panel time-series (Brent / WTI / TTF) with 02-28 closure and 03-11 IEA release dates marked; rendered from committed data

Under `data/raw/`:

- `wti_term_structure_daily.parquet` + `.lineage.yaml` (new this session; `dataset_id: wti_term_structure_daily`)
- `ttf_term_structure_daily.parquet` + `.lineage.yaml` (new this session; `dataset_id: ttf_term_structure_daily`)
- `brent_term_structure_daily.parquet` + `.lineage.yaml` (pre-existing; not re-acquired)

Provenance: `docs/verification/yfinance_phase4_term_structure_2026.md` (new this session).

Producer: `code/08_cross_commodity/estimate_phase4_term_structure.py`. Catalog rows added (scope: `flagship`).

---

## 6. Surface-and-stop checks

| Check | Result |
|---|---|
| Deferred contract event-window coverage ≥ 60% | PASS — WTI 97.0%, TTF 97.0%, Brent 100% (97 obs / 97 expected) |
| Backwardation absent or reverse-signed in Brent and WTI | PASS — both intensify strongly positive at closure |
| Spread construction sign convention | PASS — all three commodities use uniform "front − deferred" |

No surface-and-stop fired.

---

## 7. PI judgment items

1. **Where this lands in the paper.** §4.3 "Term-structure / convenience-yield evidence" is the natural slot — alongside the within-commodity gas placebo (§4.2) and the cross-sectional dose-response (§4.1). **Recommendation: report this as a structural-test sub-section, not as a separate identification leg.** The headline is the Brent / WTI back-of-the-curve response; TTF is a useful corroborator.
2. **The post-release re-strengthening (03-12 / 03-13)** is a structural finding worth a sentence in the body text — it speaks to the IEA release magnitude vs the disruption magnitude. **Recommendation: mention as a footnote in §4.3 with the daily-data citation; do not over-interpret as a policy-evaluation claim** (the agent should not write IEA-release policy assessments per CLAUDE.md §2; PI judgment item).
3. **Cross-commodity magnitude scaling vs `s_consumption`** is qualitatively consistent but not strictly monotone — WTI's $-denominated backwardation is the largest despite low s. **Recommendation: present the table as a structural consistency check (sign and existence), not as a quantitative dose-response.** The quantitative dose-response sits at the *spot* level (Phase 3 §1); the curve-level test is qualitative.
4. **The IEA-week MEAN being higher than the event-week mean** (because of 03-12/13 re-strengthening) is a counter-narrative point. **Recommendation: lead with the peak (03-09) → release-day (03-11) comparison, not with the IEA-week mean** — the daily sequence shows the announcement effect cleanly; week-means smear it.

---

## 8. Methodology reference

- Alquist, R. & Kilian, L. (2010). "What do we learn from the price of crude oil futures?" *Journal of Applied Econometrics*, 25(4), 539–573.
- Phase 1 §9 of `PHASE1_ACQUISITION.md` for the TTF / JKM / iron-ore fixed-contract acquisition decisions
- `docs/verification/yfinance_phase4_term_structure_2026.md` for WTI + TTF Phase 4 provenance
