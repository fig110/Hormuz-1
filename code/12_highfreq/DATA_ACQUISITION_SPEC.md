# Hormuz HF — Phase B: Intraday Data Acquisition Spec (Task 2)

- **Scope**: `flagship-highfreq` (`code/12_highfreq/`)
- **Session date**: 2026-06-09
- **Status**: **SPEC ONLY — no data acquired this session.** Acquisition is
  **BLOCKED pending PI-provided vendor access** (see §4). No intraday series
  was created, and none was fabricated. This is the acquisition contract for
  the next session, which is itself gated on the Task 1 verification gate
  passing (`EVENT_VERIFICATION_GATE.md` §4 — it does not pass yet).

## 1. Instruments

Window: **2026-02-01 → 2026-04-30**. Granularity: **1-minute base**; **tick**
for the minute-stamped event windows once the gate yields verified
minute-UTC anchors.

| Role | Instrument | Venue | Native tz | HF notes |
|---|---|---|---|---|
| Exposed (spine) | Brent crude (front + M3) | ICE | UK (UTC/BST) | waterborne/global-exposed; the spine |
| Exposed (spine) | WTI crude (front + M3) | CME/NYMEX | US Central (CT) | Cushing-landlocked/insulated; the Brent−WTI intraday contrast freezes the Cushing premium inside a 60-min window |
| Exposed | ICE gasoil | ICE | UK | refined product |
| Exposed | RBOB gasoline | CME/NYMEX | CT | refined product |
| Exposed | ULSD (heating oil) | CME/NYMEX | CT | refined product |
| Exposed (subset) | TTF natural gas | ICE Endex | CET | **European hours only**; dark for US-evening events (e.g. Apr 21 ~20:10 UTC) — per-event availability flag required |
| Control | Gold | COMEX | CT | low-exposure; contamination test |
| Control | CBOT wheat | CBOT | CT | low-exposure; contamination test |
| Control | SGX iron ore (62% Fe) | SGX | SGT | **Asian hours** — overlap-limited for European/US-timed events; per-event flag |
| Control (gas-side) | Henry Hub | CME/NYMEX | CT | US-domestic gas low-exposure control |

## 2. Sources + cost tiers (per feasibility report)

| Source | Tier | Use | Access status |
|---|---|---|---|
| FirstRate Data / Portara | low-cost (paid) | 1-min base, full window, all futures | **needs PI account/credentials** |
| Databento | tick (paid; $125 free credit) | sub-minute windows on the verified minute-stamped events | **needs PI account/API key** |
| LSEG/Refinitiv, Bloomberg | terminal | authoritative minute-UTC headline timestamps + block-trade cross-check (Task 1) | **needs PI institutional access** |

No free source provides historical 1-minute **futures** data for Feb–Apr
2026 at the required coverage: FRED is daily-only; yfinance intraday history
is capped at the trailing ~7-8 days (1m) and does not serve reliable
historical futures minute bars 1-4 months back. Acquisition therefore cannot
proceed on free access alone.

## 3. Timezone reconciliation contract (corruption guard)

Every series carries a **different native exchange clock** (UK, CT, CET,
SGT). Vendor clock mis-alignment is a first-order corruption risk for an
intraday design. The contract:

1. Record each series' native timestamp timezone in its provenance file, **as
   delivered by the vendor** (do not assume).
2. Convert **every** series to **UTC** at ingestion; store UTC as the
   canonical index; retain native-tz as a secondary column for audit.
3. **Document the exact conversion per source**, including DST handling for
   the Feb→Apr window (US/EU DST transitions occur inside the window: US
   "spring forward" 2026-03-08; EU 2026-03-29 — both fall inside Feb-Apr and
   shift the UTC offset of CT/CET series mid-sample). This is mandatory and
   is itself a verification step.
4. Cross-check one liquid series (Brent) against a known exchange session
   boundary to confirm the vendor clock is not offset.

## 4. Acquisition is BLOCKED — PI action required

No instrument was acquired. To unblock, the PI provides one of:
- FirstRate/Portara credentials (1-min base), and/or
- Databento API key (tick for event windows),
stored under the repo secret convention (`.env`, gitignored; `code/utils/env_loader.py`) — **never committed, never echoed.**

When credentials arrive, each acquired series gets: a `data/raw/highfreq/`
parquet, a `.lineage.yaml` sidecar, a `docs/verification/<series>.md`
provenance file (source, access date, cost tier, **native tz**, UTC
conversion), and a catalog row `scope: flagship-highfreq`. **No catalog rows
are written this session** because no series exists yet — writing rows for
unproduced data would violate the lineage discipline (no artifact, no row).

## 5. Gating

This spec does not authorize window-drawing, response computation, or any
regression. The next (acquisition+analysis) session is gated on **both**:
(a) Task 1 gate passing with verified minute-UTC anchors (currently
SURFACE-AND-STOP), and (b) data acquired and UTC-reconciled per §3.
