# Paper 1 — PI Authorship Queue

Working document tracking the three remaining `\flagpi{}` stubs requiring
explicit PI authorship. Generated Session 7.7 after Stages 1–2 resolved
all mechanical (lookup / factual-derivation) stubs.

After PI completes each item, the agent in a follow-up session resolves
the corresponding `\flagpi{}` macro in the LaTeX source, creates any
required `docs/verification/<bibkey>.md` provenance files, and updates
the dashboard claim status.

Updated 2026-05-06 (Session 7.7).

---

## Status summary

| # | Stub location(s) | Type | PI input needed | Agent follow-up |
|---|---|---|---|---|
| 1 | `introduction.tex` §1 ¶4 line ~85 | Literature paragraph | 3–5 oil-supply citations | Provenance + draft prose |
| 2 | `introduction.tex` §1 ¶4 line ~94 | Literature paragraph | 2–4 maritime disruption citations | Provenance + draft prose |
| 3 | `results.tex` §5.3 line ~129 + `conclusion.tex` §6.2 line ~99 + §6.4 line ~175 + §6.5 line ~181 | Interpretive triplet | 2–3 paragraphs of PI prose (~200–300 words) | Replace stubs verbatim |

Total: 6 LaTeX `\flagpi{}` macros remaining, grouped into 3 PI-authorship items.

---

## Stub 1 — Oil-supply literature paragraph

**Location:** `papers/paper1/latex/sections/introduction.tex` line ~85
(inside `\textit{Oil supply shocks and financial markets.}` paragraph,
following the Local-projection-methods paragraph).

**Current LaTeX (placeholder):**

```latex
\textit{Oil supply shocks and financial markets.}
\flagpi{PI to add literature paragraph on Hamilton (1983), Kilian and Park
(2009), Ready (2018), and the energy-economics identification literature.
Agent does not know the current consensus framing well enough to position
without risk of error. Scaffold: the LP-IV approach here provides
event-window identification that addresses the confoundedness concerns in
structural VAR approaches.}
```

**Context.** The introduction's related-literature subsection situates the
paper relative to the canonical oil-supply-shock literature. The paragraph
must explain how event-window LP-IV with a chokepoint disruption shock
relates to (a) early oil-shock VAR work (Hamilton 1983 and successors),
(b) modern oil-supply identification (Kilian 2009, Bjørnland-Larsen 2018,
Känzig 2021 OPEC announcement shocks), and (c) the broader
financial-markets-meet-energy-shocks literature. The paragraph should
emphasize that the chokepoint-disruption identification offers
event-window cleanness that complements (rather than replaces) structural
VAR approaches.

**PI input needed.** 3–5 canonical citations to anchor the paragraph.
Candidates the agent can verify and create provenance files for:

- Hamilton (1983) "Oil and the Macroeconomy since World War II", JPE
- Kilian (2009) "Not All Oil Price Shocks Are Alike", AER
- Kilian and Park (2009) "The Impact of Oil Price Shocks on the U.S.
  Stock Market", IER
- Bjørnland and Larsen (2018) "Oil and Macroeconomic (In)stability", AEJ:Macro
- Ready (2018) "Oil Prices and the Stock Market", RFS
- Känzig (2021) "The Macroeconomic Effects of Oil Supply News",
  AER (uses OPEC-meeting daily windows; closest to our identification
  philosophy)

PI selects which to engage and may add others. Agent does not curate this
list independently because the framing depends on the PI's view of the
contribution boundary.

**Agent follow-up after PI input.**

1. For each citation PI selects, create `docs/verification/<bibkey>.md`
   with URL, fetch_date, snippet ≤15 words, cited_by.
2. Add bib entries to `papers/paper1/latex/bibliography.bib`.
3. Replace the `\flagpi{...}` macro with the prose draft.
4. Run `/verify` to confirm Check 3 (citation provenance) passes.

---

## Stub 2 — Maritime disruption event-study literature paragraph

**Location:** `papers/paper1/latex/sections/introduction.tex` line ~94
(inside `\textit{Maritime disruption event studies.}` paragraph).

**Current LaTeX (placeholder):**

```latex
\textit{Maritime disruption event studies.}
Prior work on chokepoint disruptions includes
\flagpi{PI to add: Carrière-Swallow et al. on Bab-el-Mandeb;
papers on Suez 2021 Ever Given; additional maritime econometrics papers.
Create docs/verification/ files for each citation before adding to bib.
Agent cannot supply these citations without PI verification.}
```

**Context.** This paragraph positions the paper relative to recent
event-study work on maritime chokepoint disruptions. The Carrière-Swallow
et al. (IMF WP 2024) paper on PortWatch and the Bab-el-Mandeb Houthi
attacks is the closest direct comparison; Suez 2021 Ever Given papers
(IMF WP, CEPR DP versions) provide methodology comparisons. The current
paper's contribution relative to this literature is the
chokepoint-placebo validation (Pillar 2) and the daily LP-IV horizon
extension to medium-run dynamics (Pillar 3).

**PI input needed.** 2–4 canonical citations. Candidate sources the agent
can fetch provenance for:

- Carrière-Swallow, Deb, Furceri, Jiménez, Ostry (2024) "Trade
  Disruptions and the Macroeconomic Impact of the Red Sea Crisis",
  IMF WP
