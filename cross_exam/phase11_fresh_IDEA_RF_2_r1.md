# Phase 11 Fresh-Direction Backtest -- IDEA_RF_2 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T16:42:22.836569+00:00_
_Source: reframed_round2.md_

## Idea title
OpinionShift — Empirical Measurement of Cross-Boundary Inconsistency Anomalies in Production Agent Trajectories

## Recency sweep
- (openalex, 2026) A Survey of Large Language Models -- https://openalex.org/W4362515116

## Citation verification
- verified: 1 -- ['SOSP']
- unverified: 4

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW  
**Rationale:** New verified recency hits directly attack the “zero direct prior art” rhetoric: SWE-eval (Deng et al., 2026, https://openreview.net/forum?id=aPeeUApKtW) measures coding-agent trajectories for intra/inter-turn logical consistency and tool-utilization information gain, and Bouzenia & Pradel 2025 (https://arxiv.org/abs/2506.18824) empirically studies OpenHands/other SWE-agent thought-action-result trajectories, reasoning coherence, feedback integration, and anti-patterns. These are PARTIAL rather than FATAL because neither instruments LLM/tool/filesystem observer triples with HLCs nor measures distributed-systems-style consistency anomalies. The supplied verified “closest” paper, Convex Hybrid Modeling 2026 (https://arxiv.org/abs/2605.23151), is PARTIAL only in the formal sense requested here; mechanistically it is irrelevant process-control modeling, not agent trajectory measurement.  
**New prior art found:**
- SWE-eval: Trajectory-Enhanced Evaluation for Agentic Issue Resolution, Deng et al. 2026, https://openreview.net/forum?id=aPeeUApKtW — PARTIAL. Mechanism overlap: quantitative trajectory evaluation for SWE agents, including intra-turn/inter-turn logical consistency and tool information gain.
- Understanding Software Engineering Agents: A Study of Thought-Action-Result Trajectories, Bouzenia & Pradel 2025, https://arxiv.org/abs/2506.18824 — PARTIAL. Mechanism overlap: empirical trajectory study over OpenHands/RepairAgent/AutoCodeRover logs, reasoning coherence, feedback integration, action patterns, anti-pattern detection.
- AgentDiagnose: An Open Toolkit for Diagnosing LLM Agent Trajectories, Ou et al. 2025, https://aclanthology.org/2025.emnlp-demos.15/ — PARTIAL. Mechanism overlap: modular diagnostics over agent trajectories, observation reading, self-verification, state-transition timelines, human-aligned trajectory metrics.
- SWE-bench Goes Live!, Zhang et al. 2025, https://arxiv.org/abs/2505.23419 — PARTIAL/weak. Mechanism overlap is mainly benchmark/data recency and agent evaluation, not inconsistency anomaly detection.
**Mechanism delta still standing:** The surviving contribution is narrower: cross-observer consistency anomaly measurement over LLM context, tool results, and filesystem/world state with HLC-style detectors. Round 1 changes the claim from “no one measures real agent trajectory anomalies” to “no one measures this specific distributed-consistency-style anomaly taxonomy in production SWE-agent traces.”
