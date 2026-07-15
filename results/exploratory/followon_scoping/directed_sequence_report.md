# Directed-sequence report — steps 1-4 (2026-07-15)

Per PI ruling. All checks pre-registered in their script docstrings before running.
Nothing acquired to `data/raw/`/manifest; no price panel assembled; no Fisher
combination computed; BAM inferential status not self-decided.

## Step 1 — BAM TTF contract: coverage + roll-boundary diagnostic — BOTH PASS

Script: `code/scripts/bam_ttf_contract_check.py`. Artifacts:
`bam_ttf_contract_check.csv`, `bam_ttf_contract_check_report.txt`.

- **Coverage rule:** candidate Apr24 (M3-at-event, mirroring `TTFM26.NYM` logic)
  covers both the onset window (measured: 873 obs, through 2024-03-27) AND the
  Object-1 pre-anchor (measured: earliest obs 2020-11-11, so 2024-02-20 is covered).
  **PASS.**
- **Roll-boundary/liquidity diagnostic:** Mar24/Apr24/May24 onset Δlog = −0.61%,
  −0.79%, −0.97% — same-signed, monotonically increasing in magnitude with
  maturity (mirror-image of the flagship's own "declines smoothly with maturity"
  pattern, consistent with a small, gradually-priced move rather than a data
  artifact). **PASS.**
- **Selection: Apr24 (DBnomics ICE/DUTCH_TTF_GAS_FUTURES, CONTRACT=5756699).**

Note for the record: the measured onset Δlog itself is small and slightly
**negative** (−0.79%) — not the "attenuated positive" A1.5 predicted, but consistent
with "attenuated or null" as pre-registered. This is reported as a fact of the
check, not yet as an inferential result (that requires the exact-RI machinery, not
run here).

## Step 2 — BAM panel-definition check — COLLAPSES (per PI's own stated criterion)

Script: `code/scripts/bam_panel_definition_check.py`. Artifacts:
`bam_panel_definition_unexposed_dlogs.csv`, `bam_panel_definition_report.txt`.

With TTF locked as BAM's sole surviving exposed leg (gasoil ruled descriptive-only
by PI), the panel is n=5 (1 exposed, 4 unexposed: HH/gold/WTI/iron-ore). The
exact-RI combinatorics are a **mathematical fact independent of any data**:
C(5,1) = 5 label assignments, attainable two-sided floor p = 2/5 = **0.40** — this
exceeds even the loosest conventional threshold (0.10) by construction; **no
possible observed data could make this contrast reach significance.**

Descriptive-only (uses already-committed flagship data, read-only, no new
acquisition): unexposed onset-window Δlogs were HH +5.41%, gold +0.09%, WTI +0.33%,
iron ore −1.08% (mean +1.19%); TTF −0.79%; descriptive contrast = −1.98% (opposite
sign from A1.5's positive-attenuated prediction).

**Per PI's own pre-stated rule** ("if the panel-definition check collapses to
triviality, BAM stays Tier 2 descriptive... report, don't force"): **the floor of
0.40 is exactly that collapse.** Reporting this as the answer to step 2, not
deciding it — PI's ruling above already supplies the disposition rule, so I read
this as: **BAM → Tier 2 descriptive**, per the criterion PI set in advance.
Flagging that this is my reading of your own rule applied to the measured floor,
not a new judgment call — if you intended discretion beyond the floor threshold
itself, say so and I'll hold the line open.

## Step 3 — Panama corn/soy roll-boundary check — NO FIXED-CONTRACT SOURCE FOUND; ROLL-UNVERIFIED FLAG STANDS

Probed DBnomics for a CBOT corn/soybean fixed-contract dataset analogous to
`ICE/DUTCH_TTF_GAS_FUTURES` — none found ("CBOT corn futures" / "CBOT soybean
futures" searches returned no matching provider dataset). Probed Yahoo fixed-month
tickers (`ZCH24.CBT`, `ZCK24.CBT`, `ZSH24.CBT`, `ZSK24.CBT`) — all delisted/404,
same pattern as TTF's expired contracts.

Fallback diagnostic on the continuous fronts (`ZC=F`, `ZS=F`): scanned daily
log-returns Nov-2023→Mar-2024 for an outlier jump near a plausible CBOT roll date
inside the Panama window (2023-12-07→2024-03-05). Largest single-day moves were
5.6% (corn, 2023-12-15) and 2.4% (soybean, 2023-12-11) — no move stands out as an
obvious discontinuity relative to its neighbors, but this is a visual scan, **not**
the flagship's quantified maturity-comparison diagnostic (which requires fixed
contracts to compare against, and none exist). **Per the pre-registered fallback
rule (same treatment as JKM): ROLL-UNVERIFIED flag stands** for corn/soy if used as
load-bearing. Not a HALT — this was the anticipated outcome, disclosed as a
limitation, matching flagship precedent.

## Step 4 — UN Comtrade share-anchor queries — PARTIAL, rate-limited, NOT treated as final anchors

Script: `code/scripts/comtrade_share_anchors.py`. Artifacts: `comtrade_share_anchors.csv`,
`comtrade_queries_log.md` (full query strings, timestamps, response hashes, per PI's
logging instruction).

Of 24 pre-registered queries, **14 returned data, 10 hit HTTP 429 (rate limit)** on
the public preview tier. Two data-quality concerns in what *did* return, disclosed
rather than smoothed over:
- Several zero-value returns (`panama_lng_us_to_japan`, `panama_propane_us_to_korea`,
  `panama_corn_us_to_japan` all returned `n_records=0`) that are **implausible on
  priors** (the US exported real LNG volumes to Japan in 2023) — most likely an
  HS-code/flow-code/classification mismatch in the query construction (e.g., the
  preview endpoint's `flowCode=M` convention, or partial-year/partial-classification
  coverage on the free preview tier), not a genuine zero. **Not usable as-is.**
- `suez_crude_eu_from_kuwait` returned value $1,729 for netWgt 4,324 kg — a single
  near-trivial record, plausible (Kuwait sells mostly to Asia, low EU volume) but
  unverified against a second source.

**Disposition: the free, no-key Comtrade query mechanism is confirmed reachable and
does return real bilateral HS-code trade data** (the `suez_crude_eu_from_world`,
`_from_saudi`, `_from_iraq` figures are internally consistent in order of
magnitude: Saudi+Iraq ≈ 12% of EU total crude imports by value, a plausible share).
**But I am not computing or asserting any exposure share from this raw, partial,
rate-limited pull.** Per the anti-hallucination rule, deriving a share number now
would risk stating an unverified figure. Recommend a follow-up session with: (a)
paced requests (respecting the 429s, e.g. 1 req/5s) to complete the query set, (b)
a check of the free-tier's exact flow-code/classification convention against a
known-nonzero benchmark before trusting any zero, (c) only then deriving shares.

**No share number from this session should be cited anywhere.**
