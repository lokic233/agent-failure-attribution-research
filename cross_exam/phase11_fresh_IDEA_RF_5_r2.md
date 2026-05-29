# Phase 11 Fresh-Direction Backtest -- IDEA_RF_5 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T17:13:21.708046+00:00_
_Source: reframed_round2.md_

## Idea title
Trajectory Specialization with Provable Deopt — A Tracing JIT for LLM Agent Loops

## Recency sweep
- (s2, 2025) Selective visual memory replay with self-evaluation in cognitive robots based on global workspace framework -- https://www.semanticscholar.org/paper/217a55770363968c70bdf0e6b53b7e0676983ed6
- (s2, 2025) Utility-Driven Selective Memory for Reinforcement Learning: A Biologically Inspired Replay Framework -- https://www.semanticscholar.org/paper/05c14833b7cee3408bf72d25cf0bee2c4b0d70b0
- (s2, 2026) FeDMRA: Federated Incremental Learning with Dynamic Memory Replay Allocation -- https://www.semanticscholar.org/paper/d8e43c66397c24a6f832de8fbf7fa15ab66ce5d6
- (s2, 2026) AgentHER: Hindsight Experience Replay for LLM Agent Trajectory Relabeling -- https://www.semanticscholar.org/paper/fecb98bd0000d667ac1097e7e04c60ff6dbf15e4
- (s2, 2026) Writer-R1: Enhancing Generative Writing in LLMs via Memory-augmented Replay Policy Optimization -- https://www.semanticscholar.org/paper/e5a0ffab2906ff55ad17f6e1db89b218bfd60deb
- (openalex, 2025) R2D2: Remembering, Replaying and Dynamic Decision Making with a Reflective Agentic Memory -- https://openalex.org/W4412889739
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) SchGen: PCB Schematic Generation with Semantic-Grounded Code Representations -- http://arxiv.org/abs/2605.30345v1
- (arxiv, 2026) Unlocking the Working Memory of Large Language Models for Latent Reasoning -- http://arxiv.org/abs/2605.30343v1
- (arxiv, 2026) REST3D: Reconstructing Physically Stable 3D Scenes from a Single Image -- http://arxiv.org/abs/2605.30338v1
- (github, ) chirino/memory-service -- https://api.github.com/repos/chirino/memory-service
- (github, ) Arrmlet/tracecraft -- https://api.github.com/repos/Arrmlet/tracecraft
- (github, ) humblemat810/kogwistar -- https://api.github.com/repos/humblemat810/kogwistar
- (github, ) acailic/agent_debugger -- https://api.github.com/repos/acailic/agent_debugger
- (github, ) ly85206559/memory-path-engine -- https://api.github.com/repos/ly85206559/memory-path-engine

## Citation verification
- verified: 2 -- ['2508.06433', 'ASPLOS']
- unverified: 1

## Hostile review
## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** AgentHER (2026) is new missed prior art that works directly on LLM agent trajectories — it relabels failed trajectories via hindsight experience replay, which is trajectory reuse with a correction mechanism, overlapping the "learn from past agent runs" motivation. However, its mechanism (RL-style relabeling of reward signals on failed trajectories) is fundamentally different from tracing JIT compilation with runtime deopt guards. R2D2 (flagged in R1) remains the closest threat with its trajectory replay buffer graph and A*-based route reuse, but still lacks any compilation step or formal deopt bounds. No paper in this sweep introduces deoptimization correctness proofs or statistical divergence detection with Hoeffding-derived thresholds for agent loops. The formal contribution survives, but the "trajectory reuse for LLM agents" space is getting crowded enough that framing must sharpen the compiler-paper identity hard or reviewers will bucket this with the memory/replay crowd.

**New prior art found:**
- **AgentHER (2026)** — Hindsight Experience Replay for LLM Agent Trajectory Relabeling (https://www.semanticscholar.org/paper/fecb98bd0000d667ac1097e7e04c60ff6dbf15e4). Relabels failed agent trajectories into successful ones for reuse. **PARTIAL** — shares trajectory-reuse motivation but mechanism is RL relabeling, not JIT compilation or deopt.
- **Writer-R1 (2026)** — Memory-augmented Replay Policy Optimization (https://www.semanticscholar.org/paper/e5a0ffab2906ff55ad17f6e1db89b218bfd60deb). Memory-augmented RL for LLM writing. **PARTIAL** — different domain (writing), different mechanism (policy optimization), minimal overlap.
- **R2D2 (2025)** — already flagged R1, remains **PARTIAL**: trajectory replay graph with A* reuse but no compilation, no deopt formalism, no correctness bounds.

**Mechanism delta still standing:** Formal deopt correctness proofs (false-deopt ≤ exp(−2nε²) via Hoeffding, missed-deopt bounded analogously) applied to JIT-compiled LLM agent trajectories with runtime KL-divergence detection remain unique across all surveyed work. The growing trajectory-reuse literature (R2D2, Mem^p, AgentHER) makes the positioning harder but none cross into the compiler/formal-methods contribution space.
