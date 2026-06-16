# Provenance — DFII5_daily.parquet

- **fetched_from**: FRED keyed JSON API (api.stlouisfed.org) — documented, auditable; not a scrape
- **series_id**: DFII5
- **series_title**: 5-Year Treasury Inflation-Indexed Security, Constant Maturity (real yield)
- **api_call**: https://api.stlouisfed.org/fred/series/observations?series_id=DFII5&api_key=***&file_type=json
- **fetch_date**: 2026-06-16
- **sha256**: `834644ed12119a8bb4ae51780d8377cb8c86e1f741db9ebd9d950a24e28eccb4`
- **rows**: 5866, range 2003-01-02 .. 2026-06-12
- **kind**: data
- **role in gold_pivot**: E2 robustness: 5y TIPS real yield
- **missing-value handling**: FRED "." markers dropped by the keyed parser; NEVER interpolated
- **note**: newly fetched this session from the FRED primary source. NOT copied from the parent repo.
