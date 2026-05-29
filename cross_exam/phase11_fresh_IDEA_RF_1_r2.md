# Phase 11 Fresh-Direction Backtest -- IDEA_RF_1 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T16:32:15.685375+00:00_
_Source: reframed_round2.md_

## Idea title
Decoder Telemetry Sidechannel — A Wire-Format + Two Provably-Bounded Feedback Policies

## Recency sweep
- (s2, 2025) SPIRe: Boosting LLM Inference Throughput with Speculative Decoding -- https://www.semanticscholar.org/paper/3100859c4e405e7ecabc5c04e7584bd84dffb6fc
- (s2, 2026) Architecture Design and Performance Optimization of Low-Code Platforms for Power Grid Operation Scenarios -- https://www.semanticscholar.org/paper/b43046f6f8341a329c46c11603a9ff218ed1afba
- (s2, 2026) Coupled Control, Structured Memory, and Verifiable Action in Agentic AI (SCRAT -- Stochastic Control with Retrieval and Auditable Trajectories): A Comparative Perspective from Squirrel Locomotion and Scatter-Hoarding -- https://www.semanticscholar.org/paper/f2a2b8017277b6acd90445e791d3a64820be2685
- (s2, 2026) Token-Budget-Aware Pool Routing for Cost-Efficient LLM Inference -- https://www.semanticscholar.org/paper/d563cd455fddcbfbd94fcc927886ad62921e7856
- (s2, 2025) SpecRouter: Adaptive Routing for Multi-Level Speculative Decoding in Large Language Models -- https://www.semanticscholar.org/paper/2816cd3f4110879db2babc6889bd3dc70bcddb15

## Citation verification
- verified: 0 -- []
- unverified: 2

## Hostile review
## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** HOLD from R1. The recency sweep surfaces two additional papers — SPIRe (2025) and SpecRouter (2025) — that demonstrate adaptive closed-loop policies over speculative-decoding signals (acceptance rates, draft-target divergence) *inside* the serving system, further crowding the policy-design half of the contribution. Neither exposes a wire protocol nor proves regret bounds, so neither is individually FATAL, but together with R1's Certified Self-Consistency (Hoeffding-type stopping with concentration guarantees) and llm-d (KV-cache state exposed for scheduling), the claimed "empty intersection" is under increasing pressure. Policy 2's Hoeffding-bound stopping rule remains partially subsumed by Certified Self-Consistency's adaptive stopping with finite-sample guarantees. The exposed-wire-format half still has no direct competitor, but the formal-bounds half is no longer as cleanly novel as claimed.

**New prior art found:**
- **SPIRe (2025)** — https://www.semanticscholar.org/paper/3100859c4e405e7ecabc5c04e7584bd84dffb6fc — Adaptive speculative decoding with throughput-aware acceptance/rejection policies. PARTIAL overlap: uses the same decode-time signals (speculation acceptance, draft-target divergence) the idea proposes to expose, but keeps them internal to the serving runtime. No wire protocol, no formal regret bounds.
- **SpecRouter (2025)** — https://www.semanticscholar.org/paper/2816cd3f4110879db2babc6889bd3dc70bcddb15 — Adaptive multi-level routing across speculation strategies using runtime acceptance metrics. PARTIAL overlap: closed-loop policy over speculation signals, but routing-level (which draft model to use), not per-token sideband. No exposed protocol, no regret proofs.
- **Token-Budget-Aware Pool Routing (2026)** — https://www.semanticscholar.org/paper/d563cd455fddcbfbd94fcc927886ad62921e7856 — Budget-aware routing for inference cost. PARTIAL overlap with "rollout budgeting" framing, but operates at pool-routing granularity, not per-decode-step. No formal regret analysis against an oracle policy.

**Mechanism delta still standing:** The *exposed wire-format protocol* (per-token sideband in SSE) remains unclaimed by any verified prior art. However, the *formal policy bounds* contribution is narrowing: Policy 2's Hoeffding stopping rule collides with Certified Self-Consistency (R1), and the signals feeding both policies (acceptance rate, KV pressure, entropy) are now shown to be actively used for internal adaptation by SPIRe and SpecRouter — the novelty reduces to *exporting* them plus the Lyapunov argument for Policy 1, which remains the strongest surviving element.
