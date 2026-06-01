# Flagship Phase 3 — REAL Cross-Sectional Dose-Response

- **Scope**: `flagship`
- **Session date**: 2026-06-01
- **Authoring agent**: Claude Code (Opus 4.7 1M context), under CLAUDE.md §15
- **PI**: human reviewer
- **Label**: **REAL** — Phase 3 estimate on the locked nine-series panel
  with proper small-J wild-cluster bootstrap inference under three
  primary-sourced share definitions. Sibling to `PHASE3_PRELIMINARY.md`,
  which remains untouched for the audit trail.

This document records the real Phase 3 cross-sectional dose-response.
It is verdict-led and reads from frozen artifacts only (no in-document
recomputation). All numerical values trace to `results/exploratory/`
artifacts via the lineage sidecars listed in §6.

---

## 1. Verdict — STRONG (under every definition)

**The cross-sectional dose-response holds STRONGLY under all three
primary-sourced share definitions. The within-commodity gas placebo
holds STRONGLY: Henry Hub effectively zero; TTF (Europe) and JKM (Asia)
both very large positive.**

| Share definition | β | SE_wild | t_wild | 95% CI (wild) | p_wild | R² | N |
|---|---:|---:|---:|---:|---:|---:|---:|
| `s_consumption` | **+0.4074** | 0.0692 | **+5.24** | [+0.282, +0.534] | 0.0000 | 0.806 | 9 |
| `s_seaborne` | **+0.2719** | 0.0747 | **+3.23** | [+0.147, +0.397] | 0.0375 | 0.706 | 9 |
| `s_central` | **+0.3324** | 0.0745 | **+3.97** | [+0.207, +0.459] | 0.0000 | 0.761 | 9 |

Inference: Webb (2014) six-point wild-cluster bootstrap (CGM 2008
framework), J = 9 clusters (one cluster per commodity), B = 10 000,
seed = 20 260 501. Pure-numpy primitive extracted as additive sibling
`code/07_readiness/wild_cluster.py` from the existing
`exp10_pooled_cross_event.py` bootstrap; the original file is
unmodified (CLAUDE.md §15.2 "extend additively").

**Gas placebo three-way (the spine):**

| Series | Δlog (event window) |
|---|---:|
| Henry Hub | **+0.07 %** |
| TTF Jun-26 (roll-clean) | **+41.57 %** |
| JKM naive (ROLL-UNVERIFIED) | **+34.14 %** |

Differentials: TTF − HH = **+41.50 pp**; JKM − HH = **+34.07 pp**;
JKM − TTF = −7.43 pp (the Asian leg of the spine slightly under the
European leg in absolute Δlog, consistent with the Phase 0
EIA documentation of HH −9% / TTF +35% / JKM +51% over the longer
"week ending 24 April" window — the 5-session event window mechanically
reduces the JKM lead).

Verdict classification rule (set in advance in
`code/08_cross_commodity/estimate_real.py:verdict_label`):
`STRONG = β > 0 AND wild-cluster t > 2 AND R² > 0.7 in every
definition`. All three definitions clear every threshold.

---

## 2. Panel

| commodity | dataset_id | Δlog | s_consumption | s_seaborne | s_central |
|---|---|---:|---:|---:|---:|
| brent | brent_daily_fred | +0.1788 | 0.20 | 0.35 | 0.275 |
| wti | wti_daily_fred | +0.1573 | 0.05 | 0.10 | 0.075 |
| diesel | diesel_daily_fred | +0.2242 | 0.10 | 0.20 | 0.150 |
| henry_hub | henry_hub_daily_fred | +0.0007 | 0.00 | 0.00 | 0.000 |
| ttf_jun26 | ttf_jun26_daily_analysis | +0.4157 | 0.20 | 0.25 | 0.225 |
| jkm | jkm_daily_proxy | +0.3414 | 0.25 | 0.30 | 0.275 |
| cbot_wheat | cbot_wheat_daily_yfinance | −0.0166 | 0.00 | 0.00 | 0.000 |
| iron_ore | iron_ore_daily_proxy | +0.0139 | 0.00 | 0.00 | 0.000 |
| gold | gold_daily_comex | −0.0162 | 0.00 | 0.00 | 0.000 |

