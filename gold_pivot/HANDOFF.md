# HANDOFF — executing "Gold, Yen, and the 2026 Strait of Hormuz Closure"

For the fresh agent whose working root is `gold_pivot/`. This is a lean,
pointer-based handoff: it does **not** re-transcribe what the compendium already
documents — it points you to those files and tells you what to do next. Read
`CLAUDE.md` (same folder) first; it is your standing operating brief.

> **Location note.** The handoff skill defaults to a `mktemp` path. This file is
> deliberately saved inside the compendium so it travels with the self-contained
> folder to GitHub. It is documentation, not a scratch note.

## 1. What this folder is

`gold_pivot/` is the **self-contained, provenance-verified compendium** and the
**single source of truth** for the new paper. Everything needed to reproduce the
reused results and to run the new experiments is here. The **parent repository is
a read-only archive/reference only** — never edit anything outside `gold_pivot/`.

- What's here and how it's laid out → `README.md`
- Every series → origin → hash, reused-vs-new → `data/PROVENANCE.md` (+ `data/_manifest.tsv`)
- Reproduce steps (offline Tier-0, then E1–E7) → `REPLICATION.md`

## 2. The paper's thesis (two sentences)

Gold and the yen — the two assets most identified with flight-to-safety — both
*fell* during the top-percentile 2026 Strait of Hormuz closure. The paper traces
this twin safe-haven failure to the **energy-supply** character of the shock:
energy→real-rates suppresses gold, and a net-oil-import terms-of-trade channel
depreciates importer currencies.

- Full draft → `paper/Gold_Yen_Hormuz_reframed_paper.md`
- Experiment plan (E0–E10, tiers, timeline, honesty guardrails) → `paper/Experimental_blueprint.md`

(The paper's pre-pivot history is deliberately left behind. If you ever need that
lineage for traceability, it lives in the parent repo only — do not import it into
the new narrative.)

## 3. State of play

- **DONE-AND-REUSED (Tier 0: E0.1–E0.6, E10).** Inputs, code, and outputs copied
  in and **hash-verified** against the committed source. Reproduce offline. The
  headline numbers (β=+0.41/R²=0.81; gas placebo; gold −1.6%/−11.1%; FX moves;
  Xₜ=3.48; term-structure) each trace to a copied artifact → `data/PROVENANCE.md` §A.5.
- **NEW-AND-PENDING-EXECUTION (E1, E2, E3, E4, E6, E7).** Scaffolded, parse-clean,
  `--dry-run`-clean, **not executed** → `code/experiments/`. Each declares its
  external series and **fails loud** (no substitution) if the source is blocked.

## 4. What you do next (in order)

1. **Run E2 first — it is the gate.** `code/experiments/E2_gold_real_rate_decomposition.py`.
   The safe-haven framing is valid **only if E2 confirms the real-rate channel
   carries the bulk of the gold move**. If E2 disconfirms, the blueprint's
   pre-committed fallback is the **energy-economics "anatomy of an energy-supply
   shock"** framing (energy venue). **Do not lock the manuscript framing before
   E2 returns.** Decision rule → `paper/Experimental_blueprint.md` (E2).
2. **Then E1 + E3** (GPR severity; prior-episode benchmarking), **E4** (risk-off
   confirmation), **E7** (window robustness — runs offline), **E6** (six-currency,
   needs the cited input below).
3. **Then build the reframed manuscript** from `paper/Gold_Yen_Hormuz_reframed_paper.md`,
   wiring in each experiment's returned result and the reused Tier-0 exhibits.

## 5. THE ENVIRONMENT CONSTRAINT (critical)

E1 (GPR), E2 (FRED TIPS/breakeven), E3 (comparison-episode FRED series), and E4
(VIX/equities) **require network access to FRED / data vendors**. A restricted
sandbox **cannot reach them** (egress is package-managers only; FRED returns 403).
**These run on a NETWORK-ENABLED environment only.**

When a fetch is blocked, the scaffolds raise `common.DataUnavailable` naming the
exact series and source — that is the **correct** behaviour. **Never fabricate,
interpolate, sample, or substitute a series to get past a blocked fetch.** Fail
loud and surface what needs fetching where. E7 and the Tier-0 recasts run
**offline** on compendium data.

## 6. Open PI items carried forward

- **E6 input:** populate `code/experiments/inputs/net_oil_import_intensity.csv`
  with **cited** public IEA/EIA net-oil-import figures (CAD negative = exporter).
  E6 refuses to run until filled.
- **Duplicate PI docs:** the two planning docs exist at both `gold_pivot/` root
  and `paper/`. Decide on one home (PI judgment).
- **Who runs E2:** it needs network — confirm whether the PI runs it or a
  network-enabled agent does. The pivot's framing hinges on its result.

## 7. Suggested skills for the next session

- **`provenance`** (project skill) — scaffold a `docs/verification/<bibkey>.md`
  for any new citation (e.g. Caldara-Iacoviello, Baur-Smales, Andreani-Tedeschi);
  keeps the provenance discipline intact as the related-work section grows.
- **`research-matrix`** / **`research-matrix-enrichment`** — build the literature
  matrix for §2 (safe-haven, gold-real-rate, safe-haven-currency strands).
- **`deep-research`** — fact-check the comparison-episode framing (E3) and the
  literature claims, with cited sources.
- **`verify`** (project skill) — run the verifier on staged diffs / new files.
- Manuscript build: **no dedicated latex/docx skill is in the available set** —
  use direct LaTeX tooling (the parent repo's `papers/flagship/latex/` is the
  precedent for the article-class + booktabs + natbib workflow). Confirm the
  available skill list at session start before assuming a document skill exists.
