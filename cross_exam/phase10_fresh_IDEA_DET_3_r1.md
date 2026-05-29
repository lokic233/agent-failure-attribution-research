# Phase 10 Fresh-Direction Backtest -- IDEA_DET_3 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T12:41:44.551360+00:00_
_Source: determinism_ideas.md_

## Idea title
CAP-for-Agents — Consistency Model Across LLM ↔ Tool ↔ Filesystem

## Recency sweep
- (s2, 2026) AttriGuard: Defeating Indirect Prompt Injection in LLM Agents via Causal Attribution of Tool Invocations -- https://www.semanticscholar.org/paper/5e636dcdae92a44490fb581572a093ab134ae479
- (s2, 2026) Don't Break the Cache: An Evaluation of Prompt Caching for Long-Horizon Agentic Tasks -- https://www.semanticscholar.org/paper/1bcdd41f57ff183ec338ee3b5fe6f1e3a94ab0b2
- (s2, 2026) AgentSentry: Mitigating Indirect Prompt Injection in LLM Agents via Temporal Causal Diagnostics and Context Purification -- https://www.semanticscholar.org/paper/11026bd51ede707c6c42be9c97b9d0d50d55bed5
- (s2, 2026) CausalArmor: Efficient Indirect Prompt Injection Guardrails via Causal Attribution -- https://www.semanticscholar.org/paper/e7fa118c766a2ff7542d4f7871a77f2f32d184e2
- (s2, 2026) PlanGuard: Defending Agents against Indirect Prompt Injection via Planning-based Consistency Verification -- https://www.semanticscholar.org/paper/60d1a692707848767aba41b5d83205478c191f4d
- (openalex, 2026) A Survey of Large Language Models -- https://openalex.org/W4362515116
- (openalex, 2025) Overview of AI and communication for 6G network: fundamentals, challenges, and future research opportunities -- https://openalex.org/W4409190069
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) DynaFLIP: Rethinking Robotics Perception via Tri-Modal-Dynamics Guided Representation -- http://arxiv.org/abs/2605.30350v1
- (arxiv, 2026) AdaState: Self-Evolving Anchors for Streaming Video Generation -- http://arxiv.org/abs/2605.30349v1
- (arxiv, 2026) YoCausal: How Far is Video Generation from World Model? A Causality Perspective -- http://arxiv.org/abs/2605.30346v1

## Citation verification
- verified: 3 -- ['Inngest', 'Temporal', 'LangChain Deep Agents']
- unverified: 0

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW  
**Rationale:** The strongest new overlap is not COMPOSE 2026, GMOS 2026, or Physics Is All You Need? 2026, which are mechanically irrelevant or only weakly related; all are PARTIAL at most, not fatal. The real pressure comes from 2026 agent-security/caching work: AttriGuard, AgentSentry, CausalArmor, PlanGuard, and Don’t Break the Cache already treat tool invocation history, temporal causality, and prompt/KV caching as first-class agent state, which narrows the claimed novelty. I would downgrade from “new consistency model” to “systems measurement plus runtime semantics for agent crash/retry anomalies” unless the paper proves anomalies that workflow engines and causal-agent monitors cannot express.

**New prior art found:**
- AttriGuard 2026 — https://www.semanticscholar.org/paper/5e636dcdae92a44490fb581572a093ab134ae479 — PARTIAL. Mechanism overlap: causal attribution over tool invocations already models tool calls as causally linked agent events; it does not give FS/DB consistency modes or 2PC.
- AgentSentry 2026 — https://www.semanticscholar.org/paper/11026bd51ede707c6c42be9c97b9d0d50d55bed5 — PARTIAL. Mechanism overlap: temporal causal diagnostics and context purification directly overlap with “model context as observer,” but for security rather than crash/retry consistency.
- CausalArmor 2026 — https://www.semanticscholar.org/paper/e7fa118c766a2ff7542d4f7871a77f2f32d184e2 — PARTIAL. Mechanism overlap: causal attribution guardrails over tool-mediated agent behavior; no formal CAP-style hierarchy or storage overlay.
- PlanGuard 2026 — https://www.semanticscholar.org/paper/60d1a692707848767aba41b5d83205478c191f4d — PARTIAL. Mechanism overlap: planning-based consistency verification for agents; threatening to the “consistency verification” framing, but apparently not about distributed crash semantics.
- Don’t Break the Cache 2026 — https://www.semanticscholar.org/paper/1bcdd41f57ff183ec338ee3b5fe6f1e3a94ab0b2 — PARTIAL. Mechanism overlap: prompt caching in long-horizon agent tasks touches the LLM/KV observer and stale context, but not tool/world commit consistency.
- COMPOSE 2026 — http://arxiv.org/abs/2605.30333 — PARTIAL only by instruction; practically no mechanism overlap.
- GMOS 2026 — http://arxiv.org/abs/2605.30352 — PARTIAL only by instruction; practically no mechanism overlap.
- Physics Is All You Need? 2026 — http://arxiv.org/abs/2605.30353 — PARTIAL. Mechanism overlap is empirical agent reliability across sessions/changelogs, not a consistency runtime.

**Mechanism delta still standing:** The surviving delta is the specific tri-observer consistency model spanning model context, tool runtime log, and filesystem/world state, plus crash/retry injection evidence on SWE-Bench agents. It only survives if the paper demonstrates concrete anomalies missed by Temporal-style workflow durability and by causal-agent security monitors.
