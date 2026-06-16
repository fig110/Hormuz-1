# Gold, Yen, and the 2026 Strait of Hormuz Closure — research compendium

This folder is the **self-contained, provenance-verified compendium** for the
paper *"Gold, Yen, and the 2026 Strait of Hormuz Closure"* — the twin
safe-haven failure (gold and the yen both fell during a top-percentile
geopolitical shock) explained by the **energy-supply** character of the
disruption. It is built to be published to GitHub such that anyone can reproduce
every experiment **from this folder alone**, without reaching into the rest of
the research repository.

## What's here

```
gold_pivot/
  README.md                     ← this file
  REPLICATION.md                ← end-to-end: install, fetch, run, reproduce
  requirements.txt              ← Python environment
  paper/
    Gold_Yen_Hormuz_reframed_paper.md   ← the reframed manuscript
    Experimental_blueprint.md           ← the experiment plan (E0–E10)
    figures/                            ← the four reused paper figures (PDF)
  data/
    PROVENANCE.md               ← every series → origin → hash → reused-vs-new
    _manifest.tsv               ← machine-readable copy manifest (dest·source·sha256)
    raw/commodities/            ← 9-commodity daily panel (parquet + sidecars)
    raw/fx/                     ← 6 USD exchange rates (parquet + sidecars)
    raw/term_structure/         ← Brent/WTI/TTF futures-curve series
    processed/                  ← Xₜ transit-collapse intensity
    provenance_sources/         ← cited institutional-source records
  code/
    reused/                     ← estimation/plotting code, byte-identical to the
                                  frozen originals (each with a .provenance.md)
    experiments/                ← NEW experiments E1–E7 (runnable scaffolds)
  results/
    reused/                     ← the Tier-0 result tables the paper reuses
```

## The reproducibility claim, stated honestly

There are **two tiers** of evidence, marked everywhere:

- **DONE-AND-REUSED (Tier 0, E0.1–E0.6 + the relegated structural overlay E10).**
  These results already exist. Their inputs, code, and outputs are copied in here
  and **hash-verified** against the committed source (`data/_manifest.tsv`). They
  reproduce **offline** from this folder: re-run the `code/reused/` scripts on the
  copied `data/` and you regenerate `results/reused/`. The headline numbers —
  β = +0.41 / R² = 0.81, the gas placebo, gold −1.6%/−11.1%, the FX moves, Xₜ —
  all trace to a copied artifact (see `data/PROVENANCE.md` §A.5).

- **NEW-AND-PENDING-EXECUTION (E1, E2, E3, E4, E6, E7).** These are **scaffolded,
  runnable, and unrun**. Each fetches its external series from a named primary
  source at run time and **fails loud** (never substitutes a value) if the source
  is unreachable. They were *not* executed in the assembly session because that
  environment's network egress is restricted; they are deferred to a
  network-enabled machine. **E2 (gold real-rate decomposition) is the gate**: per
  the blueprint, run it first — its outcome decides whether the safe-haven framing
  holds or the paper pivots to an energy-economics framing.

## No fabrication

No data value in this folder was invented, interpolated, or substituted. Reused
values are byte-traceable to committed sources; new series are fetched live or the
experiment refuses to run. See `data/PROVENANCE.md` §C.

## How to reproduce

See **`REPLICATION.md`**. In short: `pip install -r requirements.txt`, re-run the
Tier-0 scripts offline to confirm the reused numbers, then run E1–E7 on a
network-enabled machine (E2 first).

## Provenance of this compendium

Assembled by `code/scripts/build_gold_pivot_compendium.py` (in the parent repo),
which copied every reused artifact verbatim and asserted
`sha256(source) == sha256(copy)`. No frozen original was edited, moved, or deleted.
