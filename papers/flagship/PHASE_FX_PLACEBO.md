# Flagship — Within-FX Placebo: Phase 0 Gate + Computation

- **Scope**: `flagship`
- **Session date**: 2026-06-04
- **Authoring agent**: Claude Code (Opus 4.8, 1M context), under CLAUDE.md §15
- **PI**: human reviewer
- **Status**: VERIFICATION + COMPUTATION only. This document does **not** draft §4.5. The decision to include an FX portion is the PI's, gated on this result. The full six-currency J=6 dose-response regression remains R&R inventory and is not computed here.

This is the FX analog of the within-commodity gas placebo: three currencies with differential oil-import exposure, predicted-versus-realized event-window signs, run as a horse race between a net-oil-import dose-response hypothesis and a safe-haven-flight hypothesis.

---

## 1. Verdict — MIXED (favorable on the horse race; 2/3 strict sign)

**The JPY safe-haven horse race resolves for the net-oil-import dose-response and against safe-haven flight.** During the Hormuz shock JPY — the textbook risk-off safe-haven — **depreciated** against the USD (USD +0.91% vs JPY), the opposite of the safe-haven prediction that JPY should appreciate. EUR (importer) also depreciated (USD +1.70%). CAD (exporter) was essentially flat (USD +0.23%), the least-affected of the three — consistent with the exposure-magnitude ordering, but its strict sign did not flip to CAD appreciation, so the trio is 2/3 on the dose-response sign test rather than a pristine 3/3.

| currency | exposure class | event-window USD move | currency move | dose-response pred. | safe-haven pred. | dose match? |
|---|---|---:|---|:---:|:---:|:---:|
| CAD | net exporter | USD **+0.23%** | CAD ≈ flat (−0.23%) | CAD appreciates (USD−) | CAD depreciates (USD+) | ✗ |
| JPY | high importer | USD **+0.91%** | JPY depreciates | JPY depreciates (USD+) | JPY appreciates (USD−) | ✓ |
| EUR | net importer | USD **+1.70%** | EUR depreciates | EUR depreciates (USD+) | ambiguous | ✓ |

(Convention: positive = USD appreciation against that currency = that currency depreciated. All figures from committed FRED parquets, event window 2026-03-02→03-06 mean vs ≤2026-02-27 pre-anchor.)

Why this is **favorable but not pristine**:
- **Favorable (the headline):** the placebo's load-bearing contrast was the JPY horse race, and it resolved cleanly for the paper. Safe-haven flight makes the *specific, falsifiable* prediction that JPY appreciates against USD on a geopolitical risk-off impulse. JPY did the opposite — it depreciated. That refutation is robust to a broad-USD-strength confound (safe-haven says JPY↑ vs USD; it went ↓).
- **Magnitude ordering in the dose-response direction:** the exporter (CAD) was the least affected (≈flat); both importers depreciated more. Exposure pairs with response in the predicted direction.
- **Not pristine:** CAD's strict sign did not flip to appreciation. CAD is simultaneously an oil-exporter currency (terms-of-trade lift from the oil spike → CAD up) **and** a risk-sensitive commodity currency (geopolitical risk-off → CAD down vs USD). The two channels roughly cancel, leaving CAD ≈ flat. This is an honest confound, not a clean refutation of the dose-response — but it does mean the trio is not a clean 3/3.
- **Broad-USD caveat:** all three currencies depreciated vs USD, so part of the common move is generic USD strength during the shock. The discriminating evidence is (a) the JPY-specific safe-haven refutation and (b) the exposure-magnitude ordering, not the common sign.

Because the trio is 2/3, the all-three exact-sign-test framing — binomial p = (1/2)³ = 0.125 — does **not** apply; and at N=3 the p-value was never the point (the visible pattern is). The substantive, defensible claim is the JPY safe-haven refutation.

---

## 2. Phase 0 exposure-ranking gate (Task 1) — PASS

The placebo rests on the ordinal exposure ranking Canada (exporter) < Eurozone (importer) ≲ Japan (high-importer). Verified against primary sources:

| Economy | Metric | Value | Source (provenance file) | Class |
|---|---|---|---|---|
| Canada (USD/CAD) | crude oil net exports 2024 | net exporter, ~4.1–4.2 mb/d | EIA TIE id=65825 + CER (`eia_canada_oil_exports_2024`) | CONFIRMED |
| Eurozone (EUR/USD) | oil & petroleum import dependency 2024 | 96.6% | Eurostat Statistics Explained (`eurostat_eu_oil_import_dependency_2024`) | CONFIRMED (EU-27 proxy) |
| Japan (USD/JPY) | oil import reliance 2022 | 97% | EIA Country Analysis: Japan (`eia_japan_oil_import_reliance_2022`) | CONFIRMED |

