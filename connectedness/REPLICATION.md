# Replication guide — connectedness

End-to-end instructions to reproduce the Hormuz 2026 connectedness study from this
folder. As of the setup session only the reusable inputs are in place; estimation
begins at Gate 1.

## 0. Environments

### 0.1 Python (data plumbing, provenance, any Python-side analysis)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install pandas numpy pyarrow matplotlib openpyxl xlrd
```
- `pyarrow` reads the copied `.parquet` series; `openpyxl`/`xlrd` read the
  Caldara-Iacoviello daily GPR `.xls`.
- The assembly tool `code/build_connectedness_compendium.py` re-copies + re-hash-
  verifies the reused series from `gold_pivot/` (needs the parent tree present;
  for a clean clone the copied `data/` + `DATA_PROVENANCE.md` are the record).

### 0.2 R (connectedness estimation) — **REQUIRED at Gate 1; NOT yet available here**
The TVP-VAR / Diebold-Yilmaz connectedness and DCC-GARCH estimation use R:
```r
install.packages(c("ConnectednessApproach", "rmgarch", "rugarch", "zoo", "xts"))
```
- `ConnectednessApproach` — TVP-VAR + QVAR + frequency-domain (Baruník-Křehlík).
- `rmgarch` / `rugarch` — DCC-GARCH dynamic correlations.

> **PI item (surfaced this session):** `R` / `Rscript` are **NOT installed** in
> the current environment. Gate 1 needs either (a) an R-capable environment with
> the packages above, or (b) PI approval to use a Python TVP-VAR equivalent
> (e.g. a statsmodels/`numpy` TVP-VAR with a Diebold-Yilmaz GFEVD implementation).
> Do not run the estimation until this is resolved — logged in `DECISIONS.md`.

## 1. Reproduce the setup (offline)
```bash
python3 code/build_connectedness_compendium.py    # copies + hash-verifies 20 series
# verify any series against its recorded hash:
sha256sum data/raw/fred_real_rates/DFII10_daily.parquet   # compare to DATA_PROVENANCE.md
```
All inputs and hashes are in `data/_manifest.tsv` and `DATA_PROVENANCE.md`.

## 2. Gate 1 — what the next session fetches and runs (NETWORK-ENABLED)

**Fetch (with full provenance → DATA_PROVENANCE.md rows; fail loud if blocked):**
- **VIX** — Yahoo `^VIX` (or FRED `VIXCLS`).
- **GPRD** — Caldara-Iacoviello daily GPR, `https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls`.
- **Long-history gold + 6 FX + continuous TTF** — the reused copies start 2024
  (FX) / 2022 (gold) and **do not cover** Russia-Ukraine (Feb 2022) or
  Israel-Hamas (Oct 2023); refetch long histories (FRED keyed API for FX/real
  rates; FRED LBMA or continuous `GC=F` for gold; continuous `TTF=F` for gas).
  FRED keyed API needs `FRED_API_KEY` (the keyed host is reachable even where the
  keyless CSV is blocked — see `gold_pivot/code/experiments/common.py`).

**Run (R, decoupled estimate→plot; log to ANALYSIS_LOG.md):**
1. Build the daily multi-asset return panel over ~2021–2026 across the network
   nodes (gold, JPY + the other FX, the energy commodities, VIX, GPR).
2. TVP-VAR connectedness (`ConnectednessApproach`): total + net-directional +
   pairwise; extract gold/JPY net-directional series.
3. Mark the four episode windows (COVID, Russia-Ukraine, Israel-Hamas, Hormuz)
   and test whether the **Hormuz** window shows a distinct gold/JPY flip vs the
   others — the Gate-1 haven-flip verdict.
4. **HALT** and report CONFIRM / DISCONFIRM / BORDERLINE with the actual
   net-directional numbers. Do not write manuscript prose before the human rules.

## 3. Status legend
- **DONE (setup):** reusable inputs copied + hash-verified; logs + spec in place.
- **NEXT (Gate 1):** long-history + VIX + GPR fetch, TVP-VAR haven-flip test, HALT.
- Later gates (G2 chokepoint-overlay, G3 robustness, G4 provenance/replication)
  run only as each prior gate's human ruling licenses them.
