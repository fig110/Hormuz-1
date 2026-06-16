# Data provenance — gold_pivot compendium

Every artifact in this folder is either **REUSED** (copied byte-for-byte from a
committed source in the parent research repository, hash-verified on the way in)
or **NEW** (an external series the new experiments fetch at run time from a named
primary source — *not present here and never fabricated*).

The machine-readable record of every copied file is **`_manifest.tsv`**
(`dest · source · kind · sha256 · role`). Each copied data/code file also carries
a `<file>.provenance.md` sidecar. This document is the human-readable summary.

The copy was performed by `code/scripts/build_gold_pivot_compendium.py` in the
parent repo; it verifies `sha256(source) == sha256(copy)` for all 62 artifacts
and never edits an original.

---

## A. REUSED — copied in, hash-verified (DONE; available offline)

### A.1 Data series

| File (under `data/`) | Origin (parent repo) | Primary source | SHA-256 (prefix) |
|---|---|---|---|
| `processed/transit_collapse_intensity_daily.parquet` | `data/processed/…` | PortWatch AIS tanker counts → Xₜ=−log(nₜ/n̄) | `aa9a91b6…` |
| `raw/commodities/brent_daily.parquet` | `data/raw/commodities/…` | FRED **DCOILBRENTEU** | `638da9ef…` |
| `raw/commodities/wti_daily.parquet` | " | FRED **DCOILWTICO** | `bfee1797…` |
| `raw/commodities/diesel_daily.parquet` | " | FRED **DDFUELNYH** | `48abc3d3…` |
| `raw/commodities/henry_hub_daily.parquet` | " | FRED **DHHNGSP** | `e42e0cc7…` |
| `raw/commodities/ttf_jun26_daily.parquet` | " | Yahoo **TTFM26.NYM** (roll-clean) | `e3710a3e…` |
| `raw/commodities/jkm_daily.parquet` | " | Yahoo **JKM=F** (ROLL-UNVERIFIED) | `aac83cf9…` |
| `raw/commodities/cbot_wheat_daily.parquet` | " | Yahoo **ZW=F** | `7ec488f7…` |
| `raw/commodities/iron_ore_daily.parquet` | " | Yahoo **TIO=F** | `0cd99e04…` |
| `raw/commodities/gold_daily.parquet` | " | Yahoo **GC=F** (COMEX front-month) | `99af1647…` |
| `raw/fx/fx_jpy_usd_fred.parquet` | `data/raw/fx/…` | FRED **DEXJPUS** | `97ec38d4…` |
| `raw/fx/fx_usd_eur_fred.parquet` | " | FRED **DEXUSEU** | `153594aa…` |
| `raw/fx/fx_cad_usd_fred.parquet` | " | FRED **DEXCAUS** | `7fa080ba…` |
| `raw/fx/fx_usd_gbp_fred.parquet` | " | FRED **DEXUSUK** | `ce7b06a8…` |
| `raw/fx/fx_chf_usd_fred.parquet` | " | FRED **DEXSZUS** | `cdaa3aee…` |
| `raw/fx/fx_usd_aud_fred.parquet` | " | FRED **DEXUSAL** | `38c597c8…` |
| `raw/term_structure/brent_term_structure_daily.parquet` | `data/raw/…` | Yahoo **BZ=F / BZN26.NYM** | `2a8c673b…` |
| `raw/term_structure/wti_term_structure_daily.parquet` | " | Yahoo **CL=F / CLN26.NYM** | `892f1e39…` |
| `raw/term_structure/ttf_term_structure_daily.parquet` | " | Yahoo **TTFM26 / TTFN26.NYM** | `012b75a8…` |

### A.2 Reused code (`code/reused/`, byte-identical to frozen originals)

`construct_X.py` (+`.MODEL.md`), `wild_cluster.py`, `audit_wild_cluster.py`,
`estimate_real.py`, `estimate_phase4_term_structure.py`, `model.py`,
`model_part2.py`, `compute_fx_placebo.py`, `acquire_fx.py`, `plot_fx_placebo.py`.
Hashes in `_manifest.tsv`. (Code copies carry **no inserted header** so the copy
stays hash-identical to the source; provenance is in the `.provenance.md` sidecar.)

### A.3 Reused results (`results/reused/`) — the Tier-0 numbers the paper reuses

