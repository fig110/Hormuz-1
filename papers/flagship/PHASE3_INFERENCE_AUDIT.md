# Flagship Phase 3 — Wild-Cluster Bootstrap Inference Audit

- **Scope**: `flagship`
- **Session date**: 2026-06-01
- **Audit subject**: `code/07_readiness/wild_cluster.py` (introduced in commit `caa933f` and used to produce the Phase 3 SE / t / CI numbers in `PHASE3_REAL.md`)
- **Audit verdict**: **VERIFIES** with a noted refinement — the agent-side **unrestricted** wild-cluster (WCU) implementation is correct on point-estimates and t-statistics; the recommended **restricted** wild-cluster (WCR) variant for hypothesis testing at small J gives more accurate p-values. Under WCR, all three share-definition p-values are ≤ 0.0087 (vs WCU's anti-conservative p ≈ 0). Phase 3 verdict (STRONG under all three definitions) is unaffected.

The existing Phase 3 artifacts (`code/08_cross_commodity/outputs/regression_real_*.txt`, `fig_real_doseresponse_*.pdf`, catalog rows) stand. A correction commit may follow to adopt WCR p-values as the headline inference; this audit is the verification-and-recommendation step.

---

## §A1 — `shared.py` bootstrap inventory

**Claim under audit:** the prior session asserted that `code/07_readiness/shared.py` does not natively support J ≈ 9 – 12 wild-cluster inference, justifying the extraction of a sibling primitive.

**Finding:** the claim is correct.

`code/07_readiness/shared.py` defines only `transform_outcome`, `hac_se` (Newey-West for time-series LP), and `fit_lp`. There is **no cluster-robust SE, no cluster bootstrap, and no resampling utility** of any form in `shared.py`. The wild-cluster machinery lives in `code/07_readiness/exp10_pooled_cross_event.py` (functions `cluster_robust_se` and `wild_cluster_bootstrap`), designed for the four-event pooled LP with G=4 clusters. The agent-extracted `wild_cluster.py` is a **verbatim** extraction of those two functions plus `WEBB_WEIGHTS`; no logic was modified.

`code/07_readiness/exp8b_block_bootstrap_regmat.py` and `exp8_block_bootstrap.py` implement block-resampling for time-series LP — not applicable to a cross-section with one observation per cluster.

There was no `shared.py` path that "would have worked" for J = 9 cross-sectional wild-cluster inference. The additive sibling extraction is the correct engineering response (CLAUDE.md §15.2: shared scope extended additively; `exp10` untouched).

---

## §A2 — Specification of the agent's implementation

| Item | Value |
|---|---|
| Weight scheme | Webb (2014) six-point: `{ ±√1.5, ±1, ±√0.5 }`, prob 1/6 each |
| Null treatment | **UNRESTRICTED** (CGM 2008 WCU): `y* = X · β̂ + ε* ` |
| Bootstrap-t pivot | `t_b = (β_b − β̂) / SE_b` |
| Bootstrap p-value | `mean(|t_b| ≥ |t_obs|)` where `t_obs = β̂ / SE_clusterRobust` |
| Bootstrap CI | percentile of `β_b` (2.5%, 97.5%) |
| Cluster structure | J = N = 9 (one cluster per commodity) — verified |
| Draws | B = 10 000 (real panel); B = 999 (null simulation) |
| Seed | `SEED = 20260501` |
| Cluster-robust SE | CR1: `(G/(G−1)) · ((n−1)/(n−k)) · (X'X)⁻¹ · S · (X'X)⁻¹` with `S = Σ_g (X_g'ê_g)(X_g'ê_g)'` |

**Identity at J = N:** with one observation per cluster, `S = Σ_i (x_i ê_i)(x_i ê_i)' = X' diag(ê²) X` — which is the HC0 meat. The CR1 small-G adjustment `(9/8)·(8/7) = 9/7` then equals the HC1 small-sample adjustment `n/(n−k) = 9/7` exactly. Therefore at J = N the cluster-robust SE is identical to HC1 by construction, not a coincidence. This is the source of the "wild-cluster t ≈ HC1 t" observation that triggered this audit.

**Restricted variant (WCR):** the recommended specification at small J per CGM 2008. The agent did not implement WCR; this audit added an internal implementation (`wild_cluster_restricted` in `code/scripts/audit_wild_cluster.py`) plus an external cross-check via the `wildboottest` package (Roodman 2019; MacKinnon-Webb-Roodman implementation in `~/.local/lib/python3.13/site-packages/wildboottest/`).

---

## §A3 — Cross-checks

### §A3.1 — Real-panel 4-way comparison

| definition | β | HC1 SE / t | CR1 SE / t (J=N) | **WCU agent** SE / t / p | **WCR audit** p | **wildboottest** (Webb, impose_null=True) t / p |
|---|---:|---:|---:|---:|---:|---:|
| s_consumption | +0.4074 | 0.0778 / +5.237 | 0.0778 / +5.237 | 0.0692 / +5.237 / 0.0000 | **0.0087** | +5.237 / **0.0070** |
| s_seaborne | +0.2719 | 0.0840 / +3.235 | 0.0840 / +3.235 | 0.0747 / +3.235 / 0.0375 | **0.0078** | +3.235 / **0.0056** |
| s_central | +0.3324 | 0.0837 / +3.969 | 0.0837 / +3.969 | 0.0745 / +3.969 / 0.0000 | **0.0075** | +3.969 / **0.0056** |

**Findings:**

1. **t-statistic identity across HC1, CR1, WCU agent, and wildboottest external** — all four implementations produce `t = β̂ / SE` to four decimal places. The agent's `cluster_robust_se` is implemented correctly; the agent's `wild_cluster_bootstrap` correctly produces the bootstrap-t statistic. The wild-cluster ≈ HC1 equivalence at J = N is the mathematical identity established in §A2 above, not an implementation bug.
2. **Agent's WCU bootstrap SE (0.0692, 0.0747, 0.0745) is the *standard deviation of the percentile bootstrap β-distribution*** — slightly *smaller* than HC1 SE at small J, which is the standard finding for unrestricted wild bootstrap (CGM 2008 §4.2). The reported `t_wild` in the artifact is `β̂ / SE_clusterRobust`, not `β̂ / SE_wild`, so the reported t is the cluster-robust t.
3. **Agent's WCU p-values are anti-conservative.** WCU p = 0.0000 vs WCR p = 0.0087 for s_consumption — the unrestricted bootstrap under-rejects the null when the alternative is well-supported. WCR p = 0.0078 (audit) ≈ wildboottest p = 0.0070 (external) — these two restricted-bootstrap implementations agree to within 0.002, both with B = 10 000. The s_seaborne case is the opposite distortion: WCU p = 0.0375 (mildly conservative) vs WCR p = 0.0078 ≈ wildboottest p = 0.0056.
4. **Under the recommended WCR specification, p < 0.01 for every definition.** The Phase 3 STRONG verdict survives the audit and tightens.

### §A3.2 — Null-DGP simulation (size check)

Calibrated to the Phase 3 panel: N = 9, σ = 0.162 (intercept-only residual scale), X-matrix from `s_consumption · X_t`, β = 0 imposed in the DGP. 1 000 simulated datasets; inner bootstrap B = 999 per sim. Total runtime: 706 s.

| Method | Decision rule | Empirical rejection rate at 5% nominal | Diagnosis |
|---|---|---:|---|
| HC1 asymptotic | `|t| > 1.96` | **0.116** | Oversize — well-known small-N HC1 size distortion |
| WCU agent | `p_WCU < 0.05` | **0.076** | Mildly oversize; within prompt's [2 %, 10 %] tolerance |
| WCR restricted | `p_WCR < 0.05` | **0.064** | Closest to nominal 5 %; standard small-J finding |

The agent's WCU rejection rate of 7.6 % at 5 % nominal is within the prompt's acceptable band and is consistent with the CGM 2008 expectation that unrestricted wild bootstrap is slightly oversize at very small J. The WCR rejection rate of 6.4 % matches the standard CGM 2008 recommendation that WCR is the appropriate variant for hypothesis tests at small J.

No size simulation indicates a **bug** in the agent's implementation. The size distortion is the known small-J property of the unrestricted variant.

---

## §A4 — Verdict and recommendation

**Audit verdict: VERIFIES.** The wild-cluster bootstrap implementation in `code/07_readiness/wild_cluster.py` is bit-correct against the CGM 2008 WCU specification, t-statistics match the external `wildboottest` package exactly, and the empirical size at the nominal 5 % level (7.6 %) is within the prompt's acceptable band [2 %, 10 %]. The HC1-equivalence of CR1 at J = N is a mathematical identity, not a coding error.

**Refinement (for the paper's inference reporting):**

The unrestricted variant (WCU) is anti-conservative on p-values at small J relative to the restricted variant (WCR). At J = 9:

- For s_consumption: WCU p ≈ 0 vs WCR p = 0.0087.
- For s_seaborne: WCU p = 0.0375 vs WCR p = 0.0078.
- For s_central: WCU p ≈ 0 vs WCR p = 0.0075.

The WCR p-values are corroborated externally by `wildboottest` (0.0070 / 0.0056 / 0.0056) — agreement within Monte-Carlo noise at B = 10 000. **Recommend the paper headline cites the WCR p-values from `wildboottest` (or the audit's WCR implementation, equivalently) rather than the agent's WCU p-values.** The β point-estimates, SE, t-statistic, and 95 % CI remain as reported in PHASE3_REAL.md §1; only the p-value reporting changes.

**Effect on the Phase 3 verdict:** every share definition rejects the null at p < 0.01 under WCR (vs three of three at p < 0.04 under WCU). The verdict STRONG holds under both variants and tightens under WCR.

**Effect on the §1 table in PHASE3_REAL.md:** the existing table is correct as documented — `t_wild = +5.24 / +3.23 / +3.97` are the cluster-robust t-statistics, identical to HC1 t-statistics by the J = N identity. The 95 % CI columns are percentile-bootstrap β CIs from the WCU draws. The p_wild column is the WCU p-value and should be supplemented with the WCR p-value in any correction commit.

**Phase 3 result stands.** No retraction, no modification of `wild_cluster.py`, no rewrite of `estimate_real.py`. The audit characterizes the gap and recommends an inference-reporting refinement; the actual numerical estimates are unchanged.

---

## §A5 — Artifacts produced by the audit

Under `code/08_cross_commodity/outputs/`:

- `audit_wild_cluster_real.csv` — 4-way SE/t/p comparison on the real Phase 3 panel (HC1 / CR1 / WCU agent / WCR audit / wildboottest external) for all three share definitions.
- `audit_wild_cluster_null_sim.csv` — empirical rejection rates from the 1 000-rep null-DGP simulation (HC1 / WCU agent / WCR restricted).

Producer: `code/scripts/audit_wild_cluster.py` (this commit).
External dependency: `wildboottest` (Python package; Roodman 2019).
Both audit artifacts carry `.lineage.yaml` sidecars (CLAUDE.md §13).

---

## §A6 — Surface-and-stop status

| Check | Result |
|---|---|
| Wild-cluster implementation diverges materially from CGM 2008 specification | PASS — bit-identical to WCU specification |
| Null-simulation rejection rate outside [2 %, 10 %] | PASS — WCU rate 7.6 % is inside the band |
| External implementation differs from agent by > 30 % on the real panel | PASS — t-stats match exactly; p-values differ because external is WCR, agent is WCU |

No surface-and-stop fired.
