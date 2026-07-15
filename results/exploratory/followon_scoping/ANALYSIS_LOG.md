# ANALYSIS_LOG — follow-on scoping (dose-commensurability measurement)

Append-only. Session: follow-on Phase 0 scoping, 2026-07-14. All analyses descriptive —
no estimation, no hypothesis test, no paper claim. Decision rules pre-registered in each
script docstring BEFORE running.

## 2026-07-14 — dose-commensurability measurements

| analysis_id | what_it_computes | input | code_path | software | outputs (sha256) | date_run |
|---|---|---|---|---|---|---|
| followon_dose_commensurability | Per-event throughput-loss metrics (pct_loss, z_mean, z_min_day, persist_frac on n_tanker and n_total; baseline = trailing 120d) for Suez 2021 (committed window), BAM Nov24–Feb25 (committed window), Hormuz 2026 (closure date, calendar-month end), Panama (data-driven min-90d-rolling n_total in 2023–24, rule pre-registered) | parent raw `imf_portwatch_chokepoints_daily` (`../../Data/raw/block_a_chokepoint/portwatch/portwatch_chokepoints_daily.csv`; parent manifest is provenance authority; READ-ONLY) | `code/scripts/followon_dose_commensurability.py` | python 3.13.7 / numpy 2.4.4 / pandas 3.0.2 | `dose_commensurability_metrics.csv` = `c3dde35bc720986…9607bc8e`; `event_series_daily.csv` = `8ecaf2b6869e830…4cc33602e6` | 2026-07-14 |
| followon_bam_window_detect | BAM actual-drawdown window detection (same pre-registered min-90d-rolling rule as Panama, search 2023-06→2025-06) + same metric set vs trailing-120d baseline | same parent raw | `code/scripts/followon_bam_window_detect.py` | same | `bam_detected_window_metrics.csv` = `1c7c03fd50b53c1…45755e8` | 2026-07-14 |
| followon_bam_fixed_baseline | BAM detected-window dose vs a FIXED calendar reference (2023-06-01→10-31) — quantifies baseline-convention sensitivity | same parent raw + committed `bam_detected_window_metrics.csv` | `code/scripts/followon_bam_fixed_baseline.py` | same | `bam_fixed_baseline_metrics.csv` = `3baf864729bf77d…990db664` | 2026-07-14 |

Headline measured facts (feeding `docs/followon/dose_commensurability_memo.md`):
- Hormuz 2026: n_tanker −92.6% (z_mean −4.09, persist 0.97) — sharp, deep, sustained cut.
- Suez 2021: window-mean dose small (n_total −1.9%, z_mean −0.14) but z_min_day −7.17 —
  a ~week blockage inside a 39-day window; the dose is WINDOW-LENGTH-DEFINED.
- BAM committed window (Nov24–Feb25): NO drawdown (n_tanker +1.3%, n_total +5.3%) —
  SURFACE: the Paper-1 committed BAM window carries zero throughput dose.
- BAM detected trough (2024-06-20→09-17): −8.5% n_total vs trailing baseline (z −0.47)
  but −60.5% (z −5.32) vs fixed 2023-06→10 reference — a ~10× dose swing from the
  baseline convention alone. Slow-onset events have no convention-free dose.
- Panama detected (2023-12-07→2024-03-05): n_total −29.7% (z_mean −2.33, persist 0.60) —
  moderate, sustained rationing.

Surface-and-stop events this block: the BAM committed-window zero-dose finding (reported
in the memo §3, deferred to PI); none other. Nothing fabricated; parent repo read-only.

## 2026-07-14 — BAM feasibility gate (PAP §5, tag followon-pap-v0.1; PI-authorized)

| analysis_id | what_it_computes | input | code_path | software | outputs (sha256) | date_run |
|---|---|---|---|---|---|---|
| followon_bam_feasibility_gate | PAP §5 numeric rule verbatim: Cape of Good Hope n_total, fixed baseline 2023-06-01→10-31 (m=52.935, s=14.141), 30d rolling mean over 2023-11-01→2024-12-31; longest m+2s run, peak ratio, verdict | parent raw `imf_portwatch_chokepoints_daily` (READ-ONLY; committed data only per gate rule) | `code/scripts/gate_bam_feasibility.py` (rule restated in docstring; criteria fixed in tagged PAP BEFORE the Cape 2023–24 series was inspected) | python 3.13.7 / numpy 2.4.4 / pandas 3.0.2 | `bam_gate_report.txt` = `d732b6ab288cfa4…55c87586d`; `cape_daily_ramp.csv` = `ce47cb537c3ebeb…8d8048ac2` | 2026-07-14 |

