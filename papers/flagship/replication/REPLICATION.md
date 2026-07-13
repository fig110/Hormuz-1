# Replication guide — flagship package

## 0. Install
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install pandas numpy pyarrow matplotlib pyyaml wildboottest
```
`pyyaml` is required for every run (the scripts import `code/utils/lineage.py`,
which uses it for artifact headers). `wildboottest` is required only to populate
the external WCR cross-check columns (`t_wildboottest`/`p_wildboottest`) in
`audit_wild_cluster_real.csv`; without it those two columns write empty and the
rest of the run is unaffected. `wildboottest` pulls its own numba/statsmodels deps.
Python ≥ 3.10. Last reproduced byte-identically on numpy 2.4.x / pandas 3.0.x
(and on a fresh venv at numpy 2.4.6 / pandas 3.0.3), and — across a major-version
delta — on numpy 1.26.4 / pandas 1.5.3 / python 3.11.15 (see §4). Seed `20260501` governs the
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
  `code/scripts/verify_fred_repull.py`; see PROVENANCE.md).
- **Major-version (numpy 1.x) reproduction: CONFIRMED 2026-07-13** — the estimation
  package reproduces **byte-identically across a major-version delta** (numpy 1.x ↔
  2.x). All 20 CSV/TXT outputs — deterministic numbers (β=0.4074, R²=0.806, the
  structural calibration θ/λ/η_S, convenience yields) AND the seeded B=10,000
  wild-cluster bootstrap p-values (0.0087/0.0078/0.0075) AND the 1,000-rep null-DGP
  size simulation (0.116/0.076/0.064) — are sha256-identical to the committed
  values (max value delta 0.0). Independent value-diff: EXACT-MATCH=20, zero
  structural or last-digit drift. The seeded PCG64 stream did not diverge between
  numpy 1.x and 2.x, so even the bootstrap p-values match to the last digit.
  Old stack: python 3.11.15 / numpy 1.26.4 / pandas 1.5.3 / scipy 1.10.1 /
  matplotlib 3.11.0 / statsmodels 0.14.6 / pyarrow 24.0.0 (pyyaml 6.0.3 for the
  lineage headers; wildboottest 0.3.2 for the external WCR cross-check column).
  Comparison driver: `code/scripts/compare_oldstack_outputs.py`. Outputs were
  regenerated into a scratch copy of the package; the committed outputs were not
  overwritten.
