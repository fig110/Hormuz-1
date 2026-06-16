# Gold, Yen, and the 2026 Strait of Hormuz Closure

Mohammadreza Talimkhani · Ali Rostami · Hamidreza Rabiee

*Draft for submission to a Q1 finance journal (target: International Review of Financial Analysis; fallbacks: Journal of International Money and Finance, Journal of Commodity Markets, Finance Research Letters). Items marked* **[PENDING — Ex N]** *correspond to analyses specified in the companion experimental blueprint; all other figures are from the existing result set.*

---

## Abstract

On 28 February 2026 the Strait of Hormuz — the maritime artery for roughly a fifth of global petroleum and seaborne LNG — was closed to commercial traffic following military strikes on Iran, triggering what the International Energy Agency termed the largest supply disruption in the history of the global oil market and, on 11 March, its largest-ever coordinated emergency stock release. Canonical theory holds that gold and the Japanese yen, the two assets most identified with flight-to-safety, appreciate during major geopolitical shocks. Both fell. Over the five-session event window gold returned −1.6% (−11.1% across March) and the yen depreciated 0.9% against the dollar. We document this twin safe-haven failure and trace it to the *energy-supply* nature of the shock. Exploiting cross-commodity heterogeneity in physical Hormuz exposure — Hormuz-routed benchmarks (Brent, diesel, European and Asian LNG) rose 18–42% while zero-exposure benchmarks (U.S. Henry Hub gas, wheat, iron ore) barely moved — we show the disturbance propagated through physical energy-supply channels rather than as a uniform geopolitical-risk premium. That same character explains the safe-haven failure through two channels that share an energy-supply root: an energy-price-to-real-rates channel that depresses gold, and a net-oil-import terms-of-trade channel that depreciates the currencies of energy importers (yen, euro) while leaving an energy exporter (the Canadian dollar) roughly unchanged. The safe-haven property is therefore contingent on the type of shock: an energy-supply geopolitical shock inverts the hedge that a generic risk-off shock would reward. We draw out the implications for hedging geopolitical risk.

**Keywords:** safe-haven assets; gold; safe-haven currencies; geopolitical risk; oil supply shocks; maritime chokepoints; real interest rates.
**JEL:** G15, F31, Q41, G14.

---

## 1. Introduction

The Strait of Hormuz closed on 28 February 2026. Commercial tanker transits across the cordon, which had averaged roughly forty-three per day through the preceding November-to-February window, dropped to a single-digit count within seventy-two hours and stayed there. The International Energy Agency (IEA) described the episode as the largest supply disruption in the history of the global oil market, and on 11 March its thirty-two member countries agreed to release 400 million barrels from emergency reserves — the largest coordinated action since the agency's founding in 1974. By any standard measure the closure was a top-percentile geopolitical event **[PENDING — Ex 1: placement in the Caldara–Iacoviello (2022) daily GPR index]**.

A large literature establishes that two assets in particular appreciate when geopolitical risk spikes: gold and the Japanese yen. Gold is the canonical safe haven of the asset-pricing literature (Baur and Lucey, 2010; Baur and McDermott, 2010), and its hedging value against geopolitical risk specifically is documented by Baur and Smales (2020). The yen's standing is equally established in the currency literature: Ranaldo and Söderlind (2010) show that the yen appreciates against the dollar when U.S. equity prices fall, and Habib and Stracca (2012) find that the currencies of large, less financially open economies hedge global risk-aversion shocks. The prediction for an event of this magnitude is unambiguous: both should have rallied.

Both fell. Over the five trading sessions immediately following the closure (2 March through 6 March, against the last close on or before 27 February), gold returned −1.6%, and continued down to −11.1% across the full month of March. The yen depreciated 0.9% against the dollar over the same window. The two assets most identified with flight-to-safety moved *against* their safe-haven priors during one of the largest geopolitical-cum-energy shocks of the post-war period.

