# Phase 10 Fresh-Direction Backtest -- IDEA_MA_4 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T12:26:00.686831+00:00_
_Source: multiagent_coord_ideas.md_

## Idea title
AgentMQ — Serving-Aware Message Queue, Cache-Affinity Routing Not Round-Robin  ⭐ TOP PICK

## Recency sweep
- (openalex, 2026) A Survey of Large Language Models -- https://openalex.org/W4362515116
- (openalex, 2025) Overview of AI and communication for 6G network: fundamentals, challenges, and future research opportunities -- https://openalex.org/W4409190069
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) AdaState: Self-Evolving Anchors for Streaming Video Generation -- http://arxiv.org/abs/2605.30349v1
- (arxiv, 2026) SchGen: PCB Schematic Generation with Semantic-Grounded Code Representations -- http://arxiv.org/abs/2605.30345v1
- (arxiv, 2026) REST3D: Reconstructing Physically Stable 3D Scenes from a Single Image -- http://arxiv.org/abs/2605.30338v1

## Citation verification
- verified: 3 -- ['LMCache prefix routing', 'Confluent Streaming Agents', 'NSDI']
- unverified: 1

## Hostile review
## Round 2 verdict

**LABEL:** RED

**Rationale:** The recency sweep surfaced zero papers with mechanism overlap to AgentMQ — the top-3 "closest" (COMPOSE on math theorem generation, a physicist-supervised coding study, convex hybrid modeling) are entirely off-domain. This means R1's core kill shot stands uncontested: llm-d (2025) already implements the essential feedback loop — real-time KV-block locality index updated from vLLM create/evict events, pod-level scoring, scheduler routing to cache-warm workers — which is the same `(agent, worker) → cache_warmth` table updated by inference-server callbacks that AgentMQ claims as its central contribution. No new evidence emerged to either strengthen or weaken the R1 finding. The surviving delta (agent identity as long-lived routing key, MQ-level batching joined with serving-level batching, dynamic pub/sub vs static DAG) remains real but incremental over llm-d + SAGA, not architectural.

**New prior art found:**
- None from this sweep. All 7 recency-sweep papers and all 3 "closest verified" papers are domain-irrelevant (video generation, 3D reconstruction, PCB schematics, math theorem synthesis, process control modeling). No new MQ-aware inference scheduling, KV-cache routing, or agent-serving co-design work surfaced.

**Mechanism delta still standing:** The claimed delta — agent identity as first-class routing key with conversation continuity across dynamic pub/sub topologies, plus joint MQ+serving batching — remains the only defensible novelty over llm-d's per-request cache-aware routing + SAGA's DAG-atomic scheduling. Whether this delta is a paper or a feature flag on llm-d's existing scheduler remains the central question, and nothing in this round resolved it.
