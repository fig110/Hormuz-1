# Provenance: IEA Gas Market Report, Q2-2026

- **bibkey**: `iea_gmr_q2_2026`
- **citation**: International Energy Agency (2026). "Gas Market Report, Q2-2026." Paris.
- **url**: https://www.iea.org/reports/gas-market-report-q2-2026
- **fetch_date**: 2026-05-23
- **snippet**: "TTF month-ahead prices averaged 18 dollars/MBtu in March, JKM 21"
- **cited_by**: papers/flagship/PHASE0_VERIFICATION.md (Claim 3 — JKM ~$21/MMBtu March average; Claim 4 partial — TTF March monthly level)

Per multiple primary-adjacent reports of the IEA Q2-2026 Gas Market Report
(IEA blog accessible URL `iea.blob.core.windows.net/assets/8a1b93f9-d096-4dcd-b29a-77613f201ecc/GasMarketReport,Q2-2026.pdf`,
plus secondary CEEnergyNews, ICIS quoting from IEA), the report documents:
TTF month-ahead averaged ~$18/MMBtu in March (vs $14-15 pre-event); JKM
"traded close to 21 dollars/MBtu" in March; TTF volatility at 160% (highest
since Sep 2023) and JKM at near 300% (highest since Mar 2022); JKM-TTF
spread flipped from European premium of $0.9/MMBtu (Jan-Feb) to Asian
premium $2.8/MMBtu in March. The "$21/MMBtu March" figure verifies the
price-level component of kill-list Claim 3. The "+76% first week TTF" and
"+34% YoY monthly" framing in Claim 4 is NOT directly supported by the
IEA primary; the IEA documents the directionally consistent +1-2 month
spike to ~$18/MMBtu (a partial verification). Direct fetch of the IEA
report landing page returned HTTP 403 from the agent's endpoint at fetch time;
the figures here are corroborated against multiple secondary outlets that
attribute them verbatim to the IEA Q2-2026 GMR.

**Phase 1 upgrade (2026-05-24):** Closes Phase 0 open item C. The IEA Q2-2026
GMR PDF was directly downloaded from `iea.blob.core.windows.net` (HTTP 200)
into `data/raw/F/iea_gmr_q2_2026.pdf`; SHA-256 =
`4b9002bb6ee31a6b0235cc8609273bb3aee51c0e2fedeb97322094debb8705a9`. Manifest
entry `iea_gmr_q2_2026_pdf`. The Phase 1 re-fetch of the
`iea.org/reports/gas-market-report-q2-2026` landing page still returned HTTP
403 in this environment (persistent Cloudflare-style block on iea.org/reports/
and iea.org/news/, but the blob asset endpoints respond 200 normally). This
upgrades the Phase 0 access status from secondary-corroborated to
**true-primary** for the figures cited.
