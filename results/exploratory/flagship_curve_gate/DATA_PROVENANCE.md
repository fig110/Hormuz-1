# DATA_PROVENANCE — flagship curve-structure gate (append-only)

All inputs are REUSED committed artifacts from the flagship replication package,
hash-verified at read time. No new fetch this session; no proprietary data.

| series_id | human_name | primary_source (ticker) | committed_artifact | sha256 | coverage | reused/new |
|---|---|---|---|---|---|---|
| brent_term_structure_daily | Brent M1/M3/M6 daily closes + spreads | Yahoo `BZ=F` (M1), `BZN26.NYM` (M3), `BZX26.NYM` (M6) | papers/flagship/replication/data/raw/brent_term_structure_daily.parquet | `2a8c673bae3245da5d8ace4c6cadbc4244a3bcbbb55d1d8634f9629d6674bbb8` | 2025-12-01..2026-05-01 | reused |
| wti_term_structure_daily | WTI M1/M3 daily closes + spread | Yahoo `CL=F` (M1), `CLN26.NYM` (M3) | papers/flagship/replication/data/raw/wti_term_structure_daily.parquet | `892f1e396268942a60995d82f527184d86052c0705e46d22a689717a1efa39a9` | 2025-12-02..2026-05-04 | reused |
| ttf_term_structure_daily | TTF M3/M4 daily closes + spread | Yahoo `TTFM26.NYM` (M3), `TTFN26.NYM` (M4) | papers/flagship/replication/data/raw/ttf_term_structure_daily.parquet | `012b75a8e61012022e9c75cbd6266ffd2f02f200c50e8fa0c16735a7a6338a52` | 2025-12-02..2026-05-04 | reused |

## Contracts held vs needed (fail-loud record)

- **Brent:** M1 + M3 + M6 held → full prompt-vs-deferred test available.
- **WTI:** M1 + M3 held → prompt-vs-deferred test available (Cushing-premium confound
  on magnitude, per the paper).
- **TTF:** only M3 + M4 held — **NO front/M1 contract**. Prompt-vs-deferred test is
  DEGENERATE for TTF and is reported as not-testable, NOT substituted or fabricated.
  A TTF M1 series is the missing input; not fetched this session.
- **Longer-deferred (M12+) / physical series (Dated Brent, EFP, OSP, freight):** not
  held, not fetched, not fabricated. Out of scope (no institutional access).

Yahoo vendor feeds are gratis-not-libre; the committed parquets are the citable
artifacts. Primary source wins on any mismatch (none found: the computed Brent
M1−M3 pre/peak/release spreads +0.870/+10.010/+5.270 match the numbers already in
the paper exactly).