**VERDICT: PASS.** Longest run above m+2s = 242 consecutive days (rule ≥60); peak
R_t/m = 1.896 (rule ≥1.15); peak z = +3.354 SD. Per the tagged PAP, on PASS the BAM
rerouting dose is Cape excess transits over the fixed baseline (% and SD units), and
BAM enters the panel via a PAP amendment setting its window/baseline. HALTED to PI
before any such amendment or any BAM price-data assembly.

## 2026-07-15 — directed-sequence checks (steps 1-4, PI ruling 2026-07-15)

| analysis_id | what_it_computes | input | code_path | software | outputs (sha256) | date_run |
|---|---|---|---|---|---|---|
| followon_bam_ttf_contract_check | Coverage rule + roll-boundary/liquidity diagnostic for BAM's TTF leg on DBnomics ICE fixed-month contracts (Mar24/Apr24/May24) | `api.db.nomics.world/v22` ICE/DUTCH_TTF_GAS_FUTURES (public, no key) | `code/scripts/bam_ttf_contract_check.py` | python 3.13.7 / pandas 3.0.2 / numpy 2.4.4 | `bam_ttf_contract_check.csv` = `ee371c8fd49e08d…8bf589e`; `bam_ttf_contract_check_report.txt` = `34b7a2194e772fe…d91c1429e9` | 2026-07-15 |
| followon_bam_panel_definition_check | Exact-RI combinatorial floor for BAM's collapsed 1-exposed(TTF)-vs-4-unexposed panel; descriptive unexposed-leg Δlogs from already-committed flagship data | committed flagship parquets (henry_hub/gold/wti/iron_ore) + bam_ttf_contract_check.csv | `code/scripts/bam_panel_definition_check.py` | same | `bam_panel_definition_unexposed_dlogs.csv` = `d028053cb59cf92…8022b9c47`; `bam_panel_definition_report.txt` = `51d45177001ac86…5dff13f4f0` | 2026-07-15 |
| followon_comtrade_share_anchors | UN Comtrade public preview API queries (24 pre-registered, HS-code x reporter x partner x year) for Suez/Panama exposure-share magnitudes | `comtradeapi.un.org/public/v1/preview/C/A/HS` (public, no key) | `code/scripts/comtrade_share_anchors.py` | same | `comtrade_share_anchors.csv` = `3f4dbce3ac04e5a…6165417306`; `comtrade_queries_log.md` = `69d063c94a8e4c0…345b3806b70` | 2026-07-15 |

**Step 1 result: PASS/PASS.** Apr24 fixed contract (CONTRACT=5756699) covers both
the onset window and Object-1 pre-anchor; Mar24/Apr24/May24 onset Δlogs same-signed
and monotonic (−0.61%/−0.79%/−0.97%). BAM's TTF leg is LOCKED to Apr24.

**Step 2 result: COLLAPSES.** With gasoil ruled descriptive-only (PI), BAM's
Fisher-eligible exposed set is n=1 (TTF only) vs 4 unexposed. Exact-RI floor
C(5,1)=5, two-sided floor p=2/5=0.40 — a combinatorial fact, exceeds 0.10 regardless
of data. Per PI's own pre-registered collapse criterion: BAM → Tier 2 (descriptive).
See Amendment A2, `docs/followon/pap_amendments.md` (PROPOSAL, awaiting confirmation).

**Step 3 result: no fixed-contract source found for corn/soy on any platform probed
(DBnomics has no CBOT dataset; Yahoo fixed-month tickers all delisted).**
ROLL-UNVERIFIED flag stands for Panama's corn/soy legs if used as load-bearing —
same treatment precedent as the flagship's JKM. Not a HALT; anticipated fallback.

**Step 4 result: PARTIAL — 14/24 queries returned data, 10 hit HTTP 429 (rate
limit) on the free preview tier.** Two data-quality concerns disclosed: implausible
zero returns on three queries (likely classification/flow-code mismatch, not
genuine zero trade) and one near-trivial Kuwait-crude record. **No exposure share
derived or asserted from this pull** — recommend a paced (rate-limit-respecting)
follow-up before any share is computed from Comtrade data. Full session narrative:
`results/exploratory/followon_scoping/directed_sequence_report.md`.

Notes: no price panel assembled for BAM or Panama this session; no Fisher
combination computed for any event; UN Comtrade share figures explicitly withheld
from use pending verification, per the anti-hallucination rule (no unverified
number stated as fact).
