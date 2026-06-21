# DATA_PROVENANCE — Hormuz 2026 Connectedness Study

Append-only data log (PROJECT_SPEC §3.1). Every series that enters the project
gets a row, written WHEN it enters. Primary source is always a fetchable
identifier (FRED ID / Yahoo ticker / dated URL), never "from the prior project"
alone; for reused series both the `gold_pivot/` source path (in each
`*.provenance.md` sidecar) **and** the original primary source are recorded.
Machine-readable copy record: `data/_manifest.tsv`. Nothing enters from memory;
FRED "." missing markers are dropped, never interpolated.

> **APPEND-ONLY.** Add rows; never rewrite existing ones. Re-runs that change a
> committed hash are a SURFACE event logged with old→new, not a silent overwrite.

---

## 1. REUSED — copied from gold_pivot/, hash-verified (setup session, 2026-06-16)

Assembled by `code/build_connectedness_compendium.py`, which verified
`sha256(copy) == sha256(source) == recorded-sidecar-sha256` for all 20 series and
never edited a `gold_pivot/` original. Each copy carries a `*.provenance.md`
sidecar recording its `gold_pivot/` path + primary source + coverage + sha256.

<!-- BEGIN reused table (generated; see data/_provenance_reused_table.md) -->
| series_id | primary_source | method | coverage | sha256 (prefix) | reused/new |
|---|---|---|---|---|---|
| `Xt_transit_collapse` (Xt = -log(n_t/n_bar)) | PortWatch AIS Hormuz tanker counts | constructed (construct_X.py) | 2019-01-01..2026-04-26 | `aa9a91b61508…` | REUSED |
| `gold_daily` (COMEX gold front-month) | Yahoo GC=F | yfinance | 2022-01-03..2026-05-22 | `99af16470639…` | REUSED |
| `USDJPY` (yen per USD) | FRED DEXJPUS | FRED H.10 | 2024-01-02..2026-05-29 | `97ec38d47471…` | REUSED |
| `USDEUR` (USD per EUR) | FRED DEXUSEU | FRED H.10 | 2024-01-02..2026-05-29 | `153594aa08c8…` | REUSED |
| `USDCAD` (CAD per USD) | FRED DEXCAUS | FRED H.10 | 2024-01-02..2026-05-29 | `7fa080baf653…` | REUSED |
| `USDGBP` (USD per GBP) | FRED DEXUSUK | FRED H.10 | 2024-01-02..2026-05-29 | `ce7b06a84c56…` | REUSED |
| `USDCHF` (CHF per USD) | FRED DEXSZUS | FRED H.10 | 2024-01-02..2026-05-29 | `cdaa3aeecb01…` | REUSED |
| `USDAUD` (USD per AUD) | FRED DEXUSAL | FRED H.10 | 2024-01-02..2026-05-29 | `38c597c8491b…` | REUSED |
| `DFII10` (10y TIPS real yield) | FRED DFII10 | FRED keyed JSON API (2026-06-16) | 2003-01-02..2026-06-12 | `f031e7aacd61…` | REUSED |
| `T10YIE` (10y breakeven) | FRED T10YIE | FRED keyed JSON API (2026-06-16) | 2003-01-02..2026-06-15 | `cb7fba31e67b…` | REUSED |
| `DFII5` (5y TIPS real yield) | FRED DFII5 | FRED keyed JSON API (2026-06-16) | 2003-01-02..2026-06-12 | `834644ed1211…` | REUSED |
| `T5YIE` (5y breakeven) | FRED T5YIE | FRED keyed JSON API (2026-06-16) | 2003-01-02..2026-06-15 | `5c38bb756c80…` | REUSED |
| `DGS2` (2y Treasury CMT) | FRED DGS2 | FRED keyed JSON API (2026-06-16) | 1976-06-01..2026-06-12 | `5652b71fd3f3…` | REUSED |
| `brent` (Brent crude) | FRED DCOILBRENTEU | FRED | 1987-05-20..2026-05-18 | `638da9efdbe6…` | REUSED |
| `wti` (WTI crude) | FRED DCOILWTICO | FRED | 1986-01-02..2026-05-18 | `bfee1797cf2a…` | REUSED |
| `diesel` (NY Harbor ULSD) | FRED DDFUELNYH | FRED | 2006-06-14..2026-05-18 | `48abc3d3fbf5…` | REUSED |
| `henry_hub` (Henry Hub gas) | FRED DHHNGSP | FRED | 1997-01-07..2026-05-18 | `e42e0cc7959b…` | REUSED |
| `ttf_jun26` (TTF roll-clean Jun-26) | Yahoo TTFM26.NYM | yfinance | 2025-09-02..2026-05-22 | `e3710a3e875b…` | REUSED |
| `jkm` (JKM front-month, ROLL-UNVERIFIED) | Yahoo JKM=F | yfinance | 2022-01-03..2026-05-22 | `aac83cf9d7a0…` | REUSED |
| `cbot_wheat` (CBOT wheat) | Yahoo ZW=F | yfinance | 2022-01-03..2026-05-22 | `7ec488f792d8…` | REUSED |
<!-- END reused table -->

