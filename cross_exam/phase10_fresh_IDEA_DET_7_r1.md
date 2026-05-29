# Phase 10 Fresh-Direction Backtest -- IDEA_DET_7 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T13:36:38.188042+00:00_
_Source: determinism_ideas.md_

## Idea title
Speculative Agent State Machines — Dependency-Aware Speculation

## Recency sweep
[no recent results]

## Citation verification
- verified: 0 -- []
- unverified: 4

## Hostile review
## Round 1 verdict
**LABEL:** RED  
**Rationale:** KILL. *Speculative Actions: A Lossless Framework for Faster Agentic Systems* (2025, https://arxiv.org/abs/2510.04371) already states the core mechanism: predict future agent actions with faster models, execute them in parallel, validate/commit on match, and discard/rollback/repair on mismatch, with safety envelopes for idempotent, reversible, or sandboxed side effects. *GAP* (2025, https://arxiv.org/abs/2510.25320) is only partial, but it also covers dependency-aware DAG planning and parallel tool execution.

**New prior art found:**
- *Speculative Actions: A Lossless Framework for Faster Agentic Systems* (Ye et al., 2025), https://arxiv.org/abs/2510.04371 — **FATAL** overlap. It directly covers agent-action-level speculation, actor/speculator split, future API/tool call prediction, parallel execution, commit on validation, and rollback/repair/sandbox safety for side effects.
- *GAP: Graph-Based Agent Planning with Parallel Tool Use and Reinforcement Learning* (Wu et al., 2025), https://arxiv.org/abs/2510.25320 — **PARTIAL** overlap. It covers dependency-aware task DAGs and parallel/serial tool scheduling, but not speculative execution with abort/commit semantics.

**Mechanism delta still standing:** The only remaining delta is a narrower systems contribution: a typed effect system plus STM-style read/write dependency tracking for rollbackable stateful tools. That is not enough to support the original “next frontier” novelty claim; it needs to be reframed as a safety/runtime refinement over Speculative Actions, not a fresh direction.
