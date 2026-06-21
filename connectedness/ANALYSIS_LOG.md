# ANALYSIS_LOG — Hormuz 2026 Connectedness Study

Append-only analysis log (PROJECT_SPEC §3.2). Every analysis/estimation that
produces a number gets an entry, written WHEN it runs:

`analysis_id | what_it_computes | input_series (by series_id) | code_path + commit_sha | software_versions | output_artifact_path + sha256 | date_run`

Rules:
- Estimation is DECOUPLED from plotting: estimation writes a committed output;
  plotting READS that output and cannot recompute it.
- Every figure/table in the paper names the `analysis_id` and output artifact it
  draws from.
- A re-run that changes a committed number is a SURFACE event, logged with
  old→new and cause — never a silent overwrite.

> **APPEND-ONLY.** Add entries; never rewrite existing ones.

---

## Entries

*(none yet — no analysis has run. The setup session (2026-06-16) copied and
hash-verified inputs only; it ran no estimation. The first entry will be the
Gate-1 TVP-VAR connectedness estimation.)*

## Build entry (2026-06-21) — Gate-1 pipeline built; NO real estimation yet

Not a result. Built the complete runnable Gate-1 pipeline (PROJECT_SPEC §4b "build
the complete code, fail loud at the boundary"):
- `code/experiments/gate1_fetch.py` — fetch 13 long-history nodes (keyed FRED API
  when FRED_API_KEY set / keyless CSV fallback) + GPR; full provenance; fail-loud.
- `code/experiments/gate1_estimate.R` — TVP-VAR connectedness (ACG 2020; VAR(1),
  10-step GFEVD, kappa1=kappa2=0.99), writes committed NET-directional + TCI series;
  decoupled from plotting/gate-test; stops loud if the panel is absent.
- `code/experiments/gate1_gate_test.py` — per-episode (COVID/Ukraine/Israel-Hamas/
  Red Sea/Hormuz) gold & JPY net-directional table + pre-committed flip rule →
  CONFIRM/DISCONFIRM/BORDERLINE; stops loud if the net series is absent.
Validated end-to-end on SYNTHETIC data only (13-node TVP-VAR ran, NET extracted,
verdict rule executed; output discarded in /tmp, never used). R 4.5.3 /
ConnectednessApproach 1.0.4. No real series fetched (blocked, see DATA_PROVENANCE
§5); NO gate verdict produced — it requires the real data.

## gate1_tvpvar_haven_flip (2026-06-21) — REAL run

- **analysis_id**: gate1_tvpvar_haven_flip
- **computes**: TVP-VAR connectedness network over 13 nodes; per-day net-directional
  connectedness of gold & JPY; per-episode (COVID/Ukraine/Israel-Hamas/Red-Sea/Hormuz)
  characterisation; the Gate-1 haven-flip verdict.
- **input_series** (by series_id): GOLD_GCF, DEXJPUS, DEXUSEU, DEXCAUS, DEXUSUK,
  DEXSZUS, DEXUSAL, VIXCLS, DCOILBRENTEU, DCOILWTICO, DDFUELNYH, DHHNGSP, GPRD
  (all in data/raw/gate1/, fetched 2026-06-21 — DATA_PROVENANCE §6).
- **method**: daily log-returns; common-trading-day complete cases = **1597 days**
  (2018-01-03..2026-06-12); ConnectednessApproach TVP-VAR, VAR(1), 10-step GFEVD,
  kappa1=kappa2=0.99, BayesPrior (Antonakakis-Chatziantoniou-Gabauer 2020).
- **code**: code/experiments/{gate1_estimate.R, gate1_gate_test.py} @ this commit.
- **software**: R 4.5.3; ConnectednessApproach 1.0.4; zoo 1.8.15 (userspace micromamba renv).
- **outputs**:
  - results/gate1_net_directional.csv  sha256 01ba7cfd936d8d4b… (1597 rows × 13 nodes net-directional)
  - results/gate1_tci.csv              sha256 180f03696f479960…
  - results/GATE1_VERDICT.md           sha256 92a237aa574921f9…
- **verdict**: BORDERLINE (mechanical rule); substantively leans DISCONFIRM of the
  strong twin-haven-flip headline (neither asset becomes a transmitter at Hormuz;
  JPY moves more haven-like; gold shows only a mild non-sign-changing rise). See
  GATE1_VERDICT.md. Estimation decoupled: this writes the committed net series; the
  gate test READS it.
