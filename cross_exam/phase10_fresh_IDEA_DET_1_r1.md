# Phase 10 Fresh-Direction Backtest -- IDEA_DET_1 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T12:29:34.237259+00:00_
_Source: determinism_ideas.md_

## Idea title
Bisimulation Replay — Equivalence Classes for Agent Traces

## Recency sweep
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) SchGen: PCB Schematic Generation with Semantic-Grounded Code Representations -- http://arxiv.org/abs/2605.30345v1
- (arxiv, 2026) REST3D: Reconstructing Physically Stable 3D Scenes from a Single Image -- http://arxiv.org/abs/2605.30338v1
- (arxiv, 2026) Locally Coherent, Globally Incoherent: Bounding Compositional Incoherence in Multi-Component LLM Agents -- http://arxiv.org/abs/2605.30335v1

## Citation verification
- verified: 2 -- ['Khatchadourian,', 'LangGraph time-travel']
- unverified: 0

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW

**Rationale:** DFAH (Khatchadourian, 2026) is PARTIAL: it already attacks determinism/replay measurement for agents, but does not appear to define canonical semantic equivalence classes plus replay-time acceptance/steering. LangGraph time-travel (2024, https://langchain-ai.github.io/langgraph/concepts/time-travel/) is PARTIAL: it gives checkpointed replay/forking of agent state, but not bisimulation-style equivalence over tool calls. Newer 2026 trace/repair work, especially CausalFlow (2026, https://arxiv.org/abs/2605.25338), gets uncomfortably close on structured execution traces and test-time repair, but still repairs failures rather than certifying semantically equivalent reruns.

**New prior art found:**
- CausalFlow: Causal Attribution and Counterfactual Repair for LLM Agent Failures (2026), https://arxiv.org/abs/2605.25338 — PARTIAL overlap: models agent traces as sequential dependent steps, performs step-level counterfactual interventions, and does test-time repair with minimal behavioral drift.
- AIRGuard: Guarding Agent Actions with Runtime Authority Control (2026), https://arxiv.org/abs/2605.28914 — PARTIAL overlap: normalizes heterogeneous tool calls and enforces action-time decisions before execution; overlaps with canonical tool-action signatures but for safety authorization, not replay equivalence.
- HARP: Measuring Harm Amplification in Multi-Agent LLM Systems (2026), https://arxiv.org/abs/2605.27489 — PARTIAL overlap: trace-first methodology recording tool calls, memory events, guard events, and decisions; evaluates trace deviations, but not bisimulation replay.
- Locally Coherent, Globally Incoherent (2026), https://arxiv.org/abs/2605.30335 — PARTIAL overlap at most: runtime formal residual plus deterministic projection repair for multi-component agent outputs, but mechanism is probabilistic coherence repair, not tool-trace replay.
- Physics Is All You Need? (2026), http://arxiv.org/abs/2605.30353v1 — PARTIAL/weak: uses Claude Code session logs and changelogs to analyze agent behavior, but no replay mechanism.
- COMPOSE (2026), http://arxiv.org/abs/2605.30333v1 — PARTIAL/weak to irrelevant: graph-conditioned generation, not agent trace replay.

**Mechanism delta still standing:** The strongest surviving delta is the explicit equivalence relation over canonicalized tool calls plus post-tool state hashes, with replay accepting bisimilar paths and steering only when needed. I would not kill it in Round 1, but I would downgrade unless the paper makes the signature functions non-ad hoc and proves that “bisimilar” predicts task-level semantic identity rather than evaluator convenience.
