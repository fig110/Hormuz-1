# Provenance: Strait of Hormuz closure, 28 February 2026

- **bibkey**: `hormuz_closure_feb28_2026` (verification record; not currently a `\cite` key --- the closure event is cited in the paper via `iea_omr_march_2026`)
- **claim backed**: the 28 February 2026 closure of the Strait of Hormuz to commercial tanker traffic is a real, dated, externally reported geopolitical event; the early-March Brent level used in the paper (event-window mean ~$85/bbl vs pre-anchor ~$71) is corroborated by contemporaneous reporting.
- **primary / contemporaneous sources** (fetched 2026-06-13):
  - `https://markets.financialcontent.com/stocks/article/marketminute-2026-3-3-global-energy-shock-brent-surges-to-8358-as-iran-seals-the-strait-of-hormuz` (dated 2026-03-03)
  - `https://www.cnbc.com/2026/03/11/iea-oil-reserves-crude-prices-iran-g7-energy.html`
  - `https://www.aljazeera.com/news/2026/3/13/iea-announces-release-of-400-million-barrels-of-oil-but-is-it-enough`
  - `https://www.iea.org/news/update-on-iea-collective-action-decision-of-11-march-2026`
  - `https://www.seavantage.com/blog/strait-of-hormuz-crisis-2026-shipping-disruption-timeline`
  - `https://news.cgtn.com/news/2026-06-07/The-Strait-of-Hormuz-closure-How-it-happened-and-what-it-led-to--1NMyj1ywTM4/p.html`
- **fetch_date**: 2026-06-13
- **snippet** (verbatim, <=15 words): "Brent Crude surged by 7.5% to reach $83.58 per barrel"
- **cited_by**: papers/flagship/latex/sections/data.tex (Section 2 data-provenance statement and event chronology; the closure event and the early-March Brent level)

## Verification note (data-provenance gate, 2026-06-13)

This file records the external re-resolution of the closure event performed in
the data-provenance verification gate session. WebSearch and a WebFetch of the
FinancialContent market report (2026-03-03) confirm: (i) commercial tanker
traffic through the Strait of Hormuz was halted from 28 February 2026 following
coordinated U.S.-Israel military action and Iran's response; (ii) Brent reached
$83.58/bbl on 3 March 2026 and WTI "breached the $76 mark," consistent with the
paper's event-window mean (Brent ~$85.28 over 2026-03-02--06 vs pre-anchor
$71.32, +17.9%) and WTI event-window mean $78.37; (iii) on 11 March 2026 the IEA
announced a 400-million-barrel emergency stock release, its largest ever (see
`iea_400mb_release_march_11_2026`). The IEA "largest supply disruption in the
history of the global oil market" framing is recorded in `iea_omr_march_2026`.

Direct FRED CSV pulls (DCOILBRENTEU et al.) returned HTTP 403 / timeout to
WebFetch and curl in the session sandbox (known FRED endpoint intermittency in
this environment); the FRED series IDs are canonical, public, and recorded with
SHA-256 + fetch date in data/raw/manifest.yaml. Verification of the headline
magnitudes therefore rests on independent contemporaneous reporting (above) plus
the committed manifest hashes, not a fresh digit-level FRED re-pull this session.
