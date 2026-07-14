# Outcome-instrument reproducibility sweep — follow-on multi-event paper

**Status:** Deliverable, follow-on scoping (2026-07-15). Reachability/coverage probes
only — nothing acquired to `data/raw/`, no manifest entries, no price panels
assembled, no estimation code written, no gate run, BAM's inferential-tier decision
not reopened. HALTED after this memo for PI ruling, per kickoff instructions.

**Rule generalized from the BAM finding (2026-07-15 kickoff framing):** every event
must clear an outcome-instrument reproducibility gate before entering the Fisher
panel (H2–H4). Correct-instrument means the benchmark's basin/mechanism matches the
exposure logic — a wrong-basin instrument (e.g., NY Harbor ULSD for a European
routing shock) is a FAIL, not a usable proxy. Roll treatment must meet the flagship's
own bar: naive continuous front-month is acceptable only for a non-load-bearing leg,
flagged ROLL-UNVERIFIED; a load-bearing leg needs a roll-clean fixed contract or a
genuine spot/assessment series.

---

## 0. Source-by-source reachability results (this session's probes)

| Source | Reachable free? | What it offers | Verdict |
|---|---|---|---|
| EEX Market Data Hub | Yes, but **only last 45 days** (5 for freight) + 1yr index prices — no historical 2021/2024 window | Real-time + very-short-history free view; full DataSource is paid (subscription/webshop, contact datasource@eex-group.com) | **NOT USABLE** for any candidate event window (all in the past beyond the free horizon) |
| Eurostat databrowser (page) | Page loaded but returned no substantive dataset detail via fetch; not pursued further given a working alternative was found (see EU Weekly Oil Bulletin, §0 below) | — | Deprioritized once a concrete Eurostat/EC.europa.eu source (Weekly Oil Bulletin) was confirmed directly |
| **EU Weekly Oil Bulletin** (`energy.ec.europa.eu`) | **YES — confirmed, no key.** Fetched the historical file directly (HTTP 200, 4.44 MB XLSX, `energy.ec.europa.eu/document/download/906e60ca-8b6a-44e7-8589-652854d2fd3f_en`) | Weekly EU-aggregate diesel ("Gas oil automobile") and heating gasoil prices, WITH-tax and WITHOUT-tax (net-of-duty) sheets, back to ~2005 (1,102 weekly rows in the pre-tax sheet). **Verified rows exist for both the Suez window (2021-03-15/22/29) and continuously through 2024/2026.** Public domain, "© European Communities, reproduction authorised with source acknowledged." | **USABLE — official, public-domain, weekly.** Frequency mismatch with Hormuz's daily construction (flagged below, PI ruling needed). Pre-tax sheet is the economically cleaner series (net of sticky excise/VAT). |
| **DBnomics API** (`api.db.nomics.world/v22`) | **YES — confirmed reachable, no key**, per PI's own prior probe | Aggregates 40+ official/commercial providers. Searched "TTF" → found `ICE/DUTCH_TTF_GAS_FUTURES` (provider_code `ICE`, 77 series, fixed-month contracts) | **USABLE for TTF, contract-dependent — see §2.** Searched "gasoil"/"Low Sulphur Gasoil" → **no ICE gasoil dataset found on DBnomics.** |
| **OpenBB Platform** | Installed successfully via pip in an isolated venv (`pip install openbb`; system Python is externally-managed, so a venv was required — no system packages altered). Extensions present: `commodity`, `fred`, `us_eia`, `yfinance`, `oecd`, `imf`, `econdb`, etc. | `obb.commodity.price.spot` is **FRED-backed only**, choices restricted to `wti, brent, natural_gas, jet_fuel, propane, heating_oil, diesel_gulf_coast, diesel_ny_harbor, diesel_la, gasoline_ny_harbor, gasoline_gulf_coast, rbob` — **no European series at all**, and even the US ones require a **`fred_api_key`** credential (confirmed by a live call: `Missing credential 'fred_api_key'`) that OpenBB's own EIA/FRED wrapper needs, distinct from the flagship's no-key `fredgraph.csv` route. No dedicated EEX/ICE-Europe extension exists in the installed set. | **NOT USEFUL beyond what yfinance/FRED-CSV already give directly** for this sweep; no European instrument found via OpenBB that isn't more directly reachable another way. `fred_api_key` is a PI action item if OpenBB's FRED/EIA extensions are wanted for other work. |
| Nasdaq Data Link (`data.nasdaq.com`) | **NO** — `api/v3/datasets/CHRIS/ICE_G1.json` returned HTTP 403 behind an Incapsula bot-challenge page. Not attempted to defeat (per hard rules). | — | **FAILED — blocked, not key-gated** (this isn't a "need a free key" case; it's an active bot-wall on the free-tier legacy endpoint) |
| yfinance (baseline, already used for BAM probes) | Yes, no key | US futures continuous fronts (`ZC=F` corn, `ZS=F` soybean: 124 rows each, Oct-2023→Apr-2024) confirmed reachable for Panama's grain legs | Continuous-front, so any load-bearing use needs the ROLL-UNVERIFIED flag per flagship discipline |
| FRED `fredgraph.csv` (no-key route, same as flagship `_helpers.py::fetch_fred_series`) | Yes, no key (confirmed reachable, distinct from OpenBB's key-gated FRED wrapper) | `DPROPANEMBTX` (Mont Belvieu TX propane spot) and `DHOILNYH` (NY Harbor heating oil) both return real CSV data going back decades | **USABLE for Panama's propane leg** (Panama exposure is itself US-origin, so a US benchmark IS the correct instrument there — unlike Hormuz/BAM/Suez) |
| UN Comtrade public API (`comtradeapi.un.org/public/v1/...`) | **YES — confirmed reachable, no key**, on the `preview` tier | Live test: annual HS 270900 (petroleum oils, crude) US imports for 2021 returned real data (qty, weight fields populated) | **USABLE for trade-flow share anchors** — annual frequency, see §3 |
| Harvard Atlas of Economic Complexity API | Root endpoint 404'd; not pursued further this session (Comtrade already answered the core need) | — | UNTESTED beyond the root probe — not ruled in or out |
| CEPII (`api.cepii.fr`) | Root returns HTTP 200 (generic landing) | Not explored beyond reachability; BACI/Gravity datasets are typically bulk-download, not a query API, and were not probed further given time | UNTESTED beyond reachability |

---

## 1. Hormuz 2026 — Tier 1 (confirmed, not re-litigated)

Already resolved by the frozen flagship data: Brent, WTI, Henry Hub, diesel (NY Harbor
ULSD — correct instrument there, since Hormuz's US-side commodities like WTI are
already US-basin by construction and the flagship's own defensible-by-construction
flag on diesel concerns share-magnitude, not basin-mismatch), TTF (roll-clean
`TTFM26.NYM` fixed contract), gold, iron ore, wheat — all committed, hashed,
provenance-filed. **Tier 1.** No further action; this section exists only to confirm
the sweep's scope, per kickoff instructions.

## 2. Bab-el-Mandeb (BAM) 2024 — re-probed for Object 1 (onset window); status upgraded from the prior session's HALT

The prior session's `bam_leg_acquisition_report.md` HALTED on two legs (gasoil FAILED,
TTF PARTIAL via yfinance only). This session's DBnomics probe changes the TTF finding:

