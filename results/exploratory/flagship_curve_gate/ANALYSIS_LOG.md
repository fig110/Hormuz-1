# ANALYSIS_LOG — flagship curve-structure gate (append-only)

| analysis_id | what it computes | input series | code_path | versions | outputs (sha256) | date_run |
|---|---|---|---|---|---|---|
| flagship_curve_structure_gate | daily front−deferred spreads (Brent M1−M3, M1−M6; WTI M1−M3; TTF M3−M4); MEASURED annualized convenience yield via Eq (3) (front = spot proxy); front-vs-deferred level move (anchoring); SD magnitudes of closure spike + release reversal vs the pre-event normal window | brent_term_structure_daily, wti_term_structure_daily, ttf_term_structure_daily | `code/scripts/curve_structure_gate.py` (committed this gate) | python 3.13.7 / numpy 2.4.4 / pandas 3.0.2 | `curve_gate_series.csv` = `d4f6bc0780543dce804e7a8652b7d45d840075c7b39de5211aa09cce7091f2ea`; `curve_gate_report.txt` = `465fbbd4b1b60feace7386d0f8c0d84831a8f32b4aef636f07d95831211187d3` | 2026-07-14 |
| inspect_curve_data | read-only schema/coverage/contract inventory of the three curve parquets | (same three) | `code/scripts/inspect_curve_data.py` | python 3.13.7 / numpy 2.4.4 / pandas 3.0.2 | stdout only (no artifact) | 2026-07-14 |

Notes:
- Estimation decoupled from plotting: this gate writes committed CSV/TXT outputs;
  no plotting step recomputes them.
- Literature carry anchors used in Eq (3): r = 4.30%/yr, c̄ = 0.5%/month (same as §5).
  These are literature priors, not fitted; the convenience yield is otherwise measured
  from the held contract prices.
- Direction-of-truth check: computed Brent M1−M3 pre/peak/release (+0.870/+10.010/
  +5.270) match the committed paper numbers exactly — no correction needed.
