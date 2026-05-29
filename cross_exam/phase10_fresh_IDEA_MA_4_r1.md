# Phase 10 Fresh-Direction Backtest -- IDEA_MA_4 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T12:21:13.383684+00:00_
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
## Round 1 verdict
**LABEL:** RED

**Rationale:** The core mechanism is no longer a fresh systems idea: llm-d’s 2025 KV-cache-aware routing already maintains a near-real-time global KV-block locality index from vLLM create/evict events and exposes pod scores to a scheduler, which is basically the proposed `(agent, worker) -> cache_warmth` feedback loop minus the MQ packaging. SAGA 2026 is PARTIAL, but llm-d 2025 is close to FATAL because it also contrasts random/load/session scheduling with precise prefix-cache-aware scheduling and explicitly discusses queue/waiting behavior. Mooncake 2024 and LMCache 2025 are PARTIAL: they establish KV-cache-centric serving, offload, reuse, and orchestration, though not broker-level pub/sub routing.

**New prior art found:**
- **llm-d KV-Cache / KV-cache-aware routing, 2025** — https://github.com/llm-d/llm-d-kv-cache and https://llm-d.ai/blog/kvcache-wins-you-can-see  
  **FATAL overlap:** vLLM `KVEvents` for created/evicted blocks, global cache locality index, scheduler scoring of pods for a prompt, load-aware vs prefix-aware routing, and cache-thrashing avoidance.
- **Pythia: Exploiting Workflow Predictability for Efficient Agent-Native LLM Serving, 2026** — https://arxiv.org/abs/2604.25899  
  **PARTIAL overlap:** multi-agent serving layer exploits workflow semantics, production traces cite low prefix hit rate and queuing delays, but assumes more structured topology than arbitrary pub/sub.
- **HexAGenT, 2026** — https://arxiv.org/abs/2605.16637  
  **PARTIAL overlap:** online-revealed agent workflows, KV-cache requirements, queue priority, prefill/decode placement, and heterogeneous serving. Strongly attacks “serving-aware scheduling for agents,” less MQ-specific.
- **GraphFlow, 2026** — https://arxiv.org/abs/2605.22566  
  **PARTIAL overlap:** agent workflow state management explicitly uses workflow structure to manage KV caches and reduce redundant serving work.
- **FATE, 2026** — https://arxiv.org/abs/2605.07238  
  **PARTIAL overlap:** scheduler preserves future execution state including prefix reuse, locality, and queue/placement costs.
- **GoodServe, 2026** — https://arxiv.org/abs/2605.16867  
  **PARTIAL overlap:** agentic inference routing using request/resource-side status and runtime migration, but targets goodput/SLOs over heterogeneous GPUs rather than cache-affinity identity routing.
- **Verified cited overlap:** SAGA 2026 PARTIAL; Mooncake 2024 PARTIAL; LMCache 2025 PARTIAL; Confluent Streaming Agents 2025 PARTIAL/weak systems overlap.

**Mechanism delta still standing:** The remaining delta is the MQ abstraction: treating `agent_id` as the broker routing key for dynamic pub/sub, plus broker-side batching of messages for the same agent/worker. That is a useful integration story, but after llm-d it is not enough for a top systems-paper thesis unless backed by a real production trace showing MQ semantics create new optimization opportunities that prompt-level KV-aware routers cannot already exploit.