X_t = 3.4834 (event-window mean of `X_PortWatch_tanker` from
`data/processed/transit_collapse_intensity_daily.parquet`, READ-ONLY —
the same artifact the frozen daily LP-IV consumes; identity confirmed
in `PHASE3_PRELIMINARY.md` §12.1).

Window basis (the established standard): pre-anchor = last close ≤
2026-02-27; event mean = 2026-03-02 → 2026-03-06 (5 sessions).

Numerical reproducibility: `s_consumption` matches the preliminary
"PRIMARY" definition exactly (β=+0.4074); `s_seaborne` matches the
preliminary "ALTERNATIVE" definition exactly (β=+0.2719). The real
Phase 3 therefore extends the preliminary by adding (a) the
`s_central` midpoint definition, (b) proper small-J wild-cluster
bootstrap inference, (c) every share-row anchored to a Phase 0
provenance file or explicitly FLAGGED defensible-by-construction.

---

## 3. Share-definition sources (Phase 2 anchors)

| Commodity | s_consumption | s_seaborne | Anchor(s) |
|---|---:|---:|---|
| brent | 0.20 | 0.35 | IEA OMR 12-Mar-2026: "20% of refinery use outside ME" / "35% of global seaborne crude trade" |
| wti | 0.05 | 0.10 | EIA TIE id=67424 (Brent–WTI spread $4 → $25, Q1 2026) — FLAG: defensible-by-construction |
| diesel | 0.10 | 0.20 | IEA OMR: refined-product flows 3.3 mb/d via Hormuz — FLAG: defensible-by-construction |
| henry_hub | 0.00 | 0.00 | EIA TIE id=67604 (HH −9 % post-event) — by construction |
| ttf_jun26 | 0.20 | 0.25 | IFPRI 20 % LNG (consumption); Kiel PB 206 ≈25 % LNG (seaborne) |
| jkm | 0.25 | 0.30 | Kiel/IFPRI global LNG bracket + Qatar→Asia corridor concentration — FLAG: defensible-by-construction |
| cbot_wheat | 0.00 | 0.00 | Non-Hormuz routing — by construction |
| iron_ore | 0.00 | 0.00 | Australia/Brazil → Asia routing — by construction |
| gold | 0.00 | 0.00 | MS Insights / Gower 2026-05-05: gold post-Hormuz monetary-policy-driven, not Hormuz-flow-driven |

Source documents in `docs/verification/` (one provenance file per
bibkey, ≤15-word snippet rule per CLAUDE.md §15.5). The full
machine-readable table with citations is
`code/08_cross_commodity/outputs/exposure_shares_real.csv`.

---

## 4. Definition sensitivity

| definition | β | SE_wild | t_wild | 95 % CI (wild) | p_wild | R² | N |
|---|---:|---:|---:|---:|---:|---:|---:|
| s_consumption | +0.4074 | 0.0692 | +5.24 | [+0.282, +0.534] | 0.0000 | 0.806 | 9 |
| s_seaborne | +0.2719 | 0.0747 | +3.23 | [+0.147, +0.397] | 0.0375 | 0.706 | 9 |
| s_central | +0.3324 | 0.0745 | +3.97 | [+0.207, +0.459] | 0.0000 | 0.761 | 9 |

β-range across the three definitions: **[+0.272, +0.407]** —
entirely within the prompt's "reasonable" envelope of [+0.20, +0.50].
The point-estimate variation across definitions is mechanically driven
by the scaling of the share definitions (seaborne shares are larger,
giving a smaller β; central is the midpoint by construction).
Sign and significance are preserved in every definition.

---

## 5. Robustness — flagged-commodity LOO under each definition

The five commodities flagged "defensible-by-construction" in
`exposure_shares_real.py` (WTI, diesel, JKM, wheat, iron-ore, gold; six
of the nine) each contribute a single value that does not come from a
direct primary anchor for that commodity. The LOO swing checks whether
removing any single flagged commodity moves β by more than 20 %.

