# Provenance: Alquist & Kilian 2010 (JAE)

- **bibkey**: `alquist_kilian_2010_jae`
- **citation**: Alquist, R., & Kilian, L. (2010). "What do we learn from the price of crude oil futures?" *Journal of Applied Econometrics*, 25(4), 539–573. doi:10.1002/jae.1159.
- **url**: https://onlinelibrary.wiley.com/doi/10.1002/jae.1159
- **secondary_accessible_url**: https://www.bankofcanada.ca/wp-content/uploads/2010/06/alquist.pdf (Bank of Canada Review Spring 2010 — Alquist & Kilian companion summary; restates the same model's load-bearing equations + intuition; publicly accessible)
- **fetch_date**: 2026-06-02
- **snippet**: "convenience yield is the benefit of holding a barrel of oil as inventory"
- **cited_by**: papers/flagship/PHASE5_STRUCTURAL.md, code/09_structural/MODEL_SPEC.md, papers/flagship/PHASE4_TERM_STRUCTURE.md

The JAE version is paywalled (the publisher returned HTTP 402 Payment
Required at fetch time and the umich.edu pre-print mirror has been
migrated behind Shibboleth SSO). The Bank of Canada Review Spring 2026
companion piece (also by Alquist & Kilian) restates the same model's
load-bearing components in a publicly accessible PDF: the
forecast-efficiency regression equation, the convenience-yield
definition (with Considine 1997 anchoring the ≈20% / spot / year
estimate net of interest + storage), the cost-of-carry no-arbitrage
relation, and the precautionary inventory-demand motive driven by
uncertainty about future supply shortfalls. These are the components
the Phase 5 structural overlay borrows; the citation in our work is
to the JAE version (canonical), with the BoC piece as the publicly
verifiable corroboration of the snippet.

Load-bearing components of the AK framework adopted in Phase 5:
1. **Cost-of-carry / no-arbitrage relation**: log-futures price = log-spot + (r + c) · h − ψ, where ψ is the convenience yield (benefit of physical inventory), r is the interest rate, c is the storage cost, h is the horizon. Rearranged: `f_t,h − s_t = (r + c) · h − ψ_t,h`.
2. **Forecast-efficiency regression**: `Δs_{t+h} = α + β · (f_{t,h} − s_t) + ε_{t+h}`; under unbiasedness `α=0, β=1`.
3. **Convenience yield magnitude**: Considine (1997) estimate ≈ 20% of spot annually, net of interest + physical storage.
4. **Precautionary inventory demand**: "an increase in the risk of future availability of oil raises current demand" — uncertainty about supply shortfalls raises current inventory demand, raising spot relative to deferred (backwardation), with the convenience yield ψ as the structural index.
5. **Chokepoint augmentation (this paper)**: Hormuz supply share s_c, transit-collapse intensity X_t, and constraint-binding shadow price λ enter as an additional supply-side parameter that multiplies the precautionary-inventory channel. This is a single notational addition; the AK no-arbitrage condition is preserved.
