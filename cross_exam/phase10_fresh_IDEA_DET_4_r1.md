# Phase 10 Fresh-Direction Backtest -- IDEA_DET_4 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T12:50:07.345189+00:00_
_Source: determinism_ideas.md_

## Idea title
Agent JIT — Trace-Specialized Plan Compilation

## Recency sweep
- (openalex, 2025) AI Agents vs. Agentic AI: A Conceptual Taxonomy, Applications and Challenges -- https://openalex.org/W4412505619
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) SchGen: PCB Schematic Generation with Semantic-Grounded Code Representations -- http://arxiv.org/abs/2605.30345v1
- (arxiv, 2026) REST3D: Reconstructing Physically Stable 3D Scenes from a Single Image -- http://arxiv.org/abs/2605.30338v1
- (arxiv, 2026) Efficient Test-Time Finetuning of LLMs via Convex Reconstruction and Gradient Caching -- http://arxiv.org/abs/2605.30337v1
- (arxiv, 2026) Locally Coherent, Globally Incoherent: Bounding Compositional Incoherence in Multi-Component LLM Agents -- http://arxiv.org/abs/2605.30335v1
- (github, ) x1xhlol/system-prompts-and-models-of-ai-tools -- https://api.github.com/repos/x1xhlol/system-prompts-and-models-of-ai-tools
- (github, ) Piebald-AI/claude-code-system-prompts -- https://api.github.com/repos/Piebald-AI/claude-code-system-prompts
- (github, ) repowise-dev/claude-code-prompts -- https://api.github.com/repos/repowise-dev/claude-code-prompts
- (github, ) dontriskit/awesome-ai-system-prompts -- https://api.github.com/repos/dontriskit/awesome-ai-system-prompts
- (github, ) IsHexx/system-prompts-and-models-of-ai-tools-chinese -- https://api.github.com/repos/IsHexx/system-prompts-and-models-of-ai-tools-chinese

## Citation verification
- verified: 3 -- ['CompileAgent', 'Agentic Compilation', 'Meta,']
- unverified: 0

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW

**Rationale:** No fresh-sweep paper is a fatal collision with trace-specialized plan compilation plus explicit guard/deopt. Mem^p 2025 is PARTIAL: it learns/reuses procedural memories from successful agent behavior, but does not compile hot traces into a restricted DSL with deoptimization. CompileAgent 2025, Agentic Compilation 2026, and LLM-Compiler 2024 are also PARTIAL: they overlap on reducing agent/tool-call overhead, but respectively focus on repo compilation, rerun minimization, and parallel function-call planning rather than tracing-JIT specialization. COMPOSE 2026 and the physicist-supervised coding-agent case study are NON-FATAL/PARTIAL-at-most: they do not implement the mechanism.

**New prior art found:**
- Locally Coherent, Globally Incoherent 2026, http://arxiv.org/abs/2605.30335 — PARTIAL only; relevant to bounded behavioral drift in multi-component agents, but not a compilation/deopt system.
- Efficient Test-Time Finetuning via Convex Reconstruction and Gradient Caching 2026, http://arxiv.org/abs/2605.30337 — PARTIAL only; overlaps on test-time efficiency/caching, not agent trace specialization.
- No fatal new prior art from the supplied recency sweep. Round 1 has no prior-round delta; this is the baseline judgment.

**Mechanism delta still standing:** Trace-driven specialization with cheap guards and fallback-to-full-agent deoptimization still appears distinct. The burden is now empirical: show repetitive hot paths exist and that guard failures preserve task success rather than silently inducing behavioral drift.