**TTF (European gas) — NOW LIKELY TIER-1-CAPABLE, contract-dependent.**
`ICE/DUTCH_TTF_GAS_FUTURES` on DBnomics carries individually-coded fixed-month
contracts (e.g., `CONTRACT=5733529` = "Mar24", `5756699` = "Apr24"). Measured
coverage (fetched observations, not assumed):
- **Feb24** contract: 831 obs, **ends 2024-01-29** — expires before the onset window,
  unusable (analogous to why the flagship needed M3 not M1 for Hormuz).
- **Mar24** contract: 853 obs, ends **2024-02-28** — covers the onset window
  (2024-02-21 + 5 sessions ≈ through 2024-02-28) but expires right at the window's
  edge, the same fragility the flagship avoided by choosing M3 over M1.
- **Apr24** contract: 873 obs, ends **2024-03-27** — clears the onset window with
  room to spare, the M3-relative-to-Feb24 analog of the flagship's own
  `TTFM26.NYM` choice logic.
This is a genuine ICE-sourced, fixed-maturity, roll-clean-capable series, freely
reachable via a documented API (no key). **If PI confirms this satisfies the
"roll-clean fixed contract" bar, TTF is upgraded to Tier-1-capable for BAM.** Not yet
acquired to `data/raw/` — reachability/coverage only, per this session's scope.
Coverage for the **fixed 2023-06→10-31 baseline** (needed for Object 2, the
descriptive drift measure) was not separately re-checked this session but the
contract's own observation history (Nov-2020 origin dates on all three checked
contracts) makes it very likely covered; to be verified before any acquisition.

