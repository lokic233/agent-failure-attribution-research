# Phase 10 Fresh-Direction Backtest -- IDEA_DET_3 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T12:46:22.575649+00:00_
_Source: determinism_ideas.md_

## Idea title
CAP-for-Agents — Consistency Model Across LLM ↔ Tool ↔ Filesystem

## Recency sweep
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
## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** This round's recency sweep surfaced zero mechanistic competitors to the core contribution (formal consistency hierarchy with HLC across Model/Tool/World observers). The closest paper, "Physics Is All You Need?" (2605.30353, Nguyen 2026), empirically documents exactly the class of multi-session agent state failures that CAP-for-Agents claims to address — the agent burned 33/57 sessions stuck in a wrong branch it couldn't re-evaluate, and the authors prescribe "shared changelogs across sessions" as a fix — but this is ad-hoc supervision methodology, not a consistency model. It strengthens the *motivation* for the idea without threatening the *mechanism*. The R1 threats (AttriGuard, CausalArmor, PlanGuard, "Don't Break the Cache" treating tool invocation history and KV state as first-class) remain the real pressure and are unresolved.

**New prior art found:**
- **"Physics Is All You Need?" (Nguyen, 2026, arXiv:2605.30353)** — Documents N=1 case study where an AI coding agent exhibits exactly the "phantom state" failures CAP-for-Agents targets: stalled exploration across 33 sessions due to inability to reconcile model-internal beliefs with world state, plus a fudge-factor correction that passed oracle tests but "corresponded to no quantity in the theory." Prescribes changelogs and diverse-parameter testing as mitigations. **PARTIAL** — validates the problem but proposes no formal consistency model, no HLC, no overlayfs, no consistency API. Motivational overlap only.
- COMPOSE (2605.30333), GMOS (2605.30352), VideoMLA (2605.30351), DynaFLIP, AdaState, YoCausal, 6G survey — all mechanistically irrelevant to agent consistency.

**Mechanism delta still standing:** The formal three-observer consistency hierarchy (Strong/Bounded-Stale/Causal) with HLC-stamped (prompt, tool-call, world-state) triples and content-addressed FS overlays remains unclaimed. No paper in this sweep or from R1 combines a CAP-style impossibility framing with an implementable runtime shim that spans the model's KV context as a first-class observer alongside tool and filesystem state.
