# Provenance — DFII10_daily.parquet

- **fetched_from**: FRED keyed JSON API (api.stlouisfed.org) — documented, auditable; not a scrape
- **series_id**: DFII10
- **series_title**: 10-Year Treasury Inflation-Indexed Security, Constant Maturity (real yield)
- **api_call**: https://api.stlouisfed.org/fred/series/observations?series_id=DFII10&api_key=***&file_type=json
- **fetch_date**: 2026-06-16
- **sha256**: `f031e7aacd619567277666b5d509950b2c2bb1b1ec06ea4346fe0ddfe00aeb0f`
- **rows**: 5866, range 2003-01-02 .. 2026-06-12
- **kind**: data
- **role in gold_pivot**: E2 real-rate channel (primary): 10y TIPS real yield
- **missing-value handling**: FRED "." markers dropped by the keyed parser; NEVER interpolated
- **note**: newly fetched this session from the FRED primary source. NOT copied from the parent repo.
