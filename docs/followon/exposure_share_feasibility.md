# Exposure-share sourcing feasibility memo — follow-on events (Deliverable 3)

**Status:** scoping only (2026-07-14). Nothing here is a commitment (PAP §7.1 freezes
exposure sets per event later, by amendment, before price assembly). Nothing here was
acquired; two retrievability probes were run and are reported with dates. Provenance
classes as in the dose-commensurability memo: **sourced** (committed provenance file),
**probe-verified** (page fetched today, existence/titles only, no local copy committed),
**constructed** (defensible-by-construction, disclosed), **UNVERIFIED** (candidate from
general knowledge — requires acquisition before any use).

Binding principle (flagship §15.5): no share enters estimation without a primary-source
provenance file; a real-but-unacquirable share keeps its commodity out of the
dose-response leg (binary contrast may still be possible if exposure *sign* is
primary-sourced even when the *level* is not).

---

## 1. Hormuz 2026 — SOLVED (inherited from flagship)

Exposure set and shares are frozen flagship artifacts: crude ~20% consumption / ~35%
seaborne (IEA OMR Mar-2026), LNG 20–25% (IFPRI; Kiel Policy Brief 206), refined
products (IEA OMR), near-zero constructions for HH/wheat/iron-ore/gold (disclosed
constructed zeros). Provenance files committed: `docs/verification/iea_omr_march_2026.md`,
`kiel_policy_brief_206_hormuz_2026.md`, `ifpri_hormuz_fertilizer_shares_2026.md`.
**Feasibility: DONE — sourced.** Nothing to acquire.

## 2. Suez 2021 (blockage)

Candidate non-zero-exposure commodities (ALL UNVERIFIED as shares; direction candidates
only): European-bound crude and refined products (diesel), LNG on the Middle
East→Europe lane, grains transiting to MENA/Asia. Candidate near-zero controls:
Henry Hub, iron ore (Australia–China lane), gold (non-shipped numeraire, constructed
zero as in flagship).

| Share needed | Candidate primary anchor | Retrievability |
|---|---|---|
| % of global seaborne crude / products via Suez | Suez Canal Authority navigation statistics ("Yearly Cargo Ton by Direction" and annual reports) | **PARTIALLY ACQUIRED 2026-07-15**: SCA Annual Navigation Report 2021 PDF fetched and manifested (`sca_annual_navigation_report_2021`, sha256 `19464cbb…2b7e`; provenance file committed). Contains monthly traffic, cargo-ton-by-direction (2021 total 1,088.9 Mt), transits by ship type incl. LNG Ships. **Gap: NO commodity-level cargo breakdown in this report** — commodity shares still need SCA monthly/commodity reports (JS-gated portal) or IEA/EIA/GIIGNL fallbacks. **Gap: NO Ever Given interruption narrative** — dates still need SCA press archive (date-filter search is JS-gated from agent network; PI network may reach it) or UNCTAD |
| Same, institutional secondary | IEA Oil Market Report 2021 issues; EIA "World Oil Transit Chokepoints" | UNVERIFIED — requires acquisition (EIA chokepoints brief historically public; IEA OMR 2021 paywall status unknown from here) |
| LNG via Suez | IEA Gas Market Report 2021 / GIIGNL annual report 2021 | UNVERIFIED — requires acquisition |
| Blockage interruption dates (for the §2 PAP window) | SCA official statements / UNCTAD Ever Given review | UNVERIFIED — requires acquisition; also needed by PAP §4(a) for Suez inclusion |

**Feasibility verdict: PLAUSIBLE-GOOD.** One reachable primary portal (SCA) plus at
least two institutional fallbacks; main risk is commodity granularity (cargo-ton by
direction may not split crude/products/LNG — if so, shares fall back to
IEA/EIA/GIIGNL figures or the binary-sign-only leg per the binding principle).

## 3. Panama 2023–24 (rationing)

Candidate non-zero-exposure commodities (ALL UNVERIFIED as shares): US LNG to Asia
(canal-routed), US LPG/propane to Asia, US grains (corn/soy) to Asia. Candidate
near-zero controls: Brent/TTF (Atlantic-basin pricing, not canal-dependent — needs
care: constructed, would be disclosed), gold.
Note the inversion vs Hormuz: here the US-Gulf-origin commodities are the exposed leg
and European benchmarks are candidate controls.

