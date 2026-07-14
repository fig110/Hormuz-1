# ANALYSIS_LOG — flagship anticipation-placebo gate (Gate A)

Append-only. PI approval: ruling of 2026-07-14 ("#4 anticipation placebo gate — APPROVED").

## 2026-07-14 — Gate A run

| analysis_id | what_it_computes | input_series | code_path | software | outputs (sha256) | date_run |
|---|---|---|---|---|---|---|
| flagship_anticipation_placebo_gate | 8-panel (JKM-free) exposed-vs-unexposed binary contrast on the PLACEBO window (anchor = last close ≤ 2026-02-19; placebo mean = 2026-02-20→02-27), exact RI over C(8,4)=70; plus Brent/TTF individual daily returns 2/25–2/27 vs pre-event daily SD (2026-01-02→02-19) | brent/wti/diesel/ttf_jun26/henry_hub/cbot_wheat/iron_ore/gold daily parquets (`data/raw/commodities/`, committed; same inputs as frozen headline) | `code/scripts/gate_anticipation_placebo.py` | python 3.13.7 / numpy 2.4.4 / pandas 3.0.2 | `placebo_panel.csv` = `dceda0c97e5289d…3b16a35c`; `hot_day_check.csv` = `c7f89f291a4eae1…02a75b`; `gate_a_report.txt` = `3508f776c28f370…18cc0155` | 2026-07-14 |

**Pre-committed decision rule** (in script docstring, written before running):
FLAT ⇔ RI p ≥ 0.10 AND no Brent/TTF day 2/25–2/27 beyond 2 SD of pre-event daily vol.

**Result: FLAT.**
- binary β_placebo = **−0.0212** (event-window β = +0.2485; ratio −0.085 — wrong sign, ~8.5% of magnitude)
- exact RI p = **0.2286** (16/70 partitions as or more extreme)
- hot-day check: max |z| = 0.95 (TTF 2026-02-26, +3.09%); **no day exceeds even 1 SD**; exceeds_2sd = False on all six commodity-days.

Interpretation licensed by the rule: the pre-anchor (last close ≤ 2026-02-27) is not
contaminated by anticipation; the exposed-vs-unexposed contrast is absent in the week
before the closure. Disposition per PI ruling: one sentence in §4.3 + appendix row,
framed as robustness (no manuscript edit made this session — outcome reported to PI first).

Notes:
- **§14.1 ordering slip (surfaced to PI, accepted 2026-07-14):** the gates commit
  `d0fc2a5` landed one commit BEFORE this artifact's `docs/paper_use_catalog.md` row
  (`flagship_anticipation_placebo_gate`), which lands with the `flagship(revision)`
  commit. Catalog is append-only-correct thereafter; no history rewrite. Same slip
  applies to the sibling `flagship_dailypanel_gate` row.
- Estimation decoupled from plotting: no figure produced; the gate writes committed CSV/TXT only.
- No new data entered the project: all inputs are committed artifacts already carrying provenance
  (data/raw/manifest.yaml; parent manifest for X_t — not used in this gate).
