# Transit-collapse intensity X_t — construction

Status: Session 4.8 / 4.9 / 4.10 (2026-05-05).
Authoritative spec source: PAP §3.1 / §4.2 (Amendment 3 simplification — Z_t = X_t).
Inputs: parent's IMF PortWatch (Sole input post-Amendment 5).

---

## 0. Pinned constants

| Constant | Value | Pinned by | Used in |
|---|---|---|---|
| `X_BAR` (event-window typical X̄) | **3.27** | Amendment 6 §6.6 (Session 4.10) | Cross-method aggregator units conversion: Method (a) implied_level_response = β̂_(a) × X̄ |
| Hormuz baseline window | 2025-12-01 → 2026-02-27 | Amendment 5 §5.6 (Session 4.9) | All X_t variants for Hormuz |

The X̄ value is the mean of X^(PortWatch_tanker) for Strait of Hormuz over March 2026
(the closure-window first month). Computed from -log(1.94 / 45.83) = 3.16, with the
slightly-broader 3.27 figure covering the late-Feb to early-April closure window where
X is at its sustained peak. Pinned for transparency; sensitivity at X̄ ∈ {1.0, 3.27, 5.0}
reported as columns in `results/exploratory/cross_method_consistency/summary_table_v2.parquet`.

---

## 1. Definition

For each chokepoint c at date t,

    X^(v)_{c,t}  =  -log( transits^(v)_{c,t} / transits^(v,baseline)_c )

where:

| Symbol | Meaning |
|---|---|
| v | Variant index — one of {PortWatch_tanker, PortWatch_total, GFW_AIS_tanker, GFW_SAR_proxy} |
| transits^(v)_{c,t} | Daily transit count for chokepoint c, variant v, date t |
| transits^(v,baseline)_c | Pre-event baseline mean for chokepoint c, variant v |

Convention: X > 0 ⟺ collapse (transits below baseline). X < 0 ⟺ above-baseline activity.
By construction, mean over the baseline window is approximately 0.

A small numerical floor `transits := max(transits, 1)` is applied before
the log to prevent `−log(0) = +∞` — the floor pushes the trough X up to
`−log(1/baseline)` which is finite. Days with the floor active are
flagged as `floor_active = True` in the output parquet.

## 2. Baseline window

Pre-event 90-day window: **2025-12-01 → 2026-02-27 inclusive** (89 days,
one less than 90 because the closing day 2026-02-28 is the first
event-day in PAP §3.6 sample period). Baseline mean is the simple
arithmetic mean over the 89 days for each chokepoint × variant.

Pinned constant. Any future revision requires a PAP amendment because
the baseline shift would change all X_t values for every spec
downstream.

## 3. Variants

> **Variant set finalized per `docs/pap_amendments.md` Amendment 5
> (Session 4.9, 2026-05-05).** Two variants only: PortWatch_tanker
> (headline) and PortWatch_total (sensitivity). The Session-4.8
> GFW_polygon_nonfishing and GFW_SAR_proxy variants are removed from
> the X_t parquet — they measure different constructs (polygon-presence,
> per-pass SAR detections) from PortWatch's gate-crossings, and a
> robustness comparison would be apples-to-oranges. SAR is repurposed
> as a separate descriptive **trapped-vessel index** at
> `code/02_impute/trapped_vessel_index/construct_TVI.py` →
> `data/processed/trapped_vessel_index_daily.parquet`.

### 3.1 PortWatch_tanker (HEADLINE)

- Source: parent `imf_portwatch_chokepoints_daily` column `n_tanker`
- Per chokepoint daily, no further aggregation.
- Coverage: 2019-01-01 → 2026-04-26 for all 28 chokepoints PortWatch covers.
- Used for: the main LP-IV first stage in Session 6.

### 3.2 PortWatch_total

- Source: parent `imf_portwatch_chokepoints_daily` column `n_total`
- Broader chokepoint pressure including container, dry bulk, general cargo, ro-ro, cargo.
- Coverage: same as PortWatch_tanker.
- Used for: robustness on whether the chokepoint stress is tanker-specific
  or extends to all maritime traffic. A divergent X^(PortWatch_total)
  signal during the closure (e.g., container traffic continued while
  tankers stopped) is itself an interesting finding.