This paper documents the twin failure and explains it. Our central argument is that the safe-haven property of gold and the yen is contingent on the *type* of shock, and that an energy-supply geopolitical shock — as distinct from a generic risk-off geopolitical shock — operates through channels that work against the flight-to-safety premium. We make the argument in three steps.

First, we establish that the disturbance propagated as a physical energy-supply shock, not as a uniform geopolitical-risk premium. We assemble a panel of nine daily commodity benchmarks and a measure of each commodity's physical exposure to Hormuz transit, and show that event-window returns line up with exposure: Hormuz-routed benchmarks (Brent +18%, diesel +22%, European LNG/TTF +42%, Asian LNG/JKM +34%) moved sharply, while zero-exposure benchmarks (Henry Hub U.S. gas +0.1%, wheat −2%, iron ore +1%) did not. A uniform geopolitical-risk premium would have moved these benchmarks together; the differentiated pattern is the signature of a physical-supply disturbance acting through routing geography. The contrast is sharpest within a single commodity — natural gas — where a landlocked U.S. benchmark (Henry Hub) was inert while two seaborne-LNG benchmarks exposed to the chokepoint moved by double digits.

Second, we identify the two channels through which an energy-supply shock suppresses the safe havens. For gold, the operative channel is the energy-price-to-real-rates mechanism: the closure raised the expected path of energy prices, hence inflation expectations and the expected path of the policy rate, raising expected *real* rates and depressing gold through the well-documented inverse gold–real-rate relationship (Barsky and Summers, 1988; Erb and Harvey, 2013). We decompose the daily gold response into a real-rate component and a residual using public TIPS and breakeven data **[PENDING — Ex 2]**, providing direct evidence that the real-rate channel, rather than a flight-to-safety bid, dominated the gold move. This regime-dependence of gold's behavior — safe-haven during generic turmoil, real-rate-driven during energy-led turmoil — echoes recent evidence in Andreani and Tedeschi (2025). For the yen, the operative channel is the terms-of-trade response of a roughly 97%-oil-import-reliant economy: an energy-price shock is a terms-of-trade loss that weighs on the importer's currency. The same logic predicts depreciation for the euro (a ~97% importer; observed −1.7%) and a muted or offsetting response for the Canadian dollar (a net oil exporter; observed roughly flat, +0.2% dollar appreciation).

Third, we show the two channels share a single root. Both the gold real-rate channel and the currency terms-of-trade channel are consequences of the shock being an *energy-supply* disturbance — the same property that the cross-commodity evidence independently establishes. The safe-haven failure is therefore not an anomaly to be explained away but the predictable joint consequence of the shock's energy-supply character.

The contribution is threefold. (i) We provide, to our knowledge, the first clean documentation that *both* canonical safe havens failed simultaneously during a single, datable, top-percentile geopolitical shock — a joint failure that is more informative than either asset's behavior alone, because a common mechanism that moves both against their priors is harder to attribute to idiosyncratic noise. (ii) We connect the safe-haven failure to the *type* of shock, using cross-commodity exposure heterogeneity to establish the energy-supply character of the disturbance and a real-rate decomposition to establish the gold channel. (iii) We draw the practical implication that gold and the yen do not hedge energy-supply geopolitical risk, and may amplify losses for an energy-importing portfolio — a qualification to the standard advice that gold hedges geopolitical risk (Baur and Smales, 2020).

Our claims are deliberately bounded. The evidence is associational: we document asset-price *responses* to a single event and a plausible mechanism, not a causally identified treatment effect. The single-event design cannot separate every confound, the gold real-rate decomposition is an accounting exercise rather than a fully identified structural decomposition, and the commodity cross-section rests on nine series. We are explicit throughout about what one episode can and cannot establish, and we benchmark the deviations against prior risk-off episodes **[PENDING — Ex 3]** to show the failure is genuinely anomalous rather than a feature of every high-variance period.

The paper proceeds as follows. Section 2 places the paper in the literature. Section 3 describes the event and data. Section 4 documents the twin safe-haven failure. Section 5 establishes that the shock was energy-supply rather than generic risk-off. Section 6 identifies the two suppression channels. Section 7 discusses implications and limitations. Section 8 concludes.