| Share needed | Candidate primary anchor | Retrievability |
|---|---|---|
| % of US LNG exports transiting the canal | EIA (Natural Gas Weekly / Today in Energy analyses of Panama restrictions) | UNVERIFIED — requires acquisition; EIA has been reliably fetchable in this project (FRED/EIA pipeline) |
| % of US propane/LPG exports via canal | EIA petroleum analyses | UNVERIFIED — requires acquisition |
| % of US grain exports via canal | USDA AMS Grain Transportation Report | UNVERIFIED — requires acquisition |
| ACP restriction announcement dates (PAP §6 corroboration) | Panama Canal Authority advisories / transit statistics | **probe-FAILED 2026-07-14**: `pancanal.com` connection refused from this network (logged in `docs/acquisition_failures.md`); retry via different network/VPN or via EIA/USDA secondary quotations of the announcement dates |

**Feasibility verdict: PLAUSIBLE-GOOD on shares (EIA/USDA lane, historically
reachable), AT-RISK on the ACP corroboration check** (direct ACP blocked from agent
network; PAP §6 already specifies the fallback: detected window stands with caveat).

## 4. Bab-el-Mandeb 2023–24 (rerouting — conditional on PAP §5 gate)

Per PI ruling the dose is a rerouting variable, not throughput. Candidate dose sources
(ALL UNVERIFIED — requires acquisition; **assessment only, no acquisition attempted
per ruling**):

| Candidate dose | Candidate source | Notes |
|---|---|---|
| Cape-of-Good-Hope diversion share / arrivals | IMF PortWatch (has a Cape of Good Hope monitoring point in the committed parent panel — **measured fact**: `Cape of Good Hope` appears as a chokepoint in the committed event-window rank artifact) | STRONGEST CANDIDATE: same provenance family as the committed dose data; a rising Cape count is the mirror of BAM diversion; daily; already API-documented in parent manifest |
| Tanker-miles / vessel-count re-routing indices | UNCTAD weekly/quarterly updates | UNVERIFIED |
| Container/freight rates (Shanghai–Rotterdam etc.) | Drewry/Freightos (commercial) | Likely paywalled — probably fails provenance discipline |

Candidate exposed commodities if the gate passes (UNVERIFIED): European diesel/refined
products (Asia→Europe supply lane), LNG to Europe. Note overlap with Suez lane — BAM
and Suez exposure sets will be correlated; the PAP treats events as separate
replications so this affects interpretation (not independence of the Fisher terms
across *commodities*, which are re-drawn per event) — flagged for PI awareness.

**Feasibility verdict: GENUINELY OPEN — this is what the §5 gate decides.** The
PortWatch Cape-of-Good-Hope mirror series is the one candidate that is both primary
and already inside the committed provenance family; if its daily counts show the
diversion ramp, the gate can PASS without any new external dependency. Everything else
is at-risk.

## 5. Defensible-by-construction flags (PAP §7.1 will inherit these)

Every zero-exposure control in every event is constructed-by-argument, as in the
flagship (disclosed FLAGGED rows in the shares script). New for the follow-on: Panama's
"European benchmarks as controls" construction is weaker than Hormuz's landlocked-HH
argument and must be explicitly defended or replaced; flagged now so it is not
discovered by a referee.

## 6. Bottom line

| Event | Shares | Dose | Window anchor | Overall |
|---|---|---|---|---|
| Hormuz | sourced (done) | frozen | frozen | READY |
| Suez | plausible (SCA probe-verified + IEA/EIA fallbacks) | committed PortWatch | needs primary interruption dates | GOOD |
| Panama | plausible (EIA/USDA lane) | committed PortWatch | detected (committed) + ACP corroboration AT-RISK | GOOD-WITH-CAVEAT |
| BAM | open | OPEN — §5 gate; best candidate is the committed-family PortWatch Cape mirror | gate-dependent | CONDITIONAL |

No acquisition performed. HALTED for PI review of Deliverables 2–3 together.
