# ANALYSIS_LOG — flagship within-window daily-panel gate (Gate B)

Append-only. PI approval: ruling of 2026-07-14 ("#2 daily-panel gate — APPROVED, one day cap, publication contingent").

## 2026-07-14 — Gate B run

| analysis_id | what_it_computes | input_series | code_path | software | outputs (sha256) | date_run |
|---|---|---|---|---|---|---|
| flagship_daily_panel_gate | Balanced daily-return panel (8 commodities × 33 common trading days, 2026-02-02→03-20; 264 obs), two-way FE (day + commodity) by iterative demeaning; Spec 1: Δ(s_c·X_t); Spec 2: Δ(s_c·post); Spec 3: both. Webb-6 wild-cluster bootstrap, J=8, B=10,000, seed 20260501 | 8 commodity daily parquets (`data/raw/commodities/`); s_consumption from committed `table_real_cross_section.csv`; daily X_t from `data/processed/transit_collapse_intensity_daily.parquet` (sha256 `aa9a91b61508471…428dd3f`, READ-ONLY) | `code/scripts/gate_daily_panel.py` (reuses `code/07_readiness/wild_cluster.py` unchanged) | python 3.13.7 / numpy 2.4.4 / pandas 3.0.2 | `daily_panel.csv` = `4e0eaafded964dc…af3443f`; `gate_b_report.txt` = `12aabd3ce503183…5191af30e` | 2026-07-14 |

**Pre-committed decision rule** (in script docstring, written before running):
COLLAPSE ⇔ Spec-3 Δ(s_c·X_t) p_wild ≥ 0.10 | PASS ⇔ p_wild < 0.05 with β > 0 | BORDERLINE otherwise → HALT.

**Result: BORDERLINE → HALT for PI.**
- Spec 1 (Δ(s·X_t) only): β = +0.0661, p_wild = 0.3235, R²_within = 0.0073 — daily X_t variation alone explains essentially nothing.
- Spec 2 (Δ(s·post) only): β = +0.8739, p_wild = 0.3823, R²_within = 0.0576.
- Spec 3 (both): Δ(s·X_t) β = **−0.1218**, p_wild = **0.0748** (< 0.10, so not a clean COLLAPSE), sign NEGATIVE (so not PASS); Δ(s·post) β = +1.2743.
- corr(within-transformed regressors) = +0.696.

**Reading (agent's, for PI):** the substantive conclusion is the predicted collapse —
the information is in the one dated jump (Spec 2), and daily X_t wiggles add nothing
positive (Spec 1 null). The Spec-3 marginally-significant NEGATIVE conditional
coefficient means that, conditional on the jump, days when measured transit fell
further saw slightly *lower* exposed-commodity returns — most plausibly measurement
noise in daily AIS-based X_t (post-closure dips include AIS-darkness/rebound artifacts),
not an economic signal. It is a conditional coefficient on the residual wiggle of a
near-step regressor (corr +0.70 with the jump term). But by the pre-committed rule
p = 0.0748 < 0.10 is not a clean COLLAPSE, so the verdict is BORDERLINE and the
disposition (whether the paper gets the "adds no information beyond the binary
contrast" sentence, a fuller footnote, or nothing) is the PI's call, not the agent's.

Data-integrity note: a `log` RuntimeWarning during return construction traces to the
single negative WTI price on 2020-04-20 (the historic negative-oil day), far outside
the gate window; verified via `code/scripts/inspect_nonpositive_values.py` — zero
non-positive values inside 2026-02-02→03-20 for all eight series. No effect on the gate.

Notes:
- **§14.1 ordering slip (surfaced to PI, accepted 2026-07-14):** the gates commit
  `d0fc2a5` landed one commit BEFORE this artifact's `docs/paper_use_catalog.md` row
  (`flagship_daily_panel_gate`), which lands with the `flagship(revision)` commit.
  Catalog is append-only-correct thereafter; no history rewrite.
- No new data entered the project; all inputs committed with existing provenance.
- Estimation decoupled from plotting: no figure produced.