**Gasoil — STILL FAILED as a futures/spot instrument, but a genuine alternative
exists at weekly frequency: the EU Weekly Oil Bulletin's heating-gasoil column.**
No ICE Low-Sulphur Gasoil series was found on DBnomics, Nasdaq Data Link (blocked),
or via OpenBB. The EU Weekly Oil Bulletin (§0) carries `EU_price_wo_tax_heating_oil`
("Gas oil de chauffage / Heating gas oil / Heizöl") as a **distinct column from
diesel/automotive gas oil**, weekly, EU-aggregate, pre-tax, covering the BAM onset
window. This is not identical to ICE's traded Low-Sulphur Gasoil futures (it's a
retail/wholesale reference price, not an exchange-traded instrument), but it is a
genuinely European, commodity-correct-basin, official series — a plausible Tier-1
substitute for the gasoil leg IF a weekly frequency is acceptable (see §4 frequency
flag). **If PI does not accept the frequency/instrument-type substitution, this leg
remains FAILED and BAM stays Tier-1-partial or Tier-2 on this leg per the prior
session's ruling framework.**

**BAM disposition (this session):** upgrades the prior HALT from "gasoil FAILED, TTF
PARTIAL" to "**gasoil possibly-usable-at-weekly-frequency (new), TTF possibly
Tier-1-capable via a roll-clean fixed contract (new)**" — both pending PI ruling on
whether the newly-found instruments clear the bar. **The BAM inferential-tier
decision itself is NOT reopened here** — only the underlying instrument-availability
facts are updated for PI's use in re-ruling if desired.

## 3. Suez 2021 — Tier 1-partial, upgradeable

**Diesel/gasoil leg: USABLE, Tier-1-capable.** The EU Weekly Oil Bulletin's pre-tax
diesel and heating-gasoil columns cover 2021-03/04 directly (verified rows fetched:
2021-03-15, -22, -29). Weekly, EU-aggregate, official, public domain — same
frequency caveat as BAM.

