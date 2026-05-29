# Phase 10 Fresh-Direction Backtest -- IDEA_DET_6 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T13:10:05.202929+00:00_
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
- verified: 1 -- ['MemGPT']
- unverified: 4

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW  
**Rationale:** No verified recency-sweep item fatally anticipates LSM-for-agents. The closest relevant verified work I found is Yu et al. 2026, “Multi-Agent Memory from a Computer Architecture Perspective” (https://arxiv.org/abs/2603.10062), which partially overlaps on memory hierarchy, protocols, and consistency, but not LSM compaction, write amplification, WAL, tombstones, or crash recovery. Zep/Graphiti 2025 (https://arxiv.org/abs/2501.13956) and A-Mem 2025 (https://arxiv.org/abs/2502.12110) partially overlap on long-term agent memory organization/evolution, but still do not kill the storage-policy thesis.

**New prior art found:**
- Yu et al., 2026, “Multi-Agent Memory from a Computer Architecture Perspective” — https://arxiv.org/abs/2603.10062 — **PARTIAL**: frames agent memory as architecture hierarchy and consistency problem; threatens framing novelty, not LSM/storage mechanics.
- Rasmussen et al., 2025, “Zep: A Temporal Knowledge Graph Architecture for Agent Memory” — https://arxiv.org/abs/2501.13956 — **PARTIAL**: temporal KG, episode/semantic/community tiers, LongMemEval; overlaps L2/L3 memory substrate but lacks LSM compaction/write-amp/WAL.
- Xu et al., 2025, “A-Mem: Agentic Memory for LLM Agents” — https://arxiv.org/abs/2502.12110 — **PARTIAL**: dynamic memory linking/evolution; overlaps “memory compaction as semantic update,” but not systems accounting or crash consistency.
- Engram Memory, 2026, “Agent memory platform” — https://github.com/Agentscreator/engram-memory — **PARTIAL**: persistent shared agent memory, audit trail, conflict resolution; no clear LSM policy, write amplification model, or recovery protocol.
- Rosu et al., 2026, SN 1987A outer rings — http://arxiv.org/abs/2605.30043v1 — not mechanism-relevant; verified sweep false positive, not prior art.

**Mechanism delta still standing:** The surviving delta is the explicit LSM storage-policy treatment: leveled/size-tiered/time-windowed compaction, write amplification accounting, WAL-backed crash recovery, tombstone GC, and recovery-time evaluation for agent memory. Verdict is **DOWNGRADE**, not kill: novelty shifts from “memory as systems” to “LSM-style storage policy and durability for agent memory.”