## 2. SURFACE-AND-STOP — coverage gap for Gate 1 (read before Gate 1)

Gate 1 compares the Hormuz window against **COVID (2020), Russia-Ukraine (Feb
2022), Israel-Hamas (Oct 2023)** over a ~2021–2026 estimation window. The reused
series above do **not** all span that window:

- **FX (`USDJPY`…`USDAUD`) start 2024-01-02** — they cover the Hormuz window only;
  they do **not** cover Russia-Ukraine (Feb 2022) or Israel-Hamas (Oct 2023), and
  miss most of a ~2021-2026 TVP-VAR estimation window.
- **`gold_daily`, `jkm`, `cbot_wheat` start 2022-01-03** — they miss COVID (2020)
  and the very start of Russia-Ukraine.
- **`ttf_jun26` starts 2025-09-02** — a single roll-clean contract; only the
  Hormuz window. A continuous/long TTF is needed for a multi-year network.

**Consequence:** Gate 1 must **re-fetch long-history versions** of gold and the
six FX rates (FRED FX series have long histories; a long daily gold series via
FRED LBMA or a continuous futures series), and a continuous long TTF, to estimate
the TVP-VAR across all four episodes. The short reused copies are retained as the
**Hormuz-window** references and for hash-continuity, but are **insufficient on
their own** for the Gate-1 multi-episode design. Listed in §3 as PENDING.

## 3. PENDING — NEW series Gate 1 will fetch (NOT fetched this setup session)

Recorded now so the Gate-1 session fetches each with full provenance. None is
present in this folder; experiments must fail loud until fetched (PROJECT_SPEC §4b).

| series_id | human_name | primary_source | method (planned) | needed by |
|---|---|---|---|---|
| `VIX` | CBOE Volatility Index (daily close) | Yahoo `^VIX` (or FRED `VIXCLS`) | yfinance / FRED | Gate 1 (risk-off node) |
| `GPRD` | Caldara-Iacoviello daily Geopolitical Risk index | matteoiacoviello.com (`data_gpr_daily_recent.xls`); col GPRD | documented file download | Gate 1 (generic-GPR comparator) |
| `gold_long` | long-history daily gold | FRED LBMA (e.g. `IR14270`) or continuous `GC=F` | FRED keyed API / yfinance | Gate 1 (multi-episode) |
| `USDJPY_long`…`USDAUD_long` | long-history H.10 FX (6) | FRED DEXJPUS/DEXUSEU/DEXCAUS/DEXUSUK/DEXSZUS/DEXUSAL | FRED keyed API | Gate 1 (multi-episode) |
| `ttf_long` | continuous/long TTF gas | Yahoo `TTF=F` (continuous) or vendor | yfinance | Gate 1 (multi-year network node) |
| (poss.) additional network nodes | per Gate-1 design memo | TBD primary source | TBD | Gate 1 |

> Existing reused FRED real-rate series (DFII10/T10YIE/DFII5/T5YIE/DGS2) already
> span 2003+ and need no refetch. The real-rate channel itself was DISCONFIRMED
> for this episode (gold_pivot `results/E2_VERDICT.md`) and is carried only as an
> honest "obvious explanation ruled out" (PROJECT_SPEC §4 claim discipline).