- Russ and Watson (2023 or later) on container shipping disruptions
- Brancaccio, Kalouptsidi, Papageorgiou (2020) "Geography, Transportation,
  and Endogenous Trade Costs", Econometrica (broader maritime/trade)
- Heiland, Moxnes, Ulltveit-Moe, Zi (2022) "Trade From Space",
  AER:Insights (related satellite-trade methodology)

PI confirms which papers to engage. Agent does not draft this paragraph
without explicit PI citation list because the positioning depends on
which adjacent literature PI judges most relevant.

**Agent follow-up after PI input.**

1. For each citation PI selects, create `docs/verification/<bibkey>.md`.
2. Add bib entries to `bibliography.bib`.
3. Replace the `\flagpi{...}` macro with the prose draft.
4. Run `/verify` to confirm Check 3 passes.

---

## Stub 3 — Interpretive triplet (mechanism, policy, literature contribution)

**Locations (4 LaTeX macros — one logical PI authorship item):**

| File | Line | Stub ID |
|---|---|---|
| `results.tex` | ~129 | `interpretation_h5_h25` |
| `conclusion.tex` | ~99 | `findings_mechanism` |
| `conclusion.tex` | ~175 | `policy_conclusion` |
| `conclusion.tex` | ~181 | `literature_contribution` |

**Context.** These four stubs constitute the paper's interpretive
positioning of the medium-run sign reversals (h=15 and h=25). Empirical
facts already in the manuscript:

- Brent $\hat{\beta}_{h=15} = -2.24$ (** at 5%) and
  $\hat{\beta}_{h=25} = -3.02$ (** at 5%) — both signed negative.
- The h=10–25 window overlaps two announced events:
  - 2026-03-11 SPR/IEA coordination announcement (claim M1)
  - 2026-04-22 Iranian vessel seizure (claim M2)
  - Brent peak $138.21 on 2026-04-07 (claim D4)
- Cross-event sign unanimity at h=1 (claim RB1) does not extend to h=15–25.
- Pre-trends are clean in the 2024-09-01 to 2024-11-30 window (claim
  exp1b_pretrends_clean).

**Empirical regularity is documented in the manuscript** (results §5.3,
discussion §6.2). What remains is the *interpretive* layer: causal
attribution of the reversal to one or more of the M1/M2/D4 mechanisms,
the policy implications of the medium-run reversal, and the positioning
relative to structural VAR / event-window LP-IV literature.

**PI input needed.** 2–3 paragraphs of PI prose, ~200–300 words total.
These cannot be drafted from claim chains alone because:

1. **`findings_mechanism`** requires PI judgment on whether the h=15–25
   reversal reflects (a) demand destruction (high prices choke off
   demand), (b) policy response (SPR releases dampen prices), (c)
   geopolitical risk-premium decay (event-clarity reduces uncertainty),
   or (d) a combination. The agent can describe the temporal overlap but
   cannot adjudicate mechanism without the PI's structural prior.

2. **`policy_conclusion`** requires PI judgment on what the medium-run
   reversal implies for energy-security policy and for crisis-response
   coordination. The agent does not write normative policy conclusions
   per CLAUDE.md §2.

3. **`literature_contribution`** requires PI judgment on positioning the
   paper relative to Stock-Watson 2018 LP event-study literature, Känzig
   2021 OPEC daily-window identification, and recent maritime disruption
   work. The four-pillar framing in `CONTRIBUTION_FRAMING.md` and §7.1 is
   the structural backbone; PI selects which prior papers to engage
   directly and how to position the contribution.

**Cross-references for PI authorship.** When drafting, PI may consult:

- `papers/paper1/CONTRIBUTION_FRAMING.md` — four-pillar locked framing
- `docs/pap_amendments.md` — Amendment 8 for horizon extension rationale
- `papers/paper1/latex/sections/results.tex` §5.3 — current empirical
  documentation of h=15/25 reversals
- `papers/paper1/latex/sections/conclusion.tex` §6.2 — current factual
  interpretive sentences (cross-event consistency, scope of identification)
- The four listed empirical claims (M1, M2, D4, RB1, exp1b_pretrends_clean)
  in `docs/paper_use_catalog.md`

**Agent follow-up after PI input.** Replace the four `\flagpi{...}` macros
verbatim with PI-supplied prose. Update `claimref{}` IDs as needed if PI
introduces new claim chains. Run `/verify` to confirm clean state. Mark
the dashboard `findings_mechanism`, `policy_conclusion`, and
`literature_contribution` claims as CONFIRMED with `# human-reviewed: <date>`
markers (CLAUDE.md §2 traceability).

---

## What PI does *not* need to do

The following items are explicitly out of scope for PI authorship:

- All factual `\claimref{}` claims — backed by artifact IDs.
- Numerical results in tables and figures — frozen by Session 4–6 work.
- Robustness checks §6.1–§6.7 — fully agent-drafted from claim chains.
- Identification §4 — fully agent-drafted including the three-defense
  exclusion-restriction draft (Session 7.5 Stage 6).
- Limitations and Future Work paragraphs (§6.3, §6.4 of `conclusion.tex`)
  — already factual and intact, no PI input needed.
- JEL codes — assigned in Session 7.5 (F14; Q43; C26; C53; C58); PI may
  override but no agent action required absent PI direction.

After Stub 1, 2, and 3 are addressed, Paper 1 has zero open `\flagpi{}`
macros and is ready for end-to-end PI review pass on the full manuscript.
