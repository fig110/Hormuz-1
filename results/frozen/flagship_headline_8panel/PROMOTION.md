# Frozen artifact — flagship JKM-free 8-commodity headline base

**Promoted:** 2026-07-13 · **pap_version:** `amendment-12` (NOT `pap-v1.0` — see below)
**Producing code SHA:** `fd4efb42804c1b78b8f1a0f0e1b1ab88e37b6500`
**Seed:** `20260501` · **Bootstrap draws:** `B = 10,000`

## Status — referee-driven AMENDMENT, not a PAP match

The pre-specified flagship cross-section is the **9-commodity** panel (`pap-v1.0`).
This 8-commodity headline **drops JKM** at referee request and is a **post-PAP
amendment** documented in `docs/pap_amendments.md` §12. It is deliberately **not**
stamped `pap-v1.0`. The pre-specified 9-panel is retained, unchanged, as the paper's
appendix specification (binary exact p = 0.0079 = 1/126).

## Contents (sha256)

| file | sha256 | role |
|---|---|---|
| table_8panel_definition_sensitivity.csv | `747aab5da5f3a0be4565d084a5804ebd86e4d2ef123caad3a578cf0840363be6` | headline β/R²/share-RI/WCR/WCU per definition |
| table_8panel_cross_section.csv | `8e47c7f8786b654c0d591baffaa52ea34a218c4c3edac5459481b37d774ef389` | the 8-commodity panel (dlog, shares) |
| binary_8panel.csv | `cbfd5a98429ef43ca5a121ea6f806858f8bf1311a3efb1f80e8cd28d6ae8e610` | binary exposed/unexposed RI (2/70 floor) |
| test_floors.csv | `c69f84c70e7aec06c0b53fb46317ec9d483815a54d9f80b5c76894a52f16c89f` | exact-test spec + floors (9/8/spot) |
| wcb_n8_diagnosis.csv | `5cc464d10fe03ba348859083c8049c3ecbf93f0c6b48363db74fbf73e52312ea` | WCR + external cross-check at N=8 |

## Frozen headline numbers (cite exactly)

- Cross-section β = **0.4374 / 0.2561 / 0.3280** (consumption/seaborne/central);
  R² = **0.766 / 0.642 / 0.698**.
- **Headline exact inference: binary-dummy RI p = 0.0286 = 2/70** (the floor; observed
  4-vs-4 split is the most extreme partition). Share-based RI = 0.0036/0.0149/0.0101
  (corroborating, not the lead).
- Bootstrap corroboration: restricted-null **WCR = 0.0139/0.0141/0.0137** (stable,
  external-confirmed via `wildboottest` to <0.001). Unrestricted WCU dropped
  (0.32/0.47/0.47 = genuine small-G pathology; one sentence in the paper, no headline
  number).
- Exposed range (JKM out) ≈ **+16% to +42%**; n = **4 exposed / 4 unexposed**.

## Provenance

Producing scripts (read-only against the committed panel):
`code/scripts/diag_8panel_headline.py`, `diag_test_floors.py`, `diag_wcb_n8.py`,
`diag_binary_contrasts.py`. Source panel: the committed 9-panel
`papers/flagship/replication/code/08_cross_commodity/outputs/table_real_cross_section.csv`
(JKM row dropped). All FRED inputs digit-verified 2026-07-13; the estimation
reproduces byte-identically across numpy 1.x/2.x (see the replication package).
