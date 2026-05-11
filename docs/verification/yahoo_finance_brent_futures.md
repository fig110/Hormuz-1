# Provenance: Yahoo Finance Brent Crude Futures (via yfinance)

- **bibkey**: `yahoo_finance_brent_futures`
- **citation**: Yahoo Finance (2026). "Brent Crude Oil Futures — BZ=F and dated-contract symbols." Accessed via `yfinance` Python library, 2026-05-11.
- **url**: https://finance.yahoo.com/quote/BZ%3DF/
- **fetch_date**: 2026-05-11
- **snippet**: "Brent Crude Oil Last Day Financial Futures"
- **cited_by**: papers/paper1/latex/sections/results.tex (Item 5 descriptive paragraph on Brent term-structure direction around the 2026-02-28 event); papers/paper1/latex/sections/appendix_data.tex (Appendix A §A.6 license caveat extended to cover Brent futures symbols)

The cited Yahoo Finance Brent quote page is the canonical landing page for the continuous front-month Brent contract `BZ=F` and serves as the access point for the dated-contract symbols (`BZN26.NYM` for July 2026 delivery, `BZX26.NYM` for November 2026 delivery) used in `code/01_acquire/fetch_brent_term_structure.py`. The underlying contract data originates with ICE (Brent futures are listed on the Intercontinental Exchange); Yahoo Finance redistributes the publicly-displayed daily closes via its quote and chart APIs, which the `yfinance` Python library wraps. License: gratis-not-libre — free for end-user research access but not redistributable in the paper's replication package; replicators must re-fetch from Yahoo Finance themselves under their terms of use. This is the same licensing posture as the STOXX 600 acquisition documented in Appendix A §A.6.
