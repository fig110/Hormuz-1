"""
Fetcher: Urea (Granular) FOB Egypt futures daily.

PROXY DOCUMENTATION (Phase 0 Decision B):
  CME-listed `UFE` (Urea Granular FOB Egypt) futures settle to the
  Argus/Profercy/ICIS weekly assessment. The underlying Argus daily
  assessment is paywalled and redistribution-restricted. CME daily
  settlements are publicly available and used as the replication proxy.

Primary access: yfinance proxy tickers (UFE=F / similar). Yahoo coverage
of CME fertilizer futures is sparse; stooq does not list these futures.

If both fail, surface-and-stop — this is a hard data-access constraint
worth surfacing rather than fabricating coverage. The fallback for paper
robustness is a weekly cadence anchored at the published Argus assessment
points (Argus 2803312: 27 Feb $482.50; 17 Mar $720), but this would
require a coarser weekly granularity than the cross-sectional design
needs.

Output (if successful): data/raw/commodities/urea_egypt_daily.parquet
"""
from _helpers import (fetch_yfinance_daily, fetch_stooq_daily, write_artifact,
                       write_sidecar, register_in_manifest, summarize,
                       event_window_coverage, AcquireError)

CANDIDATE_TICKERS = ["UFE=F", "UFM=F", "JF=F"]   # Yahoo's CME fertilizer aliases vary
CANDIDATE_STOOQ = ["ufe.f", "uf.f"]
DATASET_ID = "urea_egypt_daily_proxy"
ARTIFACT_ID = "urea_egypt_daily_proxy"

# Hard requirement: a usable daily series MUST have ≥30 obs in the event
# window (2026-02-01 → 2026-05-04 is ~67 trading days). Anything below
# that means the public Yahoo cache is stale and we should surface, not
# write a misleading parquet.
MIN_EVENT_WINDOW_OBS = 30


def main() -> int:
    print("Fetching CME UFE (Urea Granular FOB Egypt) futures proxy...")
    last_err = None
    df = None
    source_tag = None
    source_url = None
    for tk in CANDIDATE_TICKERS:
        try:
            print(f"  trying yfinance {tk}...")
            df = fetch_yfinance_daily(tk, start="2023-01-01")
            source_tag = f"yfinance:{tk}"
            source_url = f"https://finance.yahoo.com (via yfinance {tk}, interval=1d)"
            break
        except AcquireError as e:
            last_err = e
    if df is None:
        for sy in CANDIDATE_STOOQ:
            try:
                print(f"  trying stooq {sy}...")
                df = fetch_stooq_daily(sy)
                source_tag = f"stooq:{sy}"
                source_url = f"https://stooq.com/q/d/l/?s={sy}&i=d"
                break
            except AcquireError as e:
                last_err = e
    if df is None:
        print(f"\nSURFACE-AND-STOP: no free CME UFE / Urea-Granular-FOB-Egypt daily")
        print(f"futures proxy reachable from this environment. Last error: {last_err}")
        print("PI direction needed: (a) approve CME paid Direct-Exchange feed, (b) substitute")
        print("with Argus-published-anchor-points weekly Item-Argus-2803312 series (coarser),")
        print("or (c) drop urea from the cross-sectional set and rely on the Argus 27 Feb /")
        print("17 March anchor points already in the Phase 0 record.")
        return 1
    # Event-window coverage gate — Yahoo may return a stale cache that ends
    # months before the event. Do not write a misleading parquet.
    n_ev, expected, frac = event_window_coverage(df, freq="daily")
    if n_ev < MIN_EVENT_WINDOW_OBS:
        last_date = df["date"].iloc[-1] if len(df) else "—"
        print(f"\nSURFACE-AND-STOP: {source_tag} returned {len(df)} rows but only")
        print(f"  {n_ev}/{expected} cover the event window 2026-02-01 → 2026-05-04")
        print(f"  (last available date in fetched series: {last_date}).")
        print(f"  Public Yahoo cache of CME UFE appears stale — typical for CME")
        print(f"  fertilizer futures on Yahoo. NOT writing a misleading parquet.")
        print(f"PI direction needed: (a) approve a paid CME Direct-Exchange feed for")
        print(f"  the CME UFE settlement series (the underlying free CME settlement")
        print(f"  page is HTML-only and not bulk-downloadable), (b) substitute weekly")
        print(f"  Argus-anchor-point series at $482.50 (27 Feb) → $720 (17 Mar) per")
        print(f"  Phase 0 docs/verification/argus_urea_egypt_feb27_mar17_2026.md,")
        print(f"  using weekly alignment for the urea row of the cross-section, or")
        print(f"  (c) drop urea from the daily Phase 3 cross-section and rely on the")
        print(f"  Argus anchor-points only for the cross-event illustration.")
        return 2
    parquet = write_artifact(df, "urea_egypt_daily")
    write_sidecar(parquet, ARTIFACT_ID,
                  sources=[{"source": source_tag,
                            "sha256": "n/a (live endpoint)",
                            "role": "Urea Granular FOB Egypt futures settlement "
                                    "(proxy for Argus assessment)"}],
                  producer_script="code/01_acquire/commodities/urea_egypt.py")
    h = register_in_manifest(parquet, DATASET_ID, source_url,
        intended_use=("Daily CME UFE (Urea Granular FOB Egypt) futures settlement, "
                      "proxy for paywalled Argus assessment; high-Hormuz-exposure "
                      "commodity in the cross-sectional dose-response (Phase 3); "
                      "Phase 0 Claim 5 anchored at Argus 27 Feb $482.50 → 17 Mar $720."),
        license_note=("CME settlements publicly listed; Argus underlying paywalled "
                      "and non-redistributable. Proxy use ratified per Phase 0 Decision B."))
    print(f"  sha256={h[:16]}...")
    summarize("urea_egypt", df, freq="daily")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
