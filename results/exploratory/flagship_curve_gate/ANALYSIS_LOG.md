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

## 2026-07-14 — upgrade session (co-headline the curve structure)

| analysis_id | change | outputs (sha256) |
|---|---|---|
| flagship_curve_structure_gate (re-run) | added a committed DAILY series output (date, spread, measured convenience yield per benchmark) for the co-headline figure; estimation writes it, plotting reads it | `curve_gate_series.csv` = `779c4cc8f2d4deca2ea37f103f96265df2250efa8fa555896348e89ad35a6b38`; `curve_gate_daily.csv` = `d22139c2fc482a1140661aa4847a6d9413d698f5b88427c34b85b26be0a64948` |
| plot_curve_convenience_yield | renders `papers/flagship/jcm/figures/fig_curve_convenience_yield.pdf` (daily spread + measured convenience yield, 2026-01-15..2026-03-20) by READING `curve_gate_daily.csv`; does not recompute | figure PDF (paper copy) |

**DIRECTION-OF-TRUTH CORRECTION (TTF sign).** The initial gate computed the TTF
front-minus-deferred spread as `-(m3_minus_m4)` (deferred-front), disagreeing in sign
with the committed phase-4 study whose convention is M3-M4 (front-deferred, backwardation
positive). Per the direction-of-truth rule the committed artifact wins: corrected to
`+(m3_minus_m4)`. After correction the TTF pre-anchor spread is +0.215, matching the
committed phase-4 study exactly. TTF remains DEGENERATE / not-testable (M3 is not a prompt
month; ratio 0.91). The correction touches neither Brent nor WTI (already front-deferred)
and does not affect the gate verdict. Old->new for the TTF summary: spread pre/peak
-0.22/-0.42 -> +0.22/+1.80; conv-yield peak +20.6 -> +56.9pp; ratio 1.00 -> 0.91.
Logged, not silently overwritten.
