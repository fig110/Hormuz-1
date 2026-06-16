# Provenance — T10YIE_daily.parquet

- **fetched_from**: FRED keyed JSON API (api.stlouisfed.org) — documented, auditable; not a scrape
- **series_id**: T10YIE
- **series_title**: 10-Year Breakeven Inflation Rate
- **api_call**: https://api.stlouisfed.org/fred/series/observations?series_id=T10YIE&api_key=***&file_type=json
- **fetch_date**: 2026-06-16
- **sha256**: `cb7fba31e67bd5135f746a940c95e3490fa234de429293f6fb8ae65c3d7c7182`
- **rows**: 5867, range 2003-01-02 .. 2026-06-15
- **kind**: data
- **role in gold_pivot**: E2 inflation-expectations channel (primary): 10y breakeven
- **missing-value handling**: FRED "." markers dropped by the keyed parser; NEVER interpolated
- **note**: newly fetched this session from the FRED primary source. NOT copied from the parent repo.
