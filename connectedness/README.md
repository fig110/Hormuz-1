# Hormuz 2026 Connectedness Study — research compendium

Self-contained, provenance-verified compendium for a daily multi-asset
**connectedness study** (TVP-VAR / Diebold-Yilmaz) of the 28 February 2026 Strait
of Hormuz closure. The headline — *if the evidence supports it* — is that the
canonical safe havens (gold, JPY) failed during an energy-supply geopolitical
shock, with the network reconfiguration tracking physical chokepoint intensity
rather than generic geopolitical risk. **Whether that headline survives is an
unrun test (Gate 1).**

## Governance

- **`PROJECT_SPEC.md`** governs everything. Read it first. Its overriding rule:
  the agent runs hard BETWEEN gates and HALTS at gates for a human ruling.
- **`CLAUDE.md`** — the operating brief (short operational layer over the spec).
- Append-only logs: **`DATA_PROVENANCE.md`** (every series), **`ANALYSIS_LOG.md`**
  (every analysis), **`DECISIONS.md`** (human rulings + direction-of-truth fixes).

## The gates (PROJECT_SPEC §2)

1. **G1 — haven-flip** (load-bearing): does gold/JPY net-directional connectedness
   flip distinctly at the Hormuz window vs COVID / Russia-Ukraine / Israel-Hamas?
2. **G2 — chokepoint-overlay**: does connectedness track PortWatch Xt beyond a
   dated level shift / generic GPR?
3. **G3 — robustness-survival**: does the flip survive QVAR + frequency-domain
   (Baruník-Křehlík) + alternative compositions/windows?
4. **G4 — provenance-and-replication**: every number traces to a logged artifact;
   the package runs clean on a fresh environment.

## Layout

```
connectedness/
  PROJECT_SPEC.md  CLAUDE.md  README.md  REPLICATION.md
  DATA_PROVENANCE.md  ANALYSIS_LOG.md  DECISIONS.md   ← append-only logs
  data/
    _manifest.tsv                 ← machine-readable copy record
    raw/                          ← copied series (each + .provenance.md sidecar)
      gold_daily.parquet
      fx/                         ← 6 USD rates (FRED H.10)
      fred_real_rates/            ← DFII10/T10YIE/DFII5/T5YIE/DGS2
      commodities/                ← Brent/WTI/diesel/HenryHub/TTF/JKM/wheat
    processed/                    ← Xt transit-collapse intensity
  code/
    build_connectedness_compendium.py   ← one-time assembly tool (copy+hash-verify)
    reused/                       ← (Gate 1+) reused estimation code, copied + provenanced
    experiments/                  ← (Gate 1+) connectedness estimation + gate scripts
  results/                        ← (Gate 1+) committed estimation outputs
  paper/                          ← (post-gates) manuscript
```

## State (setup session, 2026-06-16)

- **DONE:** 20 reusable series copied from `gold_pivot/` and **hash-verified**
  (`sha256(copy)==sha256(source)==recorded`); the four governance docs and two
  append-only logs stood up; `PROJECT_SPEC.md` copied in so the compendium is
  self-governing.
- **NOT DONE (next = Gate 1):** no estimation run, no new series fetched. Gate 1
  fetches VIX, the Caldara-Iacoviello daily GPR, and **long-history** gold/FX/TTF
  (the reused FX start 2024 and do not cover the comparison episodes — see
  `DATA_PROVENANCE.md` §2), then runs the TVP-VAR haven-flip test and **HALTS**.

## No fabrication

Nothing entered from memory. Reused values are hash-traceable to a committed
source; new series are fetched live from a named primary source or the experiment
fails loud (`DATA_PROVENANCE.md` §4).
