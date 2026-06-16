# Replication guide — gold_pivot

End-to-end instructions to reproduce every number and figure in *"Gold, Yen, and
the 2026 Strait of Hormuz Closure"* from this folder alone.

## 0. Environment

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
Python ≥ 3.10. The reused Tier-0 results were last reproduced byte-identically on
numpy 2.4.x / pandas 3.0.x (and on a fresh venv at numpy 2.4.6 / pandas 3.0.3); a
project-wide seed `20260501` governs the one bootstrap step.

## 1. Tier 0 — reused results (reproduce OFFLINE; no external data needed)

All inputs are already in `data/`. From `gold_pivot/`:

```bash
# cross-commodity regression + gas placebo (β=+0.4074, R²=0.806; HH/TTF/JKM)
python3 code/reused/estimate_real.py --estimate-only   # writes the result CSVs
python3 code/reused/estimate_real.py --plot-only       # writes the figures

# term-structure event study (Brent/WTI/TTF backwardation; IEA-release reversal)
python3 code/reused/estimate_phase4_term_structure.py --estimate-only
python3 code/reused/estimate_phase4_term_structure.py --plot-only

# FX event-window moves (yen −0.9%, euro −1.7%, CAD +0.2%)
python3 code/reused/compute_fx_placebo.py
python3 code/reused/plot_fx_placebo.py

# relegated structural overlay (robustness appendix only)
python3 code/reused/model.py --estimate-only
python3 code/reused/model_part2.py --estimate-only
```

> Path note: `code/reused/` scripts were copied verbatim from the parent repo and
> reference repo-relative input paths. To reproduce strictly inside `gold_pivot/`,
> either run them with the repo layout mirrored (the copied `data/` mirrors the
> parent's `data/` tree) or set the input paths to this folder's `data/`. The
> copied results in `results/reused/` are the authoritative reference to diff
> against; each carries its SHA-256 in `data/_manifest.tsv`.

Confirm reproduction by re-hashing against `data/_manifest.tsv`:
```bash
# example: the headline sensitivity table must match its recorded sha256
sha256sum results/reused/table_real_definition_sensitivity.csv
```

## 2. New experiments — run on a NETWORK-ENABLED machine

Each script declares its external series and **fails loud** if the source is
unreachable (it never substitutes a value). Dry-run any of them to see exactly
what it needs:
```bash
python3 code/experiments/E2_gold_real_rate_decomposition.py --dry-run
```

**Run E2 first — it is the gate.**

| Order | Script | External data (primary source) | Produces |
|---|---|---|---|
| 1 | `E2_gold_real_rate_decomposition.py` | FRED DFII10, T10YIE (+DFII5/T5YIE/DGS2); gold reused locally | real-rate share of the gold move; **decides the framing** |
| 2 | `E1_gpr_severity.py` | Caldara-Iacoviello daily GPR (GPRD) | closure percentile in GPR history + figure |
| 2 | `E3_prior_episode_benchmark.py` | FRED long-history gold, DEXJPUS, DEXUSEU, DEXCAUS | 2008/2020/2022 vs Hormuz comparison table |
| 3 | `E4_vix_equity_riskoff.py` | FRED SP500, VIXCLS | risk-off confirmation (equities ↓, VIX ↑) |
| 4 | `E7_window_robustness.py` | **none — reused local FX+gold** (runs offline) | 1/3/5/10-day + placebo-window table |
| 5 | `E6_six_currency_dose_response.py` | reused 6 FX + **user-supplied cited** net-oil-import intensities | J=6 dose-response (suggestive) |

### E2 — the decision rule
If the real-rate term explains the **bulk** of the event-window gold decline →
the energy→real-rates safe-haven framing is supported. If **not** → pivot the
framing to the agnostic "anatomy of an energy-supply shock" and target an
energy-economics venue. *Do not lock the safe-haven framing before E2 returns.*

### E6 — the one user-supplied input
E6 writes `code/experiments/inputs/net_oil_import_intensity.csv` as an **empty
template** on first run. Populate it with **cited** public IEA/EIA net-oil-import
figures for JPY/EUR/CAD/GBP/CHF/AUD (CAD is a net exporter → negative). E6 refuses
to run until it is filled — it does not guess these values.

## 3. What each experiment buys (from the blueprint)

- **E1** — makes "safe havens should have rallied" credible (top-percentile event).
- **E2** — proves the gold channel (decisive).
- **E3** — proves the failure is anomalous, not normal.
- **E4** — proves it was a genuine risk-off backdrop.
- **E6** — generalizes the yen terms-of-trade channel across importers.
- **E7** — proves the result is not a window artifact.
- (E5/E8/E9 are blueprint Tier 2–3 depth items, not scaffolded here; E10 is the
  relegated structural overlay, reused under `results/reused/`.)

## 4. Status legend

- **DONE-AND-REUSED:** E0.1–E0.6, E10 — copied + hash-verified, reproduce offline.
- **NEW-AND-PENDING-EXECUTION:** E1, E2, E3, E4, E6, E7 — scaffolded, runnable,
  awaiting a network-enabled run. E7 runs offline (reused inputs) but was not
  executed in the assembly session.
