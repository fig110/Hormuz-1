# Paper 1 — Four-Pillar Contribution Framing

Canonical reference for Introduction, Discussion, Conclusion, and Abstract drafts.
Locked in Session 7.5. All PI-authorship sections must use these as structural backbone.

artifact_id: contribution_framing_pillars
claim_id: contribution_framing_pillars
status: locked
session: 7.5 (Pillar 1 refined in 7.7)

---

## Pillar 1 — A freely-accessible public-data architecture for daily chokepoint econometrics

This paper demonstrates that the IMF PortWatch satellite AIS transit data,
freely accessible at portwatch.imf.org, is sufficient to construct a daily
LP-IV shock instrument for chokepoint events without proprietary maritime
data subscriptions. The instrument construction — converting raw vessel
counts into a log-ratio collapse intensity with a documented baseline and
event window — is fully reproducible from public sources at near-zero
data acquisition cost.

**Scope qualifier (Session 7.7).** All data sources are freely accessible
without subscription; one source (STOXX Europe 600 daily closes) requires
the replicator to perform the acquisition themselves under Yahoo Finance's
terms of use rather than receiving the data directly from this paper's
replication package. The acquisition script and SHA-256 hash of the frozen
2026-05-04 file are published; the CSV itself is not redistributed. Detail
in Appendix A §A.6.

**Draft sentence for Introduction (§1 contribution 1):**
"First, we provide a freely-accessible public-data architecture for daily
chokepoint econometrics, demonstrating that the IMF PortWatch satellite
AIS data is sufficient to construct a daily LP-IV shock instrument without
proprietary maritime data feeds."

**Draft sentence for Abstract:**
"We contribute a freely-accessible public-data architecture for daily
chokepoint econometrics, an eight-chokepoint placebo as a transferable
instrument-validation tool, and a documented amendment audit trail
as a reproducibility template."

---

## Pillar 2 — The eight-chokepoint contemporaneous placebo as instrument validation

The paper introduces the contemporaneous chokepoint comparison — computing
X_t for 18 stable-baseline chokepoints over the same event window and
verifying the 23.6× Hormuz-to-Malacca separation — as a data-driven
instrument validation approach. This placebo does not require prior
assumptions about what routes would be affected; it reads the disruption
specificity directly from the data. The approach is transferable to any
future chokepoint study using PortWatch data.

**Draft sentence for Introduction (§1 contribution 2):**
"Second, we introduce the eight-chokepoint contemporaneous placebo as
a transferable instrument-validation tool, providing data-driven evidence
of geographic specificity without requiring ex-ante route-substitution
assumptions."

---

## Pillar 3 — A two-period response structure as a documented empirical regularity

The extended horizon set (Amendment 8: h ∈ {0,...,30} trading days) reveals
a two-period structure in the Brent IRF: a positive significant response at
h=1 followed by statistically significant negative reversals at h=15 and h=25.
This regularity is documented without causal attribution; it is present across
the four replicated events and warrants structural investigation in future work.
The regularity would not have been visible under the pre-registered PAP horizon
set {0,1,2,5,10}.

**Draft sentence for Introduction (§1 contribution 3):**
"Third, we document a two-period impulse response structure — positive
at one day, reversing at fifteen to twenty-five days — as an empirical
regularity present across four independent chokepoint disruption events,
motivating future structural decomposition."

---

## Pillar 4 — A reproducibility audit trail as a methodological template

The paper documents ten PAP amendments with timestamps, rationale, and
diagnostic motivations. All seed values, fetch dates, SHA256 hashes, and
code commits are committed to the repository. The amendment audit trail
demonstrates how a pre-analysis plan can absorb mid-project diagnostic
findings without compromising scientific integrity, and serves as a
template for reproducible event-study econometrics.

**Draft sentence for Introduction (§1 contribution 4):**
"Fourth, the paper's ten-amendment audit trail — with all seeds, fetch
dates, and SHA256 hashes committed to a public repository — provides a
reproducibility template for event-study econometrics under dynamic
data arrival."
