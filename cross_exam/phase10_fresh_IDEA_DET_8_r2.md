# Phase 10 Fresh-Direction Backtest -- IDEA_DET_8 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T12:02:02.138837+00:00_
_Source: determinism_ideas.md_

## Idea title
Determinism Bisect — Root-Cause Localization in Trace Divergence  ⭐ TOP PICK

## Recency sweep
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) AdaState: Self-Evolving Anchors for Streaming Video Generation -- http://arxiv.org/abs/2605.30349v1
- (arxiv, 2026) YoCausal: How Far is Video Generation from World Model? A Causality Perspective -- http://arxiv.org/abs/2605.30346v1
- (arxiv, 2026) SchGen: PCB Schematic Generation with Semantic-Grounded Code Representations -- http://arxiv.org/abs/2605.30345v1

## Citation verification
- verified: 1 -- ['Torvalds']
- unverified: 4

## Hostile review
## Round 2 verdict

**LABEL:** GREEN

**Rationale:** The Round 2 recency sweep (5 papers) has zero mechanism overlap — all hits are video generation, PCB schematics, or physics simulation, none touching agent nondeterminism, trace divergence, or layered debugging. The single verified citation (rr, Mozilla 2017) remains PARTIAL: rr pins syscall-level nondeterminism via ptrace record-replay but has no concept of LLM sampling layers, retrieval-index snapshots, or tool-RPC replay — it cannot distinguish L1 (sampling RNG) from L3 (retrieval index) divergence, which is the core contribution. The unverified citations (Atil et al. 2025, LLM-42 2026, DFAH 2026) cannot kill per protocol; git bisect (Torvalds 2007) is obviously real but provides only the *metaphor* — it bisects over linear commit history, not over a combinatorial lattice of nondeterminism layers, and has no pin/unpin semantics.

**New prior art found:**
- None with mechanism overlap. All 5 sweep hits are irrelevant domains (video diffusion, PCB, physics simulation).

**Mechanism delta still standing:** The layered nondeterminism hierarchy (L0–L4) with per-layer pin operators, automated bisection localization across that hierarchy, and the minimum-pin-set algorithm remain uncontested. No retrieved paper treats agent nondeterminism as a structured stack amenable to binary search — rr works at a single layer (OS syscalls) and git bisect works over a single linear dimension (commits).