The exporter-vs-importer split (Canada negative vs EU/Japan positive) is robust and is the load-bearing contrast. The finer Eurozone < Japan ordering is **thin** — near-tied on import-dependency-% (96.6% vs 97%), with Japan modestly higher on net-oil-imports/GDP intensity (~2.3% vs ~1.8% at ~$80/bbl). Full reasoning in `docs/verification/_fx_exposure_ranking_memo.md`. The realized importer magnitudes came out EUR > JPY (1.70% > 0.91%) — against the thin JPY ≳ EUR ranking, which is exactly why the memo flagged not to lean on a sharp EUR-vs-JPY ordering. The gate does not fire surface-and-stop: the ranking holds, and the JPY horse race (which depends only on Japan's confirmed net-importer status) is well founded.

---

## 3. Data + convention (Tasks 2–3)

Six daily USD pairs acquired from FRED into `data/raw/fx/` (604 rows each, 2024-01-02→2026-05-29, event-window coverage 65/66). Acquisition stores the **raw** native FRED series; the USD-appreciation normalization is applied in `compute_fx_placebo.py` and was hand-verified per pair:

| pair | FRED series | native quote | USD-strength index | event-window USD move |
|---|---|---|---|---:|
| USD/CAD | DEXCAUS | CAD per USD | value (direct) | +0.23% |
| USD/JPY | DEXJPUS | JPY per USD | value (direct) | +0.91% |
| EUR/USD | DEXUSEU | USD per EUR | 1/value (reciprocal) | +1.70% |
| USD/GBP | DEXUSUK | USD per GBP | 1/value | (R&R inventory; not computed) |
| USD/CHF | DEXSZUS | CHF per USD | value | (R&R inventory) |
| USD/AUD | DEXUSAL | USD per AUD | 1/value | (R&R inventory) |

Hand-verification of the three placebo pairs (raw level move → USD-strength sign):
- JPY: 156.05 → 157.46 (rose) → USD appreciated vs JPY → JPY depreciated. ✓
- CAD: 1.3632 → 1.3664 (rose) → USD appreciated vs CAD → CAD depreciated. ✓
- EUR: USD-per-EUR 1.1822 → 1.1625 (fell) → reciprocal rose → USD appreciated vs EUR → EUR depreciated. ✓

The three non-placebo pairs (GBP, CHF, AUD) were acquired under full provenance discipline to lock the data for the R&R-inventory six-currency cross-section; they enter no computation this session.

---

## 4. Chart (Task 4)

`code/10_fx/outputs/fig_fx_placebo.pdf` — two panels, rendered from committed FRED parquets (no schematic data):
- Top: USD strength vs CAD/EUR/JPY indexed to 100 at the 2026-02-27 pre-anchor, 2026-01-01→2026-04-30, with the 2026-02-28 closure and 2026-03-11 IEA release marked.
- Bottom: each currency's event-window USD-appreciation move as a horizontal bar, labeled with the verified net-oil-import exposure class — exposure paired with response, the FX analog of the commodity dose-response scatter.

---

## 5. Artifacts

Under `code/10_fx/`:
- `acquire_fx.py` — six-series FRED acquisition (curl transport with persistent retries; see transport note in the docstring)
- `compute_fx_placebo.py` — convention normalization + event-window placebo
- `plot_fx_placebo.py` — two-panel chart
- `outputs/fx_placebo_event_window.csv` (+ lineage) — per-currency levels, USD-strength, dlog, predicted/realized signs
- `outputs/fx_placebo_summary.txt` (+ lineage) — human-readable sign table
- `outputs/fig_fx_placebo.pdf` (+ lineage) — the chart

Under `data/raw/fx/`: six `*.parquet` + `.lineage.yaml`, six manifest entries.

Under `docs/verification/`: `eia_canada_oil_exports_2024.md`, `eia_japan_oil_import_reliance_2022.md`, `eurostat_eu_oil_import_dependency_2024.md`, `_fx_exposure_ranking_memo.md`.

Catalog rows (scope `flagship`): six FX-series rows + placebo table + summary + figure.

---

## 6. PI judgment items

1. **Inclusion decision (the gated call).** This is a favorable MIXED, not a pristine CLEAN. **Recommendation: INCLUDABLE as a moderate §4.5, framed around the JPY safe-haven refutation — "the yen did not behave as a safe haven during the Hormuz shock; it depreciated against the dollar, consistent with the net-oil-import channel and against the textbook risk-off reflex"** — with CAD's exporter/risk-currency confound stated honestly and the broad-USD-strength caveat acknowledged. Framed that way, it strengthens the paper: it is a specific, falsifiable, referee-salient claim that the safe-haven hypothesis is refuted for this event. Framed as a clean three-currency dose-response it would over-claim (CAD is confounded; the EUR>JPY magnitude is against the thin exposure ranking).
2. **Alternative: hold for R&R.** If the PI wants only pristine exhibits in the submission, the placebo stays inventory and the six-currency cross-section is the R&R vehicle. The data is now locked under provenance either way.
3. **Do not over-read the magnitude ordering.** Exporter-least-affected is in the dose-response direction, but with N=3, a thin exposure ranking, and EUR depreciating more than JPY, the magnitude ordering is suggestive context, not the load-bearing result. The load-bearing result is the JPY sign refutation of safe-haven.

---

## 7. Surface-and-stop status

| Check | Result |
|---|---|
| Exposure ranking unverifiable from primary sources | PASS — ranking CONFIRMED (Canada exporter < EU 96.6% ≲ Japan 97%) |
| FRED series fails to acquire / event-window gap | PASS — all six acquired, 65/66 event-window coverage (the one missing session is a market holiday, not a data gap) |
| Quoting-convention normalization ambiguous | PASS — resolved explicitly per pair and hand-verified (§3) |
| Realized signs WEAK/ABSENT | Did not fire as ABSENT — the JPY horse race resolved favorably and the exposure-magnitude ordering holds; result is MIXED-favorable, surfaced honestly for the PI's inclusion call (not auto-treated as includable) |
| Frozen path edit required | PASS — none |

No hard surface-and-stop fired. The MIXED verdict is surfaced for the PI; this session does not treat the placebo as included.
