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

### 0.2 R (connectedness estimation) — **PROVISIONED (2026-06-21), userspace, no sudo**
The TVP-VAR / Diebold-Yilmaz connectedness and DCC-GARCH estimation use R. R is
now installed in a userspace micromamba environment (the system has no
passwordless sudo, and apt/conda were unavailable, but conda-forge + CRAN egress
is open — only FRED/Yahoo are blocked). Reproduce the toolchain with:
```bash
# 1. bootstrap micromamba (userspace; conda-forge egress is open)
curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xj bin/micromamba
export MAMBA_ROOT_PREFIX="$HOME/micromamba"
# 2. R + compiler toolchain + binary R deps + the C libs the CRAN garch stack needs
./bin/micromamba create -y -n renv -c conda-forge \
  r-base c-compiler cxx-compiler fortran-compiler make pkg-config \
  r-rcpp r-rcpparmadillo r-xts r-zoo r-data.table r-mass r-matrix \
  gmp mpfr nlopt
# 3. the three estimation packages from CRAN (build from source against the conda libs)
P="$HOME/micromamba/envs/renv"
./bin/micromamba run -n renv bash -c \
  "CPPFLAGS=-I$P/include LDFLAGS='-L$P/lib -Wl,-rpath,$P/lib' PKG_CONFIG_PATH=$P/lib/pkgconfig \
   Rscript -e 'install.packages(c(\"rugarch\",\"rmgarch\",\"ConnectednessApproach\"), repos=\"https://cloud.r-project.org\", Ncpus=parallel::detectCores())'"
```
**Installed and load-verified (2026-06-21):** R 4.5.3 · `ConnectednessApproach`
1.0.4 (TVP-VAR + QVAR; Gate 1/2) · `rmgarch` 1.4.2 / `rugarch` 1.5.5 (DCC-GARCH) ·
`frequencyConnectedness` 0.2.4 (Baruník-Křehlík frequency-domain; Gate 3) · `xts`
0.14.2 · `zoo` 1.8.15. A TVP-VAR smoke test ran end-to-end and returned a TCI.

**Invoke R for Gate 1+** (the env is outside the repo, under `~/micromamba/`):
```bash
~/micromamba/bin/micromamba run -n renv Rscript connectedness/code/experiments/<gate1>.R
```
> Note: the env lives at `~/micromamba/envs/renv` (outside the compendium, like a
> system R would be); the compendium records the exact create commands above so a
> replicator rebuilds the identical toolchain. The data-fetch boundary is
> unchanged — FRED keyed API needs `FRED_API_KEY`; Yahoo/matteoiacoviello need
> egress (DATA_PROVENANCE §3).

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
