# Provenance: IEA 400 mb Emergency Stock Release, 11 March 2026

- **bibkey**: `iea_400mb_release_march_11_2026`
- **citation**: International Energy Agency (2026). "IEA Member countries to carry out largest ever oil stock release amid market disruptions from Middle East conflict." News, 11 March 2026.
- **url**: https://www.iea.org/news/iea-member-countries-to-carry-out-largest-ever-oil-stock-release-amid-market-disruptions-from-middle-east-conflict
- **fetch_date**: 2026-05-23
- **snippet**: "make 400 million barrels of oil from their emergency reserves available"
- **cited_by**: papers/flagship/PHASE0_VERIFICATION.md (Claim 7)

The 11 March 2026 IEA news release announces a coordinated emergency stock
release: 32 member countries agreed to make 400 mb available — described as
the largest emergency distribution in IEA history and the sixth emergency
collective action since 1974. Independently corroborated on page 3 of the
IEA Oil Market Report dated 12 March 2026 (PDF): "IEA member countries
agreed on 11 March to make available an unprecedented 400 mb of oil from
their emergency reserves available to the market." The 400 mb headline,
the 11 March date, and the IEA framing as "largest ever" are all consistent
across primary IEA documents (news release + OMR). Stocks from Asia-Oceania
made immediately available; Americas and Europe from end of March. The IEA
news page itself returned HTTP 403 on direct WebFetch from the agent's
endpoint at fetch time, so the corroborating evidence is the IEA OMR PDF
page 3 verbatim + multiple secondary press reports (Bloomberg, USNews,
Reuters, RTÉ) that cite the IEA 11 March announcement.

**Phase 1 retry (2026-05-24):** The iea.org/news/ landing page still returned
HTTP 403 on plain curl re-fetch (persistent block on iea.org/news/ from this
environment). Status remains: primary-of-record is the IEA OMR 12 March 2026
PDF (`data/raw/F/iea_omr_march_2026.pdf`, SHA-256
`938c2749df0d07e737714f39adcdb1c00f4807982c698731ec6680e33b818218`, manifest
entry `iea_omr_march_2026_pdf`) page 3 verbatim plus multiple consistent
secondary reports. PI flag: the 11 March news landing page is functionally
inaccessible from this environment despite being public; the OMR PDF carries
the underlying fact at primary status, so no further escalation is needed.
