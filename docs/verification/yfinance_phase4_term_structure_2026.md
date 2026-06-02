# Provenance: Yahoo Finance — WTI + TTF term-structure (Phase 4)

- **bibkey**: `yfinance_phase4_term_structure_2026`
- **citation**: Yahoo Finance (NYMEX-listed contract historical daily closes), 2026.
- **url (WTI)**: https://finance.yahoo.com/quote/CL=F (front), https://finance.yahoo.com/quote/CLN26.NYM (Jul-2026)
- **url (TTF)**: https://finance.yahoo.com/quote/TTFM26.NYM (Jun-2026), https://finance.yahoo.com/quote/TTFN26.NYM (Jul-2026)
- **fetch_date**: 2026-06-02
- **snippet**: "NYMEX-listed contract daily closing prices via yfinance period query"
- **cited_by**: papers/flagship/PHASE4_TERM_STRUCTURE.md (Phase 4 Alquist-Kilian backwardation test)

Acquired via `code/01_acquire/fetch_phase4_term_structure.py`. Used the
`yfinance.download(..., period="6mo")` form because the
`start=/end=` parameter form was returning empty payloads for CL=F /
CLN26.NYM on the fetch date (Yahoo API intermittent behavior; the period
form succeeded on the same tickers at the same fetch time, so the
data are equivalent — the issue is purely with Yahoo's start-date
query path).

Window: 2025-12-02 → 2026-05-04, daily NYMEX trading sessions.

WTI:
- Front leg: CL=F (continuous front-month CME WTI).
- Deferred leg: CLN26.NYM (Jul-2026 fixed contract). At the
  2026-02-28 event date this contract sits ≈ M3 (April-2026 expiry was
  M1, May-2026 was M2, Jun-2026 was M3 at the start of the month;
  Jul-2026 sits in the M3-M4 band across the event window).

TTF:
- Front leg: TTFM26.NYM (Jun-2026; the existing flagship roll-clean
  ICE TTF analysis primitive; sits as M3 at event date per
  PHASE1_ACQUISITION §9.3).
- Deferred leg: TTFN26.NYM (Jul-2026; new).

Both spreads are sign-convention "front − deferred" so a positive
spread = backwardation, negative = contango. License posture is
identical to the existing yfinance commodities acquisitions
(gratis-not-libre; underlying NYMEX/ICE settlements are publicly
listed by their exchanges); same Appendix A §A.6 STOXX caveat.

For Brent, this Phase 4 reuses the existing
`data/raw/brent_term_structure_daily.parquet` (acquired in an earlier
session via `code/01_acquire/fetch_brent_term_structure.py`); no new
Brent acquisition this session. Brent's sign convention in that earlier
parquet is `m3_minus_m1` (so negative = backwardation in the
M1-relative sense); Phase 4 analysis uses `−m3_minus_m1 = m1_minus_m3`
to keep the sign convention uniform across commodities.