### 3.3 GFW_polygon_nonfishing (renamed Session 4.8 from GFW_AIS_tanker)

- Source: parent `gfw_ais_presence_hormuz_hourly` (JSONL, ~1.8M rows)
- Filter: `vesselType ∈ {CARGO, OTHER, BUNKER, PASSENGER, CARRIER}`.
  IMPORTANT: GFW v3 4Wings public-presence taxonomy does NOT include
  'TANKER' as a vesselType value — tankers are subsumed under 'OTHER'
  in the public-tier classification. The non-fishing set is the closest
  achievable proxy.
- Daily count = unique `mmsi` per date.
- Coverage: 2017-01-01 → 2026-04-30 (Hormuz polygon only).

**Critical Session 4.8 finding (S4 surface).** GFW Vessel Presence measures
**polygon presence** (a vessel anchored in the box for 5 days is counted
on each of those 5 days), while PortWatch measures **gate-line crossings**
(each transit counted once at the gate). These are different constructs.
Pre-event 2024-2025 correlation between PortWatch n_tanker (gate-crossing)
and GFW non-fishing (polygon-presence) is essentially zero (≈ -0.01),
which is **expected and not a bug** — it confirms the two metrics are
measuring different things.

Per Session 4.8 PI brief S4 ("If GFW vs PortWatch pre-event correlation
< 0.85: surface diagnostic plots, do NOT proceed to Stage 2"), the
diagnostic is surfaced; the X_GFW_polygon_nonfishing variant is **not**
treated as an independent reconstruction of transit counts and is **not
used as a primary X_t variant** in headline LP-IV estimation. It is
retained in the parquet only as a complementary descriptive signal of
maritime activity in the polygon, with this caveat documented.

To obtain a true independent reconstruction of gate-crossings from GFW
data, per-vessel trajectory crossings of the 26°35'N gate-line would
need to be reconstructed from the per-position events endpoint
(`/v3/events`), not the aggregate `/v3/4wings/report`. That work is
deferred — a Session 4.9+ task if PI authorises.

### 3.4 GFW_SAR_proxy

- Source: parent `gfw_sar_detections_hormuz` (JSONL, ~36k rows)
- Each record gives daily SAR detection count per spatial cell within
  the polygon. Sum `detections` across cells per date.
- Coverage: 2017-01-01 → 2026-04-30 (Hormuz polygon only).
- **Length filter caveat:** the PI's S5 specified `length_m ≥ 150` filter
  for tanker/cargo proxy. The GFW v3 4Wings public-global-sar-presence
  endpoint returns daily aggregates without a per-detection length field
  at this granularity; the length filter is therefore NOT applied here.
  A more granular per-detection endpoint would be required to apply
  length_m filtering. Consequence: SAR proxy includes all SAR-detected
  vessels, including some that would be filtered out by length ≥ 150.
  Surfaced for Session 6 referee response.
- Used for: AIS-darkness-independent robustness check. A vessel that
  switches off its AIS transponder during the closure is invisible to
  PortWatch and GFW AIS but still appears in SAR detections (Sentinel-1
  imagery is non-cooperative). If `X^(SAR)` collapses similarly to
  `X^(AIS)` during the event, the AIS-undercount referee critique is
  rebutted.
- **Sentinel-1 revisit caveat (downstream control required):** detection
  density per day depends on the active Sentinel-1 satellite count.
  Sentinel-1A + 1B 2014-04 → 2021-12 (6-day revisit), S1A only
  2021-12 → 2025-01 (~12-day revisit), S1A + S1C 2025-01 → 2026-04-17,
  S1A + S1C + S1D 2026-04-17 → present (3-satellite). The X^(SAR) series
  inherits step-function changes in baseline density at these dates.
  Mitigations: report X^(SAR) as percentage change against a
  satellite-count-corrected baseline; or use it only over windows where
  the satellite count is constant (e.g. event window 2026-02-28 → 2026-04-17
  has 2 satellites consistently).

## 3.5 Eight-chokepoint contemporaneous placebo (HEADLINE FINDING — locked Session 4.10)

The eight-chokepoint event-window panel at
`results/exploratory/eight_chokepoints/event_window_X_panel.parquet`
produced in Session 4.9 commit `d30342c` is **locked as a permanent
finding** per PI Decision 5 (Session 4.10).

**Headline result:** Hormuz event-window (2026-02-28 → 2026-04-30) mean
X^(PortWatch_tanker) = +3.04, vs. max non-Hormuz = +0.47 (Luzon Strait);
6× separation. Within the eight PI-headline chokepoints (Hormuz, Suez,
BAM, Bosporus, Panama, Malacca, Gibraltar, Dover), Hormuz is uniquely
visible — the seven controls span -0.28 to +0.15 (essentially baseline
noise).

This becomes a primary §4.4 Defense-narrative finding in the paper per
Amendment 5 §5.3 Decision 3 — the contemporaneous cross-chokepoint
placebo rules out alternative-shock confounds (e.g., did global
maritime traffic decline in March 2026 for unrelated reasons?). With
seven non-Hormuz chokepoints showing flat X_t, that confound class is
ruled out.

The locked artefact carries:
- `event_window_X_panel.parquet` — 4,116 rows × 28 chokepoints × event
  window 2025-12 → 2026-04
- `event_window_rank.csv` — rank ordering by event-window mean X
- `HEADLINE_FINDING.md` — one-line marker pinning the result at
  d30342c
- Lineage sidecar tracing back to parent's `imf_portwatch_chokepoints_daily`

Headline figure source for Session 5.5.

---

## 4. OOS-replication chokepoints

Same construction applied to seven other PortWatch chokepoints relevant
to PAP §8 OOS replications:

- Suez Canal (Suez 2021 Ever Given event)
- Bab el-Mandeb Strait (BAM 2024 Houthi event)
- Bosporus Strait (RU-UA 2022 grain-corridor proxy)
- Panama Canal (2023-2024 drought)
- Malacca Strait (placebo / control)
- Gibraltar Strait (placebo / control)
- Dover Strait (English Channel — placebo / control)

Output: `data/processed/transit_collapse_intensity_daily_other_chokepoints.parquet`.
Each chokepoint gets its own pre-event baseline window pinned per OOS event:

| Chokepoint | Baseline window | Event window |
|---|---|---|
| Suez Canal | 2021-02-01 → 2021-03-22 (49 days pre-Ever-Given) | 2021-03-23 → 2021-04-30 |
| Bab el-Mandeb | 2024-08-01 → 2024-10-31 (90 days pre-Houthi escalation) | 2024-11-01 → 2025-02-28 |
| Bosporus | 2022-01-01 → 2022-02-23 (54 days pre-RU-UA) | 2022-02-24 → 2022-09-30 |

Other chokepoints get a generic 2024 baseline (full year mean) and run as
placebo / control (no event-specific baseline).

## 5. Hyperparameters

| Hyperparameter | Default | Justification |
|---|---|---|
| Hormuz baseline window | 2025-12-01 → 2026-02-27 (89 days) | Pre-event normal traffic; pinned per PI brief |
| Numerical floor for log | transits := max(transits, 1) | Prevents -∞ at trough days; flagged in output |
| Vessel-type filter for GFW_AIS | TANKER + CARGO | Matches PortWatch n_tanker + n_cargo aggregation |
| Length filter for SAR | NONE (caveat above) | Aggregate-level endpoint lacks per-detection length |
| Output parquet path | `data/processed/transit_collapse_intensity_daily.parquet` | This-repo derived artefact; lineage sidecar tracks 4 inputs |

## 6. Diagnostic plots

Written to `results/exploratory/transit_intensity/`:

1. **`hormuz_4_variants.png`** — X_t time series for all four variants
   2025-Q4 → 2026-Q2, overlaid on one panel.
2. **`hormuz_n_tanker_event_annotated.png`** — PortWatch n_tanker daily
   counts 2025-12 → 2026-04 with closure event (2026-02-28) and any SPR
   release dates annotated.
3. **`pairwise_corr_table.csv`** — pairwise correlation table for the
   four variants over (a) pre-event window 2024 → 2025-Q4 and (b) event
   window 2026-02-28 → latest.
4. **`eight_chokepoints_X_tanker.png`** — X^(PortWatch_tanker) for the
   eight headline chokepoints stacked vertically; Hormuz event should be
   visually distinct from non-event chokepoints (placebo confirmation).
