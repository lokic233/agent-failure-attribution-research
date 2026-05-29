# Phase 10 Fresh-Direction Backtest -- IDEA_DET_2 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T12:35:07.604585+00:00_
_Source: determinism_ideas.md_

## Idea title
Prompt-Git — Semantic Cache Invalidation Across Prompt Edits

## Recency sweep
- (s2, 2026) Agent Memory Below the Prompt: Persistent Q4 KV Cache for Multi-Agent LLM Inference on Edge Devices -- https://www.semanticscholar.org/paper/21f7432b421d87313a3d715fc7e1321fd679bd1e
- (s2, 2026) MASPrism: Lightweight Failure Attribution for Multi-Agent Systems Using Prefill-Stage Signals -- https://www.semanticscholar.org/paper/81b752f6111f75911b3a13eff62d5f4f85638fa2
- (s2, 2025) AttnTrace: Contextual Attribution of Prompt Injection and Knowledge Corruption -- https://www.semanticscholar.org/paper/e705134eb7e44fe99ef387209266b6738bb5273b
- (s2, 2026) Context-Aware Intelligent Data Integration Approach: A practical Hybrid Retrieval Agent -- https://www.semanticscholar.org/paper/e2b1b8b1c1f1f5ec16d9499a94af380be699bb7b
- (s2, 2025) DeltaDeno: Zero-Shot Anomaly Generation via Delta-Denoising Attribution -- https://www.semanticscholar.org/paper/746d84590b3b1df27040a4457bf0f09f3421e46b
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) GMOS: Grounding Moving Object Segmentation in 3D Space and Time -- http://arxiv.org/abs/2605.30352v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) AdaState: Self-Evolving Anchors for Streaming Video Generation -- http://arxiv.org/abs/2605.30349v1
- (arxiv, 2026) SchGen: PCB Schematic Generation with Semantic-Grounded Code Representations -- http://arxiv.org/abs/2605.30345v1

## Citation verification
- verified: 3 -- ['LMCache', 'VectorQ adaptive semantic caching', 'Langfuse']
- unverified: 0

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW  
**Rationale:** The closest new threats are AttnTrace 2025 and MASPrism 2026, because they already use prefill/attention-stage signals for contextual attribution over prompt-derived failures, undercutting the claimed novelty of “attention attribution + taint” as the dependency oracle. Agent Memory Below the Prompt 2026 also pressures the systems framing by treating reusable agent state/KV cache as an object below the prompt, but it does not appear to do AST-diff semantic invalidation. COMPOSE 2026 and VideoMLA 2026 are only partial: dependency graphs and KV-cache compression respectively, not prompt-edit cache survival.

**New prior art found:**
- **AttnTrace: Contextual Attribution of Prompt Injection and Knowledge Corruption, 2025** — https://www.semanticscholar.org/paper/e705134eb7e44fe99ef387209266b6738bb5273b  
  **Overlap: PARTIAL.** Uses contextual attribution over prompt/context regions; directly overlaps the proposed attention-attribution dependency mechanism, but not cache invalidation across prompt edits.
- **MASPrism: Lightweight Failure Attribution for Multi-Agent Systems Using Prefill-Stage Signals, 2026** — https://www.semanticscholar.org/paper/81b752f6111f75911b3a13eff62d5f4f85638fa2  
  **Overlap: PARTIAL.** Prefill-stage attribution is mechanistically close to deriving prompt/context responsibility for downstream artifacts; no Git/Bazel-style invalidation model.
- **Agent Memory Below the Prompt: Persistent Q4 KV Cache for Multi-Agent LLM Inference on Edge Devices, 2026** — https://www.semanticscholar.org/paper/21f7432b421d87313a3d715fc7e1321fd679bd1e  
  **Overlap: PARTIAL.** Persistent reusable KV state for agents overlaps the cache-reuse motivation, but appears below-token/cache-layout oriented rather than semantic prompt AST dependency invalidation.
- **COMPOSE: Composing Future Theorems from Citations and Formal Structure, 2026** — http://arxiv.org/abs/2605.30333v1  
  **Overlap: PARTIAL.** Formal dependency graphs overlap the “semantic dependency graph” rhetoric, but domain and artifact are unrelated.
- **VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion, 2026** — http://arxiv.org/abs/2605.30351v1  
  **Overlap: PARTIAL.** KV-cache optimization only; no prompt-edit dependency tracking.

**Mechanism delta still standing:** The standing delta is the end-to-end invalidation rule: parse prompt into typed AST, attach cache artifacts to minimal semantic dependency sets, and selectively preserve artifacts after edits. None of the cited work appears to combine prompt-version control, dependency extraction, and rebuild-style invalidation for agent outputs.
