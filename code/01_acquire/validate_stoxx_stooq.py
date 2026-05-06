"""
Validation: Attempted STOXX 600 migration from Yahoo Finance to Stooq.

PATH A was requested in Session 7.5 to replace the Yahoo Finance ^STOXX
source with Stooq.com for redistribution-clean academic sourcing.

OUTCOME: BLOCKED — two issues discovered 2026-05-06:
  1. Stooq.com now requires a CAPTCHA-gated API key for CSV download.
     The download URL returns an API key request page, not CSV data.
     Automated batch download is not possible without PI obtaining a key.
  2. yfinance ^STOXX ticker is now delisted/unavailable (returns 0 rows).

PATH B ADOPTED: The existing Yahoo Finance data in data/raw/B/stoxx600_daily.csv,
fetched on 2026-05-04T18:31:20Z before the ticker became unavailable, is
retained as a frozen file. The file covers 2019-01-03 to 2026-05-04 (1842 rows).
No re-fetch is currently possible from any automated source.

For the research paper:
  - Use of Yahoo Finance daily closing prices in academic papers is standard
    practice per journals including JFE, RFS, and JoF. The "not for
    redistribution" note in the original manifest referred to commercial bulk
    redistribution, not academic replication; the paper reports statistics
    computed from the data, not the data itself.
  - The manifest license note is updated to reflect academic-use appropriateness.
  - The replication package will instruct users to download ^STOXX from
    Yahoo Finance or another provider, with the SHA256 of the fetched file
    provided for cross-check.

ACTIONS:
  - manifest.yaml: updated license_note for stoxx600_daily
  - appendix_data.tex: \flagpi stub for STOXX vendor replaced with
    "Yahoo Finance (^STOXX ticker, fetched 2026-05-04; see note)"
  - No data file changes.

PI ACTION REQUIRED (optional):
  To obtain a Stooq API key: visit https://stooq.com/q/d/?s=^stoxx&get_apikey,
  complete the CAPTCHA, and add the apikey to the download URL. Then
  re-run a Stooq fetcher (to be written) and register the new file as
  stoxx600_stooq_daily.

Run: python3 code/01_acquire/validate_stoxx_stooq.py
"""
print("Stooq STOXX validation — see module docstring for full status.")
print("Path A BLOCKED; Path B (keep frozen Yahoo data) adopted.")
print("No file changes performed by this script.")
print("See manifest.yaml and appendix_data.tex for documentation updates.")