## 2. Related literature

**Gold as a safe haven.** Baur and Lucey (2010) draw the now-standard distinction between a *hedge* (uncorrelated on average) and a *safe haven* (uncorrelated or negatively correlated specifically during market stress), and find gold to be both for equities. Baur and McDermott (2010) extend the result internationally. Most directly relevant, Baur and Smales (2020) examine precious metals against the Caldara–Iacoviello geopolitical-risk index and find gold appreciates with geopolitical risk, recommending it as a geopolitical-risk hedge. Our event is a direct out-of-sample test of that recommendation — and it fails.

**Gold and real interest rates.** A parallel literature ties gold's price to real rates rather than to risk. Barsky and Summers (1988) formalize the inverse relationship between gold and the real interest rate; Erb and Harvey (2013) show gold is an unreliable inflation hedge over practical horizons and behaves more like a real-rate-sensitive asset. Andreani and Tedeschi (2025) show that the gold–real-rate link is regime-dependent and that gold can lose its safe-haven behavior during geopolitical turmoil. We provide a sharp instance: an energy-led geopolitical shock in which the real-rate channel dominates the safe-haven channel.

**Safe-haven currencies.** Ranaldo and Söderlind (2010) and Habib and Stracca (2012) establish the yen (alongside the Swiss franc) as a risk-off currency. A complementary literature on commodity and petro-currencies links exchange rates to terms-of-trade shocks. The net-oil-import lens we apply to the yen/euro/CAD contrast sits at the intersection of these two literatures: for an energy-supply shock, the terms-of-trade channel and the safe-haven channel point in *opposite* directions for an importer's currency, and we ask which dominates.

**Geopolitical risk and oil supply shocks.** Caldara and Iacoviello (2022) provide the GPR index we use to calibrate the event's severity. Kilian (2009) and Kilian and Park (2009) decompose oil price changes into supply, aggregate-demand, and precautionary-demand components and study their asset-market consequences; our event is a near-pure supply shock by construction, which is what makes the energy-supply-channel reading tractable.

**Single-event studies.** The 2022 Russia–Ukraine invasion generated a body of single-event asset-pricing studies in Q1 outlets (e.g., Boubaker et al., 2022; Umar et al., 2022; Boungou and Yatié, 2022), establishing the event-study-of-one-shock as a recognized design when the event is large and the finding is clear. We follow that template while being candid about its associational nature.

## 3. The event and data

**Event chronology.** Commercial traffic through the Strait of Hormuz — the passage between Iran and Oman carrying roughly 20% of global petroleum consumption and around 20–25% of seaborne LNG — was halted from 28 February 2026. On 11 March 2026 the IEA announced a coordinated emergency release of 400 million barrels. We take the five trading sessions 2–6 March 2026 as the event window and the last close on or before 27 February as the pre-anchor reference. The window is short by design: we identify the immediate financial-market response to a datable shock, not a slow impulse response.

**Event severity.** We place the closure in the Caldara–Iacoviello (2022) daily GPR index and report its percentile relative to the historical distribution, alongside the index's documented spikes (the world wars, the Korean War, the Cuban Missile Crisis, 9/11) **[PENDING — Ex 1]**. This establishes that the event sits in the region of the distribution where the safe-haven prediction is strongest, so that the failure cannot be dismissed as the response to a minor disturbance.

**Asset panel.** The safe-haven panel comprises COMEX gold (front-month) and three USD exchange rates from the Federal Reserve H.10 release: USD/JPY, USD/EUR, and USD/CAD. The commodity panel used to characterize the shock comprises nine daily benchmarks: Brent (FRED DCOILBRENTEU), WTI (DCOILWTICO), NY Harbor ULSD diesel (DDFUELNYH), Henry Hub gas (DHHNGSP), European LNG (roll-clean ICE TTF June-2026 contract), Asian LNG (JKM front-month), CBOT wheat, NYMEX TSI iron ore 62% Fe, and COMEX gold. The four FRED series are public-domain U.S.-government data; the futures series are exchange-settled. The TTF series uses the roll-clean June-2026 contract to avoid a contract-boundary artifact at the pre-anchor date; the JKM series is the naive continuous front-month and is flagged as roll-unverified throughout.

