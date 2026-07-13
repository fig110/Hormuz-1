# Replication guide — flagship package

## 0. Install
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install pandas numpy pyarrow matplotlib
```
Python ≥ 3.10. Last reproduced byte-identically on numpy 2.4.x / pandas 3.0.x
(and on a fresh venv at numpy 2.4.6 / pandas 3.0.3). Seed `20260501` governs the
one bootstrap step. All inputs are in `data/`; no network fetch is required to
reproduce the paper's numbers (the series were fetched once, hashed in
`MANIFEST.tsv`, and committed).

## 1. Run order (from the package root; estimation then plotting)
```bash
# cross-commodity dose-response + gas placebo + inference
python3 code/08_cross_commodity/estimate_real.py --estimate-only   # tables + regressions + gas
python3 code/scripts/audit_wild_cluster.py                          # WCR / null-DGP size audit
python3 code/08_cross_commodity/estimate_real.py --plot-only        # dose-response + gas figures

# term-structure event study
python3 code/08_cross_commodity/estimate_phase4_term_structure.py --estimate-only
python3 code/08_cross_commodity/estimate_phase4_term_structure.py --plot-only

# structural overlay (robustness appendix)
python3 code/09_structural/model.py --estimate-only
python3 code/09_structural/model.py --plot-only
python3 code/09_structural/model_part2.py --estimate-only
python3 code/09_structural/model_part2.py --plot-only

# FX placebo
python3 code/10_fx/compute_fx_placebo.py
python3 code/10_fx/plot_fx_placebo.py

# event-chronology figure (reads the committed Xt series)
python3 code/05_figures/fig_event_chronology.py
```

## 2. What reproduces
Each estimation step overwrites the committed CSV/TXT in the same `outputs/`
folder; on the pinned stack they reproduce **byte-identically** (verify with
`sha256sum` against `MANIFEST.tsv`). Figures are re-rendered from the committed
outputs (matplotlib PDFs embed a timestamp, so the *data* is identical but the PDF
bytes differ — the CSVs are the reproducibility reference, not the PDF bytes).

```bash
sha256sum code/08_cross_commodity/outputs/table_real_definition_sensitivity.csv
# compare to MANIFEST.tsv
```

## 3. Xₜ construction (transit-collapse intensity)
`data/processed/transit_collapse_intensity_daily.parquet` is provided as a
committed input. It is constructed by `code/02_impute/transit_intensity/construct_X.py`
as Xₜ = −log(nₜ/n̄) from the PortWatch tanker-transit feed; re-running the
construction requires that inherited feed (documented in the source repo). Every
downstream step reads the provided Xₜ parquet.

## 4. Notes / caveats (honest)
- **JKM is ROLL-UNVERIFIED** (naive Yahoo continuous front-month); the paper flags
  it and shows β moves only ~7.4% when JKM is dropped.
- Yahoo vendor series are gratis-not-libre — re-fetch from Yahoo to refresh; FRED
  series are public domain.
- **Digit-exact FRED re-pull: CONFIRMED 2026-07-13** — all seven FRED-sourced
  series (Brent, WTI, diesel, Henry Hub; CAD/EUR/JPY) reproduced digit-exact from
  the keyed FRED API against the committed values (script
  `code/scripts/verify_fred_repull.py`; see PROVENANCE.md). A major-version
  (numpy 1.x) reproduction run remains the one outstanding PI-side confirmation.
