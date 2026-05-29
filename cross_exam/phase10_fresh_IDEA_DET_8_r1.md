# Phase 10 Fresh-Direction Backtest -- IDEA_DET_8 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T11:54:20.390359+00:00_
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
- verified: 2 -- ['DFAH', 'Torvalds']
- unverified: 3

## Hostile review
## Round 1 verdict

**LABEL:** GREEN

**Rationale:** The recency sweep (2025–2026) returned zero papers with mechanism overlap — all five hits concern video generation, PCB schematics, or physics simulation, none touching agent determinism or trace divergence debugging. The two verified citations (rr, Mozilla 2017; git bisect, Torvalds 2007) have only PARTIAL overlap: rr operates at the syscall/thread level with no awareness of LLM sampling, retrieval indices, or tool-RPC nondeterminism layers; git bisect searches a linear commit history, not a combinatorial pin-set over concurrent nondeterminism sources. No verified work defines a layered nondeterminism hierarchy (L0–L4) specific to agent stacks, and no verified work proposes a minimum-pin-set algorithm for reproduction cost minimization. The idea survives this round cleanly.

**New prior art found:**
- None from recency sweep. All five papers (VideoMLA, AdaState, YoCausal, SchGen, Physics-supervised AI) are domain-irrelevant with zero mechanism overlap to agent trace divergence or deterministic replay.

**Mechanism delta still standing:** The layered agent-nondeterminism hierarchy (fp/kernel → sampling → tool RPC → retrieval → world state) with automated bisect localization and minimum-pin-set computation remains uncontested by any verified prior art. The core novelty — treating agent debugging as a structured search over pinnable nondeterminism sources rather than all-or-nothing replay — has no verified competitor.

**What changed vs prior rounds:** N/A — this is Round 1.
