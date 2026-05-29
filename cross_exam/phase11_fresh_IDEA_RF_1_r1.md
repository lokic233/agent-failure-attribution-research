# Phase 11 Fresh-Direction Backtest -- IDEA_RF_1 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T16:27:16.972469+00:00_
_Source: reframed_round2.md_

## Idea title
Decoder Telemetry Sidechannel — A Wire-Format + Two Provably-Bounded Feedback Policies

## Recency sweep
[no recent results]

## Citation verification
- verified: 1 -- ['OSDI']
- unverified: 1

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW  
**Rationale:** DOWNGRADE. Certified Self-Consistency, 2025, already gives rollout sampling with finite-sample/anytime concentration guarantees and an adaptive stopping rule, directly colliding with the proposed Hoeffding-bound rollout-budget policy: https://arxiv.org/abs/2510.17472 and https://paulaoak.github.io/certified_self_consistency_website/. llm-d KV-cache aware routing, 2025, exposes server-side KV-cache state to scheduling decisions, weakening the “KV pressure feedback is new” claim, though it is not an application-visible SSE sideband: https://developers.redhat.com/articles/2025/10/07/master-kv-cache-aware-routing-llm-d-efficient-ai-inference and https://llm-d.ai/blog/kvcache-wins-you-can-see. No prior round existed, so this is the first downgrade.

**New prior art found:**
- Certified Self-Consistency: Statistical Guarantees and Test-Time Training for Reliable Reasoning in LLMs, Cordero-Encinar & Duncan, 2025. Overlap: **FATAL** to policy 2 novelty. Mechanism: multiple LLM reasoning rollouts, Hoeffding/Bernstein/martingale concentration, anytime-valid sequential stopping, and entropy-based adaptation for reducing test-time samples.
- llm-d KV-cache aware routing, 2025. Overlap: **PARTIAL**. Mechanism: scheduler uses direct introspection into distributed vLLM KV caches for prefix/cache-aware routing; this is closed-loop KV feedback, but not per-token client-visible SSE telemetry and no regret proof.

**Mechanism delta still standing:** The exposed in-band wire format carrying per-token entropy/speculation/KV telemetry to applications still appears distinct. The full intersection of standardized SSE sideband plus formally bounded client feedback policies is not killed, but the policy-2 “freshness” claim is no longer credible.