`exposure_shares_real.csv`, `table_real_cross_section.csv`,
`table_real_definition_sensitivity.csv` (β=+0.4074, R²=0.806, WCR p 0.0087/0.0078/0.0075),
`regression_real_s_consumption.txt`, `gas_placebo_real.csv` (HH +0.07% / TTF +41.57% / JKM +34.14%),
`audit_wild_cluster_real.csv`, `audit_wild_cluster_null_sim.csv`, `table_real_flagged_swing.csv`,
`table_phase4_term_structure_event_study.csv`, `table_phase4_term_structure_dose_response.csv`,
`fx_placebo_event_window.csv` (CAD +0.23% / EUR +1.70% / JPY +0.91% USD-appreciation),
`fx_placebo_summary.txt`, and the relegated structural-overlay outputs
(`calibration_parameters{,_part2}.csv`, `structural_objects.csv`, `decomposition_per_commodity.csv`).

Paper figures: `paper/figures/{fig_doseresponse,fig_gas_placebo,fig_term_structure,fig_fx_placebo}.pdf`.

### A.4 Cited-source provenance files (`data/provenance_sources/`)

12 `docs/verification/*.md` records copied in: IEA OMR Mar-2026, IEA 400 mb
release, Kiel PB 206, IFPRI, the closure event (contemporaneous sources), EIA
Brent-WTI, Morgan Stanley/Gower gold, Ranaldo-Söderlind, Habib-Stracca, Kilian
2009, Alquist-Kilian 2010, OPEC+ 5-Apr.

### A.5 Headline reused numbers → backing artifact (all RESOLVE)

| Paper claim | Backing reused artifact |
|---|---|
| β = +0.41, R² = 0.81, WCR p < 0.01 | `results/reused/table_real_definition_sensitivity.csv` (0.4074 / 0.806 / 0.0087) |
| Gas placebo +0.1% / +41.6% / +34.1% | `results/reused/gas_placebo_real.csv` |
| Gold −1.6% event / −11.1% March | `data/raw/commodities/gold_daily.parquet` (pre $5230.50 → last-March $4647.60) |
| Yen −0.9%, euro −1.7%, CAD +0.2% | `results/reused/fx_placebo_event_window.csv` (+0.91 / +1.70 / +0.23) |
| Xₜ event-window mean 3.48 | `data/processed/transit_collapse_intensity_daily.parquet` |
| Term-structure backwardation + IEA reversal | `results/reused/table_phase4_term_structure_event_study.csv` |

---

## B. NEW — external series the experiments fetch at run time

These are **never fabricated**. Each experiment fetches from the named primary
source and **fails loud** (no substitution) if the source is unreachable. See
`code/experiments/` and `../REPLICATION.md`.

### B.1 FETCHED and committed (E2, 2026-06-16)

E2's five FRED series were fetched via the keyed FRED JSON API (documented,
auditable urllib call — not a scrape) and committed under
`data/raw/fred_real_rates/`. Each carries a `*.provenance.md` sidecar (series id,
exact API call with key redacted, fetch date, sha256, coverage) and a row in
`_manifest.tsv`. FRED "." missing markers were dropped, never interpolated.

| File (under `data/raw/fred_real_rates/`) | FRED series | Coverage | SHA-256 (prefix) |
|---|---|---|---|
| `DFII10_daily.parquet` | 10y TIPS real yield | 2003-01-02 … 2026-06-12 | `f031e7aa…` |
| `T10YIE_daily.parquet` | 10y breakeven inflation | 2003-01-02 … 2026-06-15 | `cb7fba31…` |
| `DFII5_daily.parquet` | 5y TIPS real yield | 2003-01-02 … 2026-06-12 | `834644ed…` |
| `T5YIE_daily.parquet` | 5y breakeven inflation | 2003-01-02 … 2026-06-15 | `5c38bb75…` |
| `DGS2_daily.parquet` | 2y Treasury CMT | 1976-06-01 … 2026-06-12 | `5652b71f…` |

E2 ran on these + the reused gold copy → verdict **DISCONFIRM** (`results/E2_VERDICT.md`).

### B.2 Still pending fetch (NOT in this folder; fail-loud until fetched)

| Series | Primary source | Used by |
|---|---|---|
| Daily GPR **GPRD** | Caldara-Iacoviello (matteoiacoviello.com) | E1 |
| Long-history gold + **DEXJPUS/DEXUSEU/DEXCAUS** | FRED | E3 (2008/2020/2022 episodes) |
| **SP500**, **VIXCLS** | FRED | E4 |
| Net-oil-import intensity per economy | IEA/EIA (user-supplied, cited, in `E6/inputs/`) | E6 |

> The six FX series and gold for the **Hormuz window** are REUSED (Section A);
> E3/E6 need *longer histories* or *additional economies* that are NEW fetches.

---

## C. Integrity statement

Nothing in this folder entered "from memory." Every reused value is hash-traceable
to a committed source via `_manifest.tsv`; every new series is fetched live from a
named primary source or the experiment refuses to run. No value was interpolated,
synthesized, or substituted to make any script complete.
