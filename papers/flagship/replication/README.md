# Flagship replication package — *Pricing a Chokepoint: Commodity Price Responses to the 2026 Strait of Hormuz Closure*

Self-contained code + data + committed outputs for every exhibit in the paper.
The package **mirrors the repository subtree** (`code/…`, `data/…`) so each script
runs in place: a script locates the package root via `Path(__file__).parents[N]`
and reads/writes within this folder.

- **PROVENANCE.md** — every series → primary source (FRED ID / Yahoo ticker /
  institutional document).
- **MANIFEST.tsv** — sha256 of every copied file (all verified `==source`).
- **REPLICATION.md** — install, run order, and what each step reproduces.
- **../latex/** (in the paper repo) is the manuscript; the JCM-formatted submission
  source is in `../jcm/`.

## Layout
```
replication/
  code/
    utils/lineage.py
    02_impute/transit_intensity/{construct_X.py, MODEL.md}
    05_figures/fig_event_chronology.py
    07_readiness/wild_cluster.py
    08_cross_commodity/{estimate_real.py, estimate_phase4_term_structure.py,
                        exposure_shares_real.py, outputs/}
    09_structural/{model.py, model_part2.py, inputs/, outputs/}
    10_fx/{compute_fx_placebo.py, acquire_fx.py, plot_fx_placebo.py, outputs/}
    scripts/audit_wild_cluster.py
  data/{raw/commodities, raw/fx, raw/*_term_structure, processed}/
  figures/fig_event_chronology.pdf
```

## Exhibit → code → committed output
| Exhibit | Code | Output |
|---|---|---|
| Table 1 dose-response (β=0.4074, R²=0.806, WCR-p 0.0087/0.0078/0.0075) | `08/estimate_real.py` (+`07/wild_cluster.py`) | `08/outputs/table_real_definition_sensitivity.csv` |
| Table 2 exposure shares | `08/exposure_shares_real.py` | `08/outputs/exposure_shares_real.csv` |
| Appendix C inference audit (11.6/7.6/6.4% null size) | `scripts/audit_wild_cluster.py` | `08/outputs/audit_wild_cluster_{real,null_sim}.csv` |
| Fig dose-response / gas placebo | `08/estimate_real.py --plot-only` | `08/outputs/fig_real_doseresponse_s_consumption.pdf`, `fig_real_gas_placebo.pdf` |
| Fig + table term structure | `08/estimate_phase4_term_structure.py` | `08/outputs/table_phase4_*`, `fig_phase4_term_structure.pdf` |
| Table 3 + structural figs (bounded ~16%) | `09/model.py`, `09/model_part2.py` | `09/outputs/calibration_parameters_part2.csv`, `fig_part2_*`, `fig_structural_scatter_overlay.pdf` |
| Fig FX placebo (JPY/EUR/CAD) | `10_fx/compute_fx_placebo.py` + `plot_fx_placebo.py` | `10_fx/outputs/fx_placebo_event_window.csv`, `fig_fx_placebo.pdf` |
| Fig 1 event chronology (Xₜ) | `05_figures/fig_event_chronology.py` | `figures/fig_event_chronology.pdf` |

Estimation is decoupled from plotting (`--estimate-only` / `--plot-only`): the
estimation step writes the committed outputs; plotting reads them.

## Verified
`estimate_real.py --estimate-only` re-run from inside this package reproduced the
committed `table_real_cross_section.csv` and `gas_placebo_real.csv`
**byte-identically** (assembly verification).