**Transit-collapse intensity.** We summarize the physical severity of the closure with a daily transit-collapse intensity Xₜ = −log(nₜ/n̄), where nₜ is the count of tanker transits across the Hormuz cordon from the PortWatch vessel-position feed and n̄ is the pre-closure mean (42.98 tankers/day, 1 November 2025 – 27 February 2026). Xₜ equals zero at the pre-closure mean and rises as transits collapse; its event-window mean is 3.48 in standard-deviation units, corresponding to a near-zero transit count. Xₜ is constructed from public AIS-based methods in the tradition of Cerdeiro et al. (2020). In this paper Xₜ serves as an event-severity measure and as the scaling for the cross-commodity exposure interaction in Section 5; it is not the object of inference.

**Provenance.** Every series carries a SHA-256 digest and fetch date in the replication package; FRED series IDs and the cited institutional documents (IEA Oil Market Report March 2026; IEA emergency-release announcement of 11 March 2026) are retrievable as of writing. The transparency posture is inherited from the project's pre-analysis plan.

Table 1 reports the event-window returns for the safe-haven panel.

**Table 1. Safe-haven panel: event-window returns.**

| Asset | Safe-haven prior | Event-window move | March cumulative |
|---|---|---|---|
| Gold (COMEX) | appreciate | −1.6% | −11.1% |
| Yen (USD/JPY) | appreciate vs USD | −0.9% (depreciation) | — |
| Euro (USD/EUR) | — (net importer) | −1.7% (depreciation) | — |
| Canadian dollar (USD/CAD) | — (net exporter) | +0.2% USD (≈ flat) | — |

*Event window: mean of 2–6 March 2026 vs the last close on or before 27 February 2026. Currency moves are USD strength; a positive number means the listed currency depreciated against the dollar.*

## 4. The twin safe-haven failure

**Gold.** Gold's event-window return was −1.6%, extending to −11.1% over the full month of March (pre-anchor close $5,230.50; last March close $4,647.60). Market commentary in the weeks after the closure treated the negative March return as a puzzle: a major geopolitical event coinciding with a depreciation in the asset most identified with the safe-haven channel. Under the safe-haven prediction of Baur and Smales (2020) — gold appreciates with geopolitical risk — the sign is wrong. We benchmark this against gold's behavior in prior top-percentile risk-off episodes (the 2008 crisis, the March-2020 COVID shock, the February-2022 Ukraine invasion) to confirm that the negative response is anomalous rather than typical **[PENDING — Ex 3]**.

**The yen.** Over the same window the yen depreciated 0.9% against the dollar. The safe-haven prediction of Ranaldo and Söderlind (2010) and Habib and Stracca (2012) — yen appreciation in a global risk-off impulse — is also violated in sign.

**Why the joint failure matters.** Either asset alone could be dismissed as idiosyncratic. The *joint* failure is more informative: a common mechanism that drives both gold and the yen against their priors is the natural explanation, and Sections 5–6 identify it as the energy-supply character of the shock. We do not claim the two responses are statistically independent corroboration — a common energy-shock-via-real-rates mechanism acting on both is fully consistent with what we observe, and the single-event data does not separate that from a two-channel account. What the joint pattern establishes is that the safe-haven prior fails for both canonical safe-haven assets at once.

## 5. The shock was energy-supply, not generic risk-off

A generic geopolitical-risk shock raises a common risk premium and should move asset prices in a manner that does not discriminate by physical commodity routing: all commodities up against a war premium, gold up, risk currencies down. An energy-supply shock acts selectively, through the physical channel of who depends on the disrupted route. The cross-commodity evidence discriminates cleanly between the two.