| definition × LOO drop | β_loo | Δβ % vs base | sign-flip? | exceeds 20 %? |
|---|---:|---:|:---:|:---:|
| consumption × WTI | +0.4178 | +2.6 % | no | no |
| consumption × diesel | +0.4046 | −0.7 % | no | no |
| consumption × JKM | +0.4374 | +7.4 % | no | no |
| consumption × wheat | +0.3940 | −3.3 % | no | no |
| consumption × iron-ore | +0.4057 | −0.4 % | no | no |
| consumption × gold | +0.3942 | −3.2 % | no | no |
| seaborne × WTI | +0.2748 | +1.1 % | no | no |
| seaborne × diesel | +0.2696 | −0.8 % | no | no |
| seaborne × JKM | +0.2561 | −5.8 % | no | no |
| seaborne × wheat | +0.2616 | −3.8 % | no | no |
| seaborne × iron-ore | +0.2706 | −0.5 % | no | no |
| seaborne × gold | +0.2617 | −3.7 % | no | no |
| central × WTI | +0.3378 | +1.6 % | no | no |
| central × diesel | +0.3286 | −1.1 % | no | no |
| central × JKM | +0.3280 | −1.3 % | no | no |
| central × wheat | +0.3213 | −3.3 % | no | no |
| central × iron-ore | +0.3318 | −0.2 % | no | no |
| central × gold | +0.3215 | −3.3 % | no | no |

Worst single-commodity influence: JKM drop under `s_consumption`
(Δβ = +7.4 %). 0 / 18 sign flips; 0 / 18 exceed the 20 % surface-and-stop
threshold. The real-Phase-3 headline is not carried by any single
flagged commodity under any definition.

---

## 6. Artifact list and lineage

All outputs under `code/08_cross_commodity/outputs/`. Each carries a
`.lineage.yaml` sidecar listing
`upstream_artifact_id:flagship_exposure_shares_real`,
`upstream_artifact_id:transit_collapse_intensity_daily` (the X_t artifact,
READ-ONLY), and the contributing commodity raw inputs.

