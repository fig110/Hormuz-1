> **RESOLVED 2026-06-16.** A `FRED_API_KEY` was provisioned; the keyed FRED JSON
> API route fetched all five series and **E2 has now run end-to-end on real data**.
> Verdict: **DISCONFIRM** → see `results/E2_VERDICT.md` and
> `results/E2_real_rate_decomposition.json`. The block below is retained as the
> historical record of the blocked boundary and how it was cleared.

---

# E2 — FETCH BLOCKED (surface-and-stop) — **NOT a result, NOT a verdict**

**Date:** 2026-06-16 · **Experiment:** E2 (gold real-rate decomposition, the deciding gate)
**Outcome:** E2 did **not** run. Its required FRED real-rate series are unreachable in
this environment. **No CONFIRM/DISCONFIRM verdict was produced and none must be
inferred.** No value was fabricated, interpolated, sampled, or substituted (CLAUDE.md §2b).

This file exists so the blocked boundary is documented and actionable — it is a status
record, not an estimate.

## What is needed but unreachable

E2 regresses Δlog(gold) on Δ(10y TIPS real yield) and Δ(10y breakeven), then attributes
the event-window gold move. The real-rate series are **FRED-exclusive** Treasury/FRB
constructions with **no Yahoo/Stooq substitute**:

| FRED id | Series | Primary source |
|---|---|---|
| DFII10 | 10y TIPS real yield | https://fred.stlouisfed.org/series/DFII10 |
| T10YIE | 10y breakeven inflation | https://fred.stlouisfed.org/series/T10YIE |
| DFII5  | 5y TIPS real yield (robustness) | https://fred.stlouisfed.org/series/DFII5 |
| T5YIE  | 5y breakeven (robustness) | https://fred.stlouisfed.org/series/T5YIE |
| DGS2   | 2y Treasury CMT (robustness) | https://fred.stlouisfed.org/series/DGS2 |

Gold (the other input) is **ready**: committed local copy
`data/raw/commodities/gold_daily.parquet` (sha256 `99af164706398fae8b91f70ade17033fc9ef851146e0862cd45b88f24d27ff71`,
1103 rows, 2022-01-03 → 2026-05-22 — covers the window).

## Why it is blocked (empirical probe, 2026-06-16)

Two independent blockers; either alone is sufficient:

1. **`FRED_API_KEY` is absent.** Not in the environment, not in `../.env` (which holds
   only `EIA_API_KEY`), not in home/repo config. The keyed FRED host
   **`api.stlouisfed.org` IS reachable** (the `fredapi` client reached it and returned
   *"Bad Request. The value for variable api_key is not registered"*) — so a valid key
   would unblock the keyed route, but there is none.
2. **The keyless public CSV endpoint is network-filtered.** TCP connects to
   `fred.stlouisfed.org:443` succeed, but the HTTPS **read** on
   `graph/fredgraph.csv?id=...` hangs/times out on every retry (30s, 60s, alt host/UA).

Reachability map: `api.stlouisfed.org` HTTP-responsive (auth-gated) · Yahoo Finance
`query1.finance.yahoo.com` 200 OK · `fred.stlouisfed.org` graph CSV read-hang ·
PyPI TCP-OK (SSL flaky). Yahoo carries **no** TIPS/breakeven series.

## What unblocks E2 (either is sufficient)

- **Provision a free `FRED_API_KEY`** (https://fred.stlouisfed.org/docs/api/api_key.html)
  in the environment. The fetch layer (`code/experiments/common.py`) was equipped this
  session to route through the reachable keyed JSON API automatically when the key is
  present. With the key set, `python3 code/experiments/E2_gold_real_rate_decomposition.py`
  runs E2 end-to-end on real data — no other change needed.
- **OR** open egress to `fred.stlouisfed.org`'s graph CSV endpoint.

## State left ready for the next run

- `common.fetch_fred` now prefers the keyed API (`api.stlouisfed.org`, reachable) when
  `FRED_API_KEY` is set; else tries the keyless CSV and **fails loud naming both
  blockers**. Keyed JSON parser drops FRED's `.` missing-marker (never fabricates).
  Verified: keyed-parse unit test passes; no-key path fails loud; E2 fails loud with
  exit 1 (no crash, no substitution).
- Tooling: `yfinance` present; `fredapi` installable (used only to confirm the keyed host
  is auth-gated, not as a hard dependency — the fetch layer uses documented urllib calls).

**Honesty bound carried forward:** even once E2 runs, the decomposition shows the
*gold→real-rate* accounting only. The *energy→real-rate* link is a separate inference the
single event cannot prove and must not be implied by E2's output.
