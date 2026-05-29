# Phase 10 Fresh-Direction Backtest -- IDEA_HW_10 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T12:15:12.382708+00:00_
_Source: hardware_ideas.md_

## Idea title
Serving-Layer Feedback Loops for Agent Runtime Adaptation  ⭐ HotOS-class

## Recency sweep
- (s2, 2026) Continuous Evaluation & Observability for Enterprise AI Agents: A Unified Framework for LLM and ML Systems -- https://www.semanticscholar.org/paper/62181e90207bfeab1f731c5d3c0f49f3a6d48cfe
- (s2, 2025) Large Language Model–Driven Intelligent Observability Frameworks for Serverless Applications in Event-Driven Cloud Architectures -- https://www.semanticscholar.org/paper/96dbe6c0d74a4cb335e898de39b19ed3596cfe62
- (s2, 2025) Learning to Route: A Rule-Driven Agent Framework for Hybrid-Source Retrieval-Augmented Generation -- https://www.semanticscholar.org/paper/74a15eb8074d509aaf3f7ab139ca985fa53a445f
- (s2, 2026) RL-Loop: Reinforcement Learning-Driven Real-Time 5G Slice Control for Connected and Autonomous Mobility Services -- https://www.semanticscholar.org/paper/8b025bf83ae984a3cf3cf3507c95089f2cc81ddb
- (s2, 2026) Governing Technical Debt in Agentic AI Systems -- https://www.semanticscholar.org/paper/5a22fafdab26b565062300115e603ca19708eeda
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) AdaState: Self-Evolving Anchors for Streaming Video Generation -- http://arxiv.org/abs/2605.30349v1
- (arxiv, 2026) SchGen: PCB Schematic Generation with Semantic-Grounded Code Representations -- http://arxiv.org/abs/2605.30345v1
- (arxiv, 2026) REST3D: Reconstructing Physically Stable 3D Scenes from a Single Image -- http://arxiv.org/abs/2605.30338v1

## Citation verification
- verified: 1 -- ['VoltanaLLM']
- unverified: 0

## Hostile review
## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** This sweep failed to surface new papers with direct mechanism overlap to the core claim (streaming per-token inference metadata as a sideband channel consumed by agent runtime for mid-trajectory strategy switching). The "Continuous Evaluation & Observability for Enterprise AI Agents" (2026, S2/62181e90) is the closest hit — it proposes unified observability for agent systems — but its signals flow to human operators and monitoring dashboards, not back into the agent's own decision loop as inline sideband data on the inference stream. The verified citation (COMPOSE, arXiv:2605.30333) is about mathematical theorem generation from citation graphs — zero overlap. The R1 threats (Pie 2025, Autellix 2025, Pythia 2026) remain the primary damage: Pie's inferlets already allow application-defined logic to execute *inside* the serving loop and inspect generation state, which partially subsumes the "expose entropy/spec-accept upward" channel by letting the app reach *downward* instead. That architectural inversion is the strongest counterargument, but it is a different interface contract (co-located code vs. advisory stream metadata), so it does not fully kill the delta.

**New prior art found:**
- **Continuous Evaluation & Observability for Enterprise AI Agents** (2026, S2/62181e90) — unified observability framework for LLM+ML agent systems. Overlap: PARTIAL. Surfaces agent-level metrics for monitoring, but the consumer is an external dashboard/alerting system, not the agent runtime itself making online steering decisions. Does not propose an inference-stream sideband protocol.
- No other papers from this sweep have meaningful mechanism overlap (RL-Loop is 5G control, LLM-Driven Observability targets serverless, Learning to Route is RAG retrieval, COMPOSE is math theorem generation).

**Mechanism delta still standing:** The specific interface — serving engine emitting per-token entropy, speculative-acceptance rate, and contention signals as structured sideband in the response stream, consumed by agent frameworks for online decisions (backtrack, simplify, yield) — remains unimplemented in published work. Pie's inferlets are the nearest threat but operate in the opposite direction (app code injected into serving loop rather than serving metadata streamed to app layer), preserving a meaningful architectural distinction.
