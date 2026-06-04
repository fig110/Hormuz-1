# FX exposure-ranking verification memo (Phase 0 gate)

Gate question: does the oil-import-dependence exposure ranking the
within-FX placebo rests on — **Canada (exporter) < Eurozone (importer)
< Japan (high-importer)** — hold in primary data?

## Verified figures (primary sources)

| Economy (pair) | Metric | Value | Source | Class |
|---|---|---|---|---|
| Canada (USD/CAD) | crude oil net exports 2024 | ~+4.2 mb/d gross exports (net exporter) | EIA TIE id=65825 + CER Market Snapshot | CONFIRMED |
| Eurozone (EUR/USD) | oil & petroleum import dependency 2024 | 96.6% (net imports / gross available) | Eurostat Statistics Explained | CONFIRMED (EU-27 proxy for eurozone) |
| Japan (USD/JPY) | oil import reliance 2022 | 97% of demand met by imports | EIA Country Analysis: Japan | CONFIRMED |

## Ranking assessment

**Tier 1 (robust, clean):** Canada is a net oil EXPORTER (negative
net-import exposure); the Eurozone and Japan are both high net
IMPORTERS (positive exposure). This exporter-vs-importer split is
unambiguous in primary data and is the load-bearing contrast for the
placebo. The sharpest predicted-sign contrast is therefore CAD (exporter)
versus JPY (importer): the net-import dose-response predicts these two
move in OPPOSITE directions against the USD.

**Tier 2 (holds but thin):** the finer Eurozone < Japan ordering.
On the import-dependency-% metric the two are near-tied (EU 96.6% in
2024 vs Japan 97% in 2022 — within rounding). They separate more
clearly on net-oil-imports-per-unit-GDP intensity:
- Japan: ~3.3 mb/d net oil imports, GDP ~\$4.2T → at ~\$80/bbl an oil
  import bill ≈ 2.3% of GDP.
- Eurozone: ~9–10 mb/d net imports, GDP ~\$15.5T → oil import bill
  ≈ 1.8% of GDP.
Japan's oil-import intensity per unit GDP modestly exceeds the
eurozone's, so Japan ≳ Eurozone holds, but the margin is thin and the
placebo should not lean on a sharp EUR-vs-JPY magnitude ordering.

## Gate verdict: PASS (proceed)

The exposure ranking holds in primary data: **Canada (exporter) <
Eurozone (importer) ≲ Japan (high-importer)**, with the Canada-vs-importer
split robust and clean, and the Eurozone < Japan ordering confirmed but
thin. The placebo's core horse race — JPY (net importer) predicted to
DEPRECIATE under the net-import dose-response but APPRECIATE under
safe-haven flight — is well founded because Japan's net-importer status
is CONFIRMED at 97%. No surface-and-stop condition fires.

**Caveat carried forward to the verdict (Task 5):** the load-bearing
visual/sign contrast is exporter (CAD) vs importer (JPY); EUR sits
between and should not be over-interpreted as a sharply-ordered middle
point.
