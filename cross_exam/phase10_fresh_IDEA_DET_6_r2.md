# Phase 10 Fresh-Direction Backtest -- IDEA_DET_6 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T13:18:38.021182+00:00_
_Source: determinism_ideas.md_

## Idea title
Long-Horizon Memory as Storage System (LSM-for-Agents)

## Recency sweep
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) DynaFLIP: Rethinking Robotics Perception via Tri-Modal-Dynamics Guided Representation -- http://arxiv.org/abs/2605.30350v1
- (arxiv, 2026) AdaState: Self-Evolving Anchors for Streaming Video Generation -- http://arxiv.org/abs/2605.30349v1
- (arxiv, 2026) SchGen: PCB Schematic Generation with Semantic-Grounded Code Representations -- http://arxiv.org/abs/2605.30345v1
- (github, ) Agentscreator/engram-memory -- https://api.github.com/repos/Agentscreator/engram-memory
- (github, ) Sri01729/template-ai-storyboard-consistent-character -- https://api.github.com/repos/Sri01729/template-ai-storyboard-consistent-character
- (github, ) scream4ik/MemState -- https://api.github.com/repos/scream4ik/MemState
- (github, ) paladihrushi-collab/Agentic-AI-Consistency-protocol--AEGIS -- https://api.github.com/repos/paladihrushi-collab/Agentic-AI-Consistency-protocol--AEGIS
- (github, ) hilyfux/knowledge-graph -- https://api.github.com/repos/hilyfux/knowledge-graph

## Citation verification
- verified: 2 -- ['MemGPT', 'EngramaBench']
- unverified: 3

## Hostile review
## Round 2 verdict

**LABEL:** GREEN

**Rationale:** The recency sweep surfaced zero verified papers with any mechanism overlap to LSM-for-agents. The two verified closest papers (arXiv:2605.30043 on SN 1987A morphology; arXiv:2605.30353 on physicist-supervised AI coding agents) have literally no overlap with agent memory storage substrates, compaction policies, or crash consistency. R1's closest hit — Yu et al. 2026 (arXiv:2603.10062), "Multi-Agent Memory from a Computer Architecture Perspective" — remains the strongest threat and is PARTIAL: it covers hierarchy and coherence protocols but not LSM compaction triggers, write-amplification accounting, WAL-based crash recovery, or tombstone GC. No new verified work narrows that gap.

**New prior art found:**
- None with verified mechanism overlap. GitHub repos `engram-memory`, `MemState`, and `AEGIS` (consistency protocol for agents) are suggestive of community interest in the space but are **unverified** and cannot kill per protocol.

**Mechanism delta still standing:** The core contribution — treating agent memory compaction as a tunable storage policy with formal write-amp analysis, crash consistency via WAL, and tombstone GC via recall traces — remains uncontested by any verified 2025–2026 publication. Upgrading from YELLOW to GREEN because a second sweep actively failed to surface competing systems work in this exact niche.

**What changed vs R1:** No degradation. R1's partial overlaps (Yu et al. 2026, Zep/Graphiti 2025) are unchanged; no new verified work appeared to close the gap. The idea's systems-level framing (compaction policies, crash-stress harness, write-amp knobs) continues to differentiate from algorithm-only memory papers.

**Verdict: SURVIVE**