## 4. Integrity statement

Nothing entered from memory. Every reused series is hash-traceable to a
`gold_pivot/` committed source (which itself carries primary-source provenance)
via `data/_manifest.tsv` and the per-file sidecars; sha256(copy)==sha256(source)
==recorded for all 20. No value was interpolated, synthesized, or substituted.
New series are listed as PENDING and will be fetched live at Gate 1 or the
experiment fails loud.

## 5. Gate 1 fetch — ATTEMPTED, BLOCKED (surface-and-stop, 2026-06-21)

The Gate-1 long-history series (VIXCLS; the 6 FX DEXJPUS/DEXUSEU/DEXCAUS/DEXUSUK/
DEXSZUS/DEXUSAL; IR14270 LBMA gold; energy DCOILBRENTEU/DCOILWTICO/DDFUELNYH/
DHHNGSP from 2018; GPRD from matteoiacoviello) were NOT fetched: the keyless FRED
graph host (fredgraph.csv) flaps and throttles automated bulk access in this
environment — interactive curl catches good windows (200 in <1s) but the
unattended fetch script lands on sustained bad windows (HTTP/2 → curl exit 92
PROTOCOL_ERROR; HTTP/1.1 → exit 28 timeout), 0/13 across multiple multi-minute
runs. NO series was fabricated or substituted (PROJECT_SPEC §4b). These series
remain PENDING.

**Resolution (the robust route):** the FRED keyed JSON API host `api.stlouisfed.org`
is stable here (clean 400 on every probe, never hangs) and is the documented
programmatic route. `connectedness/code/experiments/gate1_fetch.py` now uses it
automatically when `FRED_API_KEY` is set (else falls back to the flaky keyless
route). matteoiacoviello.com (GPR) is reachable (200). Set `FRED_API_KEY`
(as in the gold_pivot E2 run) and re-run; the fetch → estimate → gate-test
pipeline then runs end-to-end.

## 6. Gate 1 fetch — DONE (2026-06-21, keyed FRED API + Yahoo gold) — resolves §5

With FRED_API_KEY provided by the PI, the 13 Gate-1 nodes were fetched from primary
sources (keyed FRED JSON API api.stlouisfed.org — stable, not the flaky keyless
host; Yahoo chart export for gold; matteoiacoviello for GPR). Each is committed to
data/raw/gate1/<id>.parquet with a *.provenance.md sidecar (api call key-redacted,
fetch date, coverage, sha256). FRED "." and Yahoo null markers dropped, never
interpolated. The API key is in the env var only — never written to any file
(leak-checked: 0 hits).

DIRECTION-OF-TRUTH CORRECTION (logged in DECISIONS): the planned long-gold node
`IR14270` returned only 101 obs — it is the **monthly** "Import Price Index (End
Use): Nonmonetary Gold", NOT a daily gold spot. FRED has no usable daily gold spot
(LBMA daily series discontinued). The gold node is therefore **GOLD_GCF = Yahoo
GC=F** (COMEX continuous front-month, daily, 2018-01-02..2026-06-19, 2129 obs). The
artifact/source won; the plan was corrected to the source.

| series_id | primary_source | method | coverage | obs |
|---|---|---|---|---|
| GOLD_GCF | Yahoo GC=F | chart JSON | 2018-01-02..2026-06-19 | 2129 |
| VIXCLS, DEXJPUS, DEXUSEU, DEXCAUS, DEXUSUK, DEXSZUS, DEXUSAL | FRED (keyed API) | JSON | 2018-01-02..2026-06-17 | ~2110-2156 |
| DCOILBRENTEU, DCOILWTICO, DDFUELNYH, DHHNGSP | FRED (keyed API) | JSON | 2018-01-02..2026-06-15 | ~2110-2140 |
| GPRD | matteoiacoviello.com | xls | 2018-01-01..2026-06-15 | 3088 |

Full hashes in each sidecar + data/raw/gate1/_provenance_rows.md.