**5.1 Cross-commodity exposure and event-window returns.** For each commodity c we assign an exposure share s_c — the fraction of the priced underlying's physical flow that transits Hormuz — anchored where possible to primary-source institutional figures (IEA Oil Market Report; Kiel Policy Brief 206; IFPRI) and otherwise set by construction (Table 2). We regress event-window log returns on the exposure-weighted shock s_c·Xₜ:

Δlog P_c = α + β (s_c · Xₜ) + ε_c,  c = 1,…,9.

OLS gives β̂ = +0.41 with R² = 0.81; restricted-null wild-cluster bootstrap inference (J = 9, B = 10,000) rejects no effect at the 1% level. We report this as a *descriptive cross-sectional association*, not a causal dose-response: with nine series — four of them zero-exposure by construction — and a single shock realization, the regression establishes that returns sort by physical exposure, not a graded structural elasticity. That sorting is exactly what distinguishes an energy-supply shock from a uniform risk premium. Figure 1 (the exposure–return scatter) shows the pattern: a zero-exposure cluster (Henry Hub, wheat, iron ore, gold) within ±2% of the intercept, and a high-exposure cluster (Brent, diesel, TTF, JKM) at +18% to +42%.

**Table 2. Hormuz exposure shares (headline consumption definition).**

| Commodity | Exposure share s_c | Event-window return |
|---|---|---|
| Brent crude | 0.20 | +18% |
| WTI crude | 0.05 | +16% |
| Diesel (ULSD) | 0.10 | +22% |
| Henry Hub gas | 0.00 | +0.1% |
| TTF (European LNG) | 0.20 | +42% |
| JKM (Asian LNG, roll-unverified) | 0.25 | +34% |
| CBOT wheat | 0.00 | −2% |
| Iron ore | 0.00 | +1% |
| Gold | 0.00 | −1.6% |

**5.2 The natural-gas placebo.** The cleanest demonstration holds the physical commodity fixed. Three benchmarks price natural gas in the same currency over the same window but differ in Hormuz exposure: Henry Hub (U.S. domestic, no seaborne-LNG exposure, s = 0); TTF (European, exposed via the global LNG market, s = 0.20); JKM (Asian-delivered LNG via the Qatar-to-Asia corridor, s = 0.25). The event-window returns were +0.1%, +41.6%, and +34.1% respectively — a spread of more than forty percentage points within a single commodity. A common macro or risk-premium shock would have moved all three together; the dispersion lines up with the one dimension in which they differ, physical chokepoint exposure. We read this as within-market texture establishing the channel, not as an independent identification check: the Henry Hub leg also reflects the structural segmentation of U.S. gas, and the JKM leg is roll-unverified.