- `table_real_cross_section.csv` — panel (§2)
- `exposure_shares_real.csv` — Phase 2 shares with citations (§3)
- `regression_real_s_consumption.txt`, `..._s_seaborne.txt`, `..._s_central.txt` — per-definition regression dumps
- `table_real_definition_sensitivity.csv` — side-by-side comparison (§4)
- `table_real_flagged_swing.csv` — flagged-LOO grid (§5)
- `gas_placebo_real.csv` — gas placebo three-way
- `fig_real_doseresponse_s_consumption.pdf`, `..._s_seaborne.pdf`, `..._s_central.pdf` — scatter figures, one per definition, rendered from committed data (per PI's actual-data mandate)
- `fig_real_gas_placebo.pdf` — gas-placebo bar chart, rendered from committed data

Producer: `code/08_cross_commodity/estimate_real.py` (this commit).
Bootstrap primitive: `code/07_readiness/wild_cluster.py` (additive
sibling, this commit). Preliminary script
`code/08_cross_commodity/estimate_preliminary.py` is untouched.

---

## 7. Surface-and-stop checks

| check | result |
|---|---|
| β sign-flip under any definition | PASS (β > 0 in all 3) |
| β outside [+0.20, +0.50] under any definition | PASS (β ∈ [+0.272, +0.407]) |
| flagged-commodity LOO swing > 20 % under any definition | PASS (max 7.4 %) |
| material divergence from preliminary | PASS (consumption / seaborne match preliminary primary / alternative exactly) |

No surface-and-stop fired.

---

## 8. Caveats inherited and unresolved

These are documented in `PHASE1_ACQUISITION.md` and do not constitute
surface-and-stop conditions for the present REAL Phase 3 estimate. They
are flagged for PI judgment on the final framing.

- **JKM ROLL-UNVERIFIED** (§9.4 PHASE1_ACQUISITION): no free
  fixed-month JKM contract series was obtainable from any of the
  probed public sources. The naive `JKM=F` continuous series is in
  use; ~3-5 pp naive-vs-roll-clean injection is plausible by analogy
  to the verified TTF case (where the naive +45.43 % over-stated the
  roll-clean +41.57 % by 3.86 pp). The LOO drop of JKM moves β by
  no more than 7.4 % under any definition — well below the
  surface-and-stop threshold.
- **Urea / ammonia / naphtha not in the panel.** The closing-session
  retries confirmed the agent-side acquisition set is locked at nine
  series. CME UFE / AMMF settlement pages remain Akamai-IP-blocked
  from this environment (PHASE1_ACQUISITION §2.1c1); EIA does not
  publish naphtha spot prices in v2 (§2.1c). Adding fertilizer or
  naphtha to the cross-section requires either (a) PI manual
  download of CME settlements, (b) paid Platts/Argus/ICE feed for
  naphtha, or (c) PI sign-off to leave the cross-section at nine
  series.

---

## 9. PI judgment items

1. **Headline-definition choice.** Three primary-sourced definitions
   all clear STRONG. Candidate paper-headline definitions:
   - `s_consumption` (β=+0.41) — anchored to IEA OMR
     "20 % of refinery use outside ME" + IFPRI 20 % LNG; the
     "consumption-share" framing is the most literal reading of "what
     fraction of priced consumption transits Hormuz."
   - `s_seaborne` (β=+0.27) — anchored to IEA OMR "35 % of global
     seaborne crude trade" + Kiel 25 % LNG; the "trade-share" framing
     captures the pricing channel (seaborne arbitrage).
   - `s_central` (β=+0.33) — simple midpoint; advantageous for
     reporting because it sits between the two literal definitions.

   **Recommendation: report all three side by side as the §4.1 table;
   adopt `s_consumption` as the body-text headline.** Consumption-share
   is the cleaner economic interpretation, and the larger β under
   consumption shares is mechanically driven (smaller s → larger β to
   match the same Δlog), not a discretionary choice.

2. **Full-panel dose-response vs gas-placebo-primary framing.**
   Both clear at STRONG: the cross-section is +0.27 to +0.41 (sign-
   consistent, CI excludes zero in all three); the gas placebo is +41.5
   pp (TTF−HH) and +34.1 pp (JKM−HH) — a single-pair test with
   geographic-corridor variation that is hard to attribute to anything
   other than Hormuz routing.

   **Recommendation: full-panel as the §4.1 headline; gas placebo as
   §4.2 within-commodity defence.** The reduced-form scatter is the
   visualisation that sells the paper; the gas placebo is the
   identification defence that anticipates the obvious referee
   challenge (could a global macro factor explain it? — answer: no,
   because Henry Hub is unchanged).

3. **JKM ROLL-UNVERIFIED footnote.** The naive series is in use; the
   LOO drop of JKM moves β by ≤7.4 %. **Recommendation: keep JKM in
   the cross-section with a roll-bias footnote citing PHASE1_ACQUISITION
   §9.4; do not block on the absence of a roll-clean JKM.**

4. **Fertilizer / naphtha framing.** The locked panel is nine series.
   **Recommendation: state explicitly in the §3 data section that the
   panel is fully petroleum + gas + three zero-exposure anchors
   (wheat, iron-ore, gold), and that fertilizer / naphtha are
   deferred to a future extension subject to access.** The paper does
   not need fertilizer to land STRONG.

---

## 10. Methodology references (for §3 of the paper)

- Borusyak, Hull, Jaravel (2022, *ReStud*) — shift-share identification
- Goldsmith-Pinkham, Sorkin, Swift (2020, *AER*) — Bartik IV
- Cameron, Gelbach, Miller (2008, *ReStat*) — wild-cluster bootstrap
- Webb (2014) — six-point wild bootstrap weights
- IEA OMR 12-Mar-2026 — `iea_omr_march_2026` (crude shares)
- Kiel Policy Brief 206 (Hinz, Mahlkow, Sogalla, Willmann, 2026) —
  `kiel_policy_brief_206_hormuz_2026` (LNG seaborne share)
- IFPRI Apr-2026 — `ifpri_hormuz_fertilizer_shares_2026` (LNG
  consumption share)
- EIA TIE id=67424 — `eia_brent_wti_q1_2026` (WTI anchoring)
- EIA TIE id=67604 — `eia_henry_hub_jkm_ttf_2026` (HH disconnection)
- MS Insights / Gower 2026-05-05 — `morgan_stanley_gower_gold_2026`
  (gold mechanism)
- PortWatch dataset (parent repo) — X_t source
