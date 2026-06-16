# Provenance — T5YIE_daily.parquet

- **fetched_from**: FRED keyed JSON API (api.stlouisfed.org) — documented, auditable; not a scrape
- **series_id**: T5YIE
- **series_title**: 5-Year Breakeven Inflation Rate
- **api_call**: https://api.stlouisfed.org/fred/series/observations?series_id=T5YIE&api_key=***&file_type=json
- **fetch_date**: 2026-06-16
- **sha256**: `5c38bb756c8027146c57590457f51c98553f8de4942a590a983aea0d181138e4`
- **rows**: 5867, range 2003-01-02 .. 2026-06-15
- **kind**: data
- **role in gold_pivot**: E2 robustness: 5y breakeven
- **missing-value handling**: FRED "." markers dropped by the keyed parser; NEVER interpolated
- **note**: newly fetched this session from the FRED primary source. NOT copied from the parent repo.
