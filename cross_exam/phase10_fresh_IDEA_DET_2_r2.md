# Phase 10 Fresh-Direction Backtest -- IDEA_DET_2 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T12:39:38.801234+00:00_
_Source: determinism_ideas.md_

## Idea title
Prompt-Git — Semantic Cache Invalidation Across Prompt Edits

## Recency sweep
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) GMOS: Grounding Moving Object Segmentation in 3D Space and Time -- http://arxiv.org/abs/2605.30352v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) AdaState: Self-Evolving Anchors for Streaming Video Generation -- http://arxiv.org/abs/2605.30349v1
- (arxiv, 2026) SchGen: PCB Schematic Generation with Semantic-Grounded Code Representations -- http://arxiv.org/abs/2605.30345v1

## Citation verification
- verified: 3 -- ['LMCache', 'VectorQ adaptive semantic caching', 'Langfuse']
- unverified: 0

## Hostile review
## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** The fresh recency sweep surfaces no new direct threat to Prompt-Git's core mechanism. VideoMLA (2605.30351) operates on KV cache compression via low-rank latent projections for video diffusion — a completely orthogonal domain and mechanism (spectral compression ≠ semantic dependency-set invalidation). COMPOSE (2605.30333) uses dependency graphs over formal theorem structures for generation, sharing the word "dependency" but not the mechanism: it conditions generation on a static citation+proof graph, whereas Prompt-Git computes dynamic invalidation sets over a prompt AST via taint analysis. The R1 threats (AttnTrace 2025, MASPrism 2026) remain the closest attackers on the attention-attribution component but still do not address the AST-diff → selective cache invalidation pipeline, which is the actual contribution. No escalation from YELLOW.

**New prior art found:**
- **VideoMLA (2026, 2605.30351):** Low-rank latent KV cache for video diffusion. Reduces per-token KV memory 92.7% via MLA bottleneck. **PARTIAL** — shares "KV cache management" as a topic but mechanism is spectral compression of attention heads, not semantic invalidation of cached artifacts across prompt edits. Different domain, different granularity, different goal.
- **COMPOSE (2026, 2605.30333):** Dual-graph framework conditioning on citation graph + formal theorem dependency graph for future theorem generation. **PARTIAL** — shares "dependency graph" abstraction but over mathematical proof structures for generation, not over prompt AST nodes for cache invalidation. No cache, no invalidation, no prompt editing.

**Mechanism delta still standing:** The core contribution — parse prompt into typed AST, compute minimal dependency sets via static taint (boosted by attention attribution), diff the AST on edit, and selectively invalidate only cache entries whose dep-sets intersect affected nodes — remains unoccupied. No paper in this sweep or from R1 combines AST-level prompt diffing with dependency-aware cache invalidation; the closest works either compress KV caches (VideoMLA), attribute attention for debugging (AttnTrace/MASPrism), or track prompt versions without computing survivability (PromptLayer/Langfuse).
