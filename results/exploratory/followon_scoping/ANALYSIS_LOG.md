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
