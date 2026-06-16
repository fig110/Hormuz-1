# Provenance — DGS2_daily.parquet

- **fetched_from**: FRED keyed JSON API (api.stlouisfed.org) — documented, auditable; not a scrape
- **series_id**: DGS2
- **series_title**: 2-Year Treasury Constant Maturity Rate
- **api_call**: https://api.stlouisfed.org/fred/series/observations?series_id=DGS2&api_key=***&file_type=json
- **fetch_date**: 2026-06-16
- **sha256**: `5652b71fd3f30fd24cc72b2021909fa3af1f42d3f89b0a67ada1bddfb3761cfa`
- **rows**: 12505, range 1976-06-01 .. 2026-06-12
- **kind**: data
- **role in gold_pivot**: E2 robustness: 2y Treasury (short-rate/policy proxy)
- **missing-value handling**: FRED "." markers dropped by the keyed parser; NEVER interpolated
- **note**: newly fetched this session from the FRED primary source. NOT copied from the parent repo.
