# Phase 11 Fresh-Direction Backtest -- IDEA_RF_5 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T17:09:42.617858+00:00_
_Source: reframed_round2.md_

## Idea title
Trajectory Specialization with Provable Deopt — A Tracing JIT for LLM Agent Loops

## Recency sweep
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
## Round 1 verdict
**LABEL:** YELLOW

**Rationale:** R2D2 (Huang et al., 2025, https://arxiv.org/abs/2501.12485) is new missed prior art with real mechanism overlap: it stores agent trajectories in a replay buffer graph, reuses/replays routes, applies A* over prior observations, and updates reflective memory from failed trajectories. Mem^p (Fang et al., 2025, https://arxiv.org/abs/2508.06433) is already cited and remains PARTIAL: it distills trajectories into procedural memory with update/correction/deprecation, but has no JIT trace specialization, online divergence detector, rollback, or deopt correctness proof. R2D2 does not prove bounded missed-deopt/false-deopt or serve speculative compiled plans, so it weakens novelty but does not kill the core proof-centered claim.

**New prior art found:**
- R2D2: Remembering, Replaying/Reflecting and Dynamic Decision Making with a Reflective Agentic Memory, 2025, https://arxiv.org/abs/2501.12485 — PARTIAL. Mechanism overlap: replay buffer of prior agent observations/actions, route reconstruction, A*-guided reuse of trajectories, failed-trajectory reflection, and future inference acceleration. Missing: tracing JIT, KL divergence guard, checkpoint rollback, and formal deopt bounds.
- Mem^p: Exploring Agent Procedural Memory, 2025, https://arxiv.org/abs/2508.06433 — PARTIAL. Mechanism overlap: distills past agent trajectories into reusable procedural scripts and dynamically updates/corrects/deprecates them. Missing: speculative execution, deoptimization, online divergence detection, and correctness bounds.
- Changed vs prior rounds: no prior rounds. The main change is that R2D2 must be added to the closest-prior-art section; it is closer than Mem^p on replay/trajectory reuse.

**Mechanism delta still standing:** The only defensible surviving delta is the deoptimization contract: an online guard with explicit false-deopt and missed-deopt bounds plus rollback/replay semantics. The broader “trajectory reuse/specialization from observed agent behavior” framing is no longer cleanly novel after R2D2 and Mem^p.
