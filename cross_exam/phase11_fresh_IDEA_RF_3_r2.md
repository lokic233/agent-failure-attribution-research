# Phase 11 Fresh-Direction Backtest -- IDEA_RF_3 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T17:01:16.075737+00:00_
_Source: reframed_round2.md_

## Idea title
PromptDelta — Provably-Sound Static Taint Analysis for LLM Prompt Edits

## Recency sweep
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) LLMSurgeon: Diagnosing Data Mixture of Large Language Models -- http://arxiv.org/abs/2605.30348v1
- (arxiv, 2026) AdaState: Self-Evolving Anchors for Streaming Video Generation -- http://arxiv.org/abs/2605.30349v1
- (arxiv, 2026) SchGen: PCB Schematic Generation with Semantic-Grounded Code Representations -- http://arxiv.org/abs/2605.30345v1

## Citation verification
- verified: 4 -- ['2502.03771', 'Guo & Engler', 'Chirigati', 'EuroSys']
- unverified: 0

## Hostile review
## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** The fresh recency sweep surfaces zero papers with mechanism overlap — the five new arXiv results (physics simulation, video diffusion KV-cache, LLM data mixture forensics, streaming video generation, PCB schematic codegen) are topically irrelevant to static taint analysis over prompt ASTs. The verified closest papers add nothing new: VectorQ (2502.03771) is already cited in the idea text and operates on *semantic embedding similarity*, not structural taint propagation with a soundness proof — PARTIAL overlap on the caching motivation only, zero overlap on the formal methods contribution. The R1 threats (Xu et al. 2026 taint-for-NL/PL-boundary, Wang et al. 2026 / Cai et al. 2026 agent-level taint tracking) remain the live concern but were not strengthened by this sweep. The core vulnerability is unchanged from R1: the "no known precedent" claim for static taint over prompt structure is weakened but not killed by those 2026 papers, since none offers a soundness theorem for edit-disjoint cache reuse over a typed AST.

**New prior art found:**
- None from this sweep. All five recency-sweep papers are topically disjoint (condensed matter physics, video generation, data auditing, PCB CAD). The two non-VectorQ "verified closest" papers (graphene magnetism, high-dimensional percolation) are retrieval noise with zero relevance.

**Mechanism delta still standing:** The typed prompt-AST with five inference rules, a soundness theorem linking taint-set disjointness to provably-safe cache reuse, and the empirical soundness-vs-hit-rate Pareto measurement remain unoccupied. R1's Xu/Wang/Cai 2026 do taint *tracking* in LLM contexts but none formalizes a reuse-safety guarantee — the proof-based contribution survives, though the framing must now explicitly differentiate from agent-level taint work.