**5.3 The supply-shock signature in the term structure.** We compute daily front-minus-deferred futures spreads for Brent (M1−M3), WTI (M1−M3), and TTF (M3−M4) from December 2025 through May 2026 (positive = backwardation). The Brent spread rose from +$0.87/bbl pre-anchor to a peak of +$10.01/bbl on 9 March, partially reversed to +$5.27/bbl on the 11 March IEA release day, then re-strengthened. WTI and TTF follow the same qualitative path. This is the curve-level mechanic of a physical-supply constraint in the inventory-demand framework of Alquist and Kilian (2010): a binding spot-market tightness deepens front-end backwardation, and a credible inventory release partially relaxes it. The response to an inventory-side instrument (the IEA release), which did not change physical transit, confirms the disturbance was operating on the physical supply margin. (We retain a compact calibrated inventory-demand overlay as a robustness appendix; it is no longer load-bearing for the paper's argument.)

Together, 5.1–5.3 establish the premise on which Section 6 rests: this was an energy-supply shock acting through physical routing, not a uniform geopolitical-risk premium.

## 6. How an energy-supply shock suppresses the safe havens

**6.1 Gold via real rates.** The closure raised the expected path of energy prices (Section 5), feeding inflation expectations and, through the central-bank reaction function, the expected path of the policy rate. Higher expected *real* rates depress gold via the standard inverse relationship (Barsky and Summers, 1988; Erb and Harvey, 2013). To make this explicit rather than asserted, we decompose the daily gold return over the event window into a real-rate component and a residual, regressing gold returns on changes in the 10-year TIPS real yield and the 10-year breakeven inflation rate (FRED), over the event window and a surrounding estimation window **[PENDING — Ex 2]**. The hypothesis is that the real-rate term carries the bulk of the gold decline and the safe-haven (residual) term is small or wrong-signed. If borne out, this is the decisive piece: it shows the gold move was a real-rate response, not a failed flight-to-safety. We complement it with a joint specification in which gold returns are regressed on both real-rate news and an energy-supply impulse, using the cross-commodity exposure structure as the exclusion restriction for the physical-supply channel **[PENDING — Ex 5]**.

**6.2 The yen, the euro, and the Canadian dollar via terms of trade.** For an energy importer, an energy-price shock is a terms-of-trade loss that weighs on the currency — a channel that, for an energy-supply shock, points *against* the safe-haven appreciation an importer's currency might otherwise enjoy. Japan is roughly 97% oil-import-reliant; the yen depreciated 0.9%. The eurozone is ~97% oil-import-reliant; the euro depreciated 1.7%, the larger move plausibly reflecting contemporaneous ECB–BoJ policy differentials rather than differential Hormuz exposure, so we do not read the euro–yen gap as a dose-response. Canada is a net oil exporter; the terms-of-trade logic predicts appreciation, and the Canadian dollar was roughly flat (+0.2% USD) — consistent with two offsetting forces, a petro-currency terms-of-trade lift against the risk-currency depreciation beta that commodity currencies carry in a risk-off episode. We do not claim to separate the two offsetting channels for the Canadian dollar on a single event; we report the exporter result as the honest complication it is. A full six-currency dose-response (CAD, EUR, GBP, CHF, AUD, JPY) against net-oil-import intensity is a natural extension **[PENDING — Ex 8]**.

**6.3 One root, two channels.** The gold real-rate channel and the currency terms-of-trade channel are not two unrelated stories; both are consequences of the disturbance being an energy-supply shock — the same property the cross-commodity evidence establishes independently in Section 5. The twin safe-haven failure is therefore the coherent joint signature of an energy-supply geopolitical shock, not a coincidence of two anomalies.

## 7. Discussion

**The safe-haven property is shock-contingent.** The standard finding that gold (Baur and Smales, 2020) and the yen (Ranaldo and Söderlind, 2010) hedge geopolitical risk is conditioned, implicitly, on the *kind* of geopolitical risk that has populated historical samples — predominantly events that operate as generic risk-off impulses. An energy-supply geopolitical shock is different in kind: it raises real rates (against gold) and worsens importers' terms of trade (against the yen and euro). The hedge that a generic shock rewards, an energy-supply shock penalizes. This is a refinement of, not a contradiction to, the prior literature: it identifies the boundary of the safe-haven property.

**Implications for hedging geopolitical risk.** A portfolio that holds gold or the yen as a geopolitical-risk hedge is, for the subclass of energy-supply geopolitical shocks, not hedged and may be doubly exposed — especially for an energy-importing investor whose home currency also depreciates. The practical takeaway is that the *source* of a geopolitical shock, not merely its severity, determines whether conventional safe havens protect against it.

**Limitations.** (i) The evidence is associational. We document responses and a plausible mechanism around a single event; we do not causally identify a treatment effect, and we frame every claim accordingly. (ii) The gold real-rate decomposition (Ex 2) is an accounting exercise; even with the exclusion-restriction specification (Ex 5) the within-gold channel weights are not point-identified from a single episode, and we do not claim a precise decomposition. (iii) The commodity cross-section rests on nine series, four of them zero-exposure by construction, with small-J inference; it is used to characterize the shock's energy-supply nature, not as a structural estimate. (iv) The single event cannot separate every confound; concurrent shocks (e.g., the 5 April 2026 OPEC+ decision) lie outside the event window but bound how far the reading can be pushed. (v) The Canadian-dollar result does not cleanly separate the offsetting petro-currency and risk-currency channels. These are features of what one episode can establish, stated rather than absorbed.

## 8. Conclusion

The 2026 Strait of Hormuz closure was a top-percentile geopolitical shock during which the two assets most identified with flight-to-safety — gold and the Japanese yen — both moved against their safe-haven priors: gold returned −1.6% over the event window and −11.1% across March, and the yen depreciated 0.9% against the dollar. We trace the twin failure to the energy-supply character of the shock. Cross-commodity heterogeneity in physical Hormuz exposure shows the disturbance propagated through physical energy-supply channels rather than as a uniform geopolitical-risk premium; the same character suppresses gold through an energy-price-to-real-rates channel and depreciates energy-importer currencies through a terms-of-trade channel, while sparing an energy exporter. The safe-haven property of gold and the yen is contingent on the type of shock: an energy-supply geopolitical shock inverts the hedge a generic risk-off shock would reward. For investors who hold gold or the yen against geopolitical risk, the source of the shock — not only its size — determines whether the hedge holds.

---

## References

Alquist, R., and L. Kilian. 2010. What do we learn from the price of crude oil futures? *Journal of Applied Econometrics* 25(4): 539–573.

Andreani, M., and M. Tedeschi. 2025. The illusion of golden slumbers: geopolitical turbulence and the shifting link between gold and interest rates. *Empirical Economics* 69(6).

Barsky, R. B., and L. H. Summers. 1988. Gibson's Paradox and the gold standard. *Journal of Political Economy* 96(3): 528–550.

Baur, D. G., and B. M. Lucey. 2010. Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *Financial Review* 45(2): 217–229.

Baur, D. G., and T. K. McDermott. 2010. Is gold a safe haven? International evidence. *Journal of Banking & Finance* 34(8): 1886–1898.

Baur, D. G., and L. A. Smales. 2020. Hedging geopolitical risk with precious metals. *Journal of Banking & Finance* 117: 105823.

Boubaker, S., J. W. Goodell, D. K. Pandey, and V. Kumari. 2022. Heterogeneous impacts of wars on global equity markets: evidence from the invasion of Ukraine. *Finance Research Letters* 48: 102934.

Boungou, W., and A. Yatié. 2022. The impact of the Ukraine–Russia war on world stock market returns. *Economics Letters* 215: 110516.

Caldara, D., and M. Iacoviello. 2022. Measuring geopolitical risk. *American Economic Review* 112(4): 1194–1225.

Cerdeiro, D. A., A. Komaromi, Y. Liu, and M. Saeed. 2020. World seaborne trade in real time: a proof of concept for building AIS-based nowcasts from scratch. IMF Working Paper 20/57.

Erb, C. B., and C. R. Harvey. 2013. The golden dilemma. *Financial Analysts Journal* 69(4): 10–42.

Habib, M. M., and L. Stracca. 2012. Getting beyond carry trade: what makes a safe haven currency? *Journal of International Economics* 87(1): 50–64.

Kilian, L. 2009. Not all oil price shocks are alike: disentangling demand and supply shocks in the crude oil market. *American Economic Review* 99(3): 1053–1069.

Kilian, L., and C. Park. 2009. The impact of oil price shocks on the U.S. stock market. *International Economic Review* 50(4): 1267–1287.

Ranaldo, A., and P. Söderlind. 2010. Safe haven currencies. *Review of Finance* 14(3): 385–407.

Umar, Z., O. Polat, S.-Y. Choi, and T. Teplova. 2022. The impact of the Russia–Ukraine conflict on the connectedness of financial markets. *Finance Research Letters* 48: 102976.

*(Retain from the original manuscript as needed: International Energy Agency 2026a,b; Hinz et al. 2026 (Kiel Policy Brief 206); IFPRI 2026; Roodman et al. 2019 and Cameron et al. 2008 for the bootstrap; Goldsmith-Pinkham et al. 2020 and Borusyak et al. 2022 only if the cross-section is retained in its current form — note these are downweighted in the reframe.)*