**TTF/European-gas leg (if Suez's exposed set includes LNG): NOT AVAILABLE via the
DBnomics ICE dataset.** That dataset's fixed-month contract catalog starts at
**Dec22** (earliest `CONTRACT` code found in this session's dimension dump) — no
2021-dated contracts are present in the currently-published series list. A 2021 TTF
series would need a different source (not identified this session; Refinitiv/Platts
institutional access or an archived ICE historical file are candidates, untried).
**FAILED for 2021, this session's sources.**

**Interruption dates:** unchanged from the prior session — the acquired SCA Annual
Navigation Report 2021 (commit `41aea00`) contains no incident narrative; PI is
bringing SCA press-archive material next session.

**Suez disposition:** **Tier 1-partial** — diesel/gasoil leg clears (weekly,
frequency-flagged); TTF leg fails for lack of a 2021-covering source found this
session; whether Suez's exposed set even needs a gas leg (vs. diesel/products only)
is an A1.4-analog exposure-freeze question not yet drafted for Suez.

## 4. Panama 2023–24 — Tier 1, with one frequency-adjacent note

Panama's exposure logic inverts Hormuz/BAM/Suez: the exposed commodities are
**US-Gulf-origin** exports (LNG, propane/LPG, grain) transiting the canal to Asia, so
a **US-basin benchmark is the correct instrument** here — no basin-mismatch risk of
the kind that sank NY Harbor ULSD for BAM.
- **Henry Hub** (US LNG feedstock proxy): already committed in the flagship panel,
  correct instrument, daily.
- **Propane**: FRED `DPROPANEMBTX` (Mont Belvieu TX Propane Spot), confirmed
  reachable via the no-key `fredgraph.csv` route already used by the flagship's
  `_helpers.py`, daily, decades of coverage.
- **Corn / soybean**: yfinance `ZC=F` / `ZS=F`, confirmed reachable, 124 daily rows
  Oct-2023→Apr-2024 covering the detected Panama window (2023-12-07→2024-03-05).
  Continuous front-month — **ROLL-UNVERIFIED flag required** if used as load-bearing
  (no fixed-contract alternative probed this session; CBOT contract months are
  monthly/bi-monthly and a roll-clean check analogous to the flagship's TTF
  diagnostic has not been run).

**Panama disposition: Tier 1** for the candidate legs identified, modulo the
ROLL-UNVERIFIED flag on corn/soy pending a roll-boundary check (not run this
session — descriptive coverage only, per scope).

## 5. Trade-flow exposure-share anchors (parallel scope item)

**UN Comtrade: USABLE, confirmed reachable, no key required (public preview tier).**
Live-tested: HS 270900 (crude petroleum oils) US import quantities for 2021 returned
real annual data via `comtradeapi.un.org/public/v1/preview/C/A/HS`. This is a genuine
path to **primary-sourced, HS-code-level bilateral trade shares** for Suez and Panama
exposure sets (e.g., EU imports of crude/products from Gulf/Asia origins routed via
Suez; US exports of LNG/propane/grain to Asia via Panama), which would upgrade those
shares from defensible-by-construction to primary-anchored — directly strengthening
the design's weakest element per the kickoff's framing. **Not yet queried for the
specific commodity/partner/year combinations the exposure sets would need** — this
session confirmed reachability only, as scoped.

**Harvard Atlas / CEPII: reachability unresolved.** Root endpoints probed (Atlas
404'd on a guessed path; CEPII root returned 200 but wasn't explored further). Given
UN Comtrade already answers the core need with confirmed live data, these were not
pursued further this session. If PI wants gravity-model-style bilateral distance/
routing controls (CEPII's specialty) for a later design stage, a dedicated probe
would be needed.

## 6. Frequency-mismatch flag (surfaced per kickoff hard rule, not silently adopted)

The EU Weekly Oil Bulletin — the strongest available European diesel/gasoil source
for both Suez and BAM — is **weekly**, while Hormuz's construction is a 5-trading-day
daily event window. Two paths, both requiring a PI ruling before either is adopted
as a design choice:
(a) use the single weekly observation(s) bracketing each event window as a
    lower-resolution analog of the Hormuz Δlog construction, disclosed as a
    frequency-downgraded object; or
(b) restrict the diesel/gasoil leg's role to Object-2-style descriptive reporting
    only (outside the Fisher combination) for events where only weekly data exists,
    mirroring how BAM's Object 2 was already quarantined from H2–H4.
This memo takes no position on which; both are flagged live options.

## 7. PI action items — free API keys/registrations needed to unlock further options

1. **FRED API key** (distinct from the flagship's existing no-key `fredgraph.csv`
   route) — needed only if OpenBB's `fred`/`us_eia` extensions are wanted for future
   sessions; not needed for anything already usable in this memo (the no-key CSV
   route covers the same series). Signup: https://fredaccount.stlouisfed.org/apikeys
   (free, self-service — PI may prefer to self-provision rather than have the agent
   hold a personal-account-linked key; flagged rather than assumed).
2. **EEX DataSource subscription** — only relevant if PI wants genuine EEX-native
   historical spot/futures (beyond the 45-day free window); paid, contact
   datasource@eex-group.com or `webshop.eex-group.com`. Not needed given the DBnomics
   ICE route and EU Weekly Oil Bulletin already cover the identified gaps.
3. No other source probed this session required a key that blocked progress — Nasdaq
   Data Link's block was a bot-wall, not a key gate, and was not pursued further.

## 8. Tier summary table

| Event | Legs identified | Tier this session | What's newly resolved vs. prior session | Open items |
|---|---|---|---|---|
| Hormuz 2026 | Brent/WTI/HH/diesel/TTF/gold/iron-ore/wheat | **Tier 1** (unchanged, frozen) | — | none |
| BAM 2024 (Object 1) | diesel→EU-gasoil-weekly (new candidate); TTF→ICE fixed-contract via DBnomics (new candidate) | **Upgraded from HALT to Tier-1-candidate, pending PI acceptance of (a) weekly gasoil substitute and (b) DBnomics-ICE fixed contract as roll-clean** | Both legs went from FAILED/PARTIAL to plausible-usable | PI must rule whether these clear the correct-instrument/roll-clean bar before any acquisition |
| Suez 2021 | diesel/gasoil (EU Weekly Oil Bulletin, usable); TTF (no 2021-covering source found) | **Tier 1-partial** | Diesel/gasoil leg newly resolved (was entirely open) | TTF leg unresolved; Suez A1.4-analog exposure freeze not yet drafted; interruption dates still pending PI's SCA fetch |
| Panama 2023–24 | Henry Hub (committed), propane (FRED no-key), corn/soy (yfinance, ROLL-UNVERIFIED) | **Tier 1** (modulo roll flag) | Propane and corn/soy reachability newly confirmed | Roll-boundary check for corn/soy not run; ACP corroboration still pending PI's fetch |

**Nothing in this memo licenses acquisition.** Every "usable"/"Tier 1" call above is a
reachability finding, not an acquired, hashed, provenance-filed artifact. HALTING for
PI review and ruling on: which sources to formally acquire, whether the EU Weekly Oil
Bulletin's frequency and instrument-type substitution is acceptable, and whether the
DBnomics-ICE fixed-contract TTF series meets the roll-clean bar for BAM.
