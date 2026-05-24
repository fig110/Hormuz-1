"""
Fetcher: ICE Dutch TTF Natural Gas Jun-2026 fixed-contract daily.

ROLL-CLEAN ANALYSIS SERIES — companion to ttf.py.

The existing continuous front-month TTF=F (ttf.py / ttf_daily.parquet) is
retained as a reference series. This sibling fetcher acquires the
Jun-2026 ICE TTF contract (Yahoo ticker `TTFM26.NYM`) as the
roll-clean analysis primitive for the Phase 3 cross-sectional design.

Selection rationale (documented in papers/flagship/PHASE1_ACQUISITION.md §9):
  - The Phase 1 §9 integrity diagnostic showed naive TTF=F over-states the
    event-window Δlog by 3.86 pp due to the Mar-2026 → Apr-2026 contract
    boundary falling on 2026-02-27 (pre-anchor).
  - Among ICE TTF monthly contracts that span the dose-response window
    2026-02-20 → 2026-04-30 without an in-window expiry, Jun-2026
    (TTFM26) is the closest-to-front-month qualifying contract:
      H26 (Mar) — expires 2026-02-26 → IN window
      J26 (Apr) — expires 2026-03-27 → IN window
      K26 (May) — expires 2026-04-28 → IN window (2 days before window end)
      M26 (Jun) — expires 2026-05-27 → CLEAR
      N26 (Jul) — expires 2026-06-29 → CLEAR but M4 at event
      Q26 (Aug) — expires 2026-07-30 → CLEAR but M5 at event
  - Selected M26 (Jun-2026) as M3 at the event date — closest-to-front
    among the qualifying contracts.

The deferred-contract sanity check supports this choice: event-window
Δlog declines smoothly with maturity (M26 +41.6%, N26 +39.1%, Q26 +36.3%),
the expected pattern for a front-loaded supply shock priced more into
near-dated contracts. The M3 representativeness loss versus a true
front-month is the unavoidable cost of obtaining a roll-clean single-
contract series from free public data; the methodology is documented as
Option A in PHASE1_ACQUISITION.md §9.3 and ratified per PI direction.

Ticker: yfinance `TTFM26.NYM` (ICE Dutch TTF Natural Gas, Jun-2026
delivery, expires 2026-05-27).

License: Yahoo Finance gratis-not-libre (same posture as TTF=F and the
other Yahoo-sourced series; extends the Appendix A §A.6 STOXX 600
caveat).

Output: data/raw/commodities/ttf_jun26_daily.parquet
Manifest dataset_id: ttf_jun26_daily_analysis
"""
from _helpers import (fetch_yfinance_daily, write_artifact, write_sidecar,
                       register_in_manifest, summarize)

TICKER = "TTFM26.NYM"
DATASET_ID = "ttf_jun26_daily_analysis"
ARTIFACT_ID = "ttf_jun26_daily_analysis"
SOURCE_URL = f"https://finance.yahoo.com (via yfinance {TICKER}, interval=1d)"


def main() -> int:
    print(f"Fetching yfinance {TICKER} (TTF Jun-2026 fixed contract — roll-clean analysis series)...")
    df = fetch_yfinance_daily(TICKER, start="2025-09-01")
    parquet = write_artifact(df, "ttf_jun26_daily")
    write_sidecar(parquet, ARTIFACT_ID,
                  sources=[{"source": f"yfinance:{TICKER}",
                            "sha256": "n/a (live endpoint)",
                            "role": ("ICE Dutch TTF Natural Gas, Jun-2026 fixed "
                                     "contract; expires 2026-05-27; M3 at event date; "
                                     "roll-clean analysis primitive — does not roll "
                                     "within dose-response window 2026-02-20 → 2026-04-30")}],
                  producer_script="code/01_acquire/commodities/ttf_jun26.py")
    h = register_in_manifest(parquet, DATASET_ID, SOURCE_URL,
        intended_use=("Roll-clean ICE TTF Jun-2026 fixed-contract daily; used as "
                      "the TTF row of the Phase 3 cross-sectional dose-response "
                      "design. The continuous TTF=F (ttf_daily_fred / "
                      "ttf_daily_yfinance) is retained as a reference series; this "
                      "M26 fixed-contract series is the load-bearing analysis "
                      "primitive per PI direction in response to the §9 integrity "
                      "diagnostic (naive TTF=F over-states event-window Δlog by "
                      "3.86 pp due to the Mar/Apr-26 contract boundary at the "
                      "pre-anchor date)."),
        license_note=("Yahoo Finance gratis-not-libre; underlying ICE TTF "
                      "settlement is publicly listed by ICE. Proxy use ratified "
                      "per Phase 0 Decision B and Phase 1 §9 PI direction."))
    print(f"  sha256={h[:16]}...")
    summarize("ttf_jun26 (analysis)", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
