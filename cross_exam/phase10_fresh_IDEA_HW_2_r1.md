# Phase 10 Fresh-Direction Backtest -- IDEA_HW_2 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T14:09:46.356071+00:00_
_Source: hardware_ideas.md_

## Idea title
Online Runtime Learning for Agent Routing/Batching

## Recency sweep
- (github, ) parallem-ai/parallem -- https://api.github.com/repos/parallem-ai/parallem
- (github, ) urani-trade/solana-mev-agent-py -- https://api.github.com/repos/urani-trade/solana-mev-agent-py
- (github, ) Balneario-de-Cofrentes/notion-cli-agent -- https://api.github.com/repos/Balneario-de-Cofrentes/notion-cli-agent
- (github, ) namidairo777/Distributed-MADDPG -- https://api.github.com/repos/namidairo777/Distributed-MADDPG
- (github, ) aws-samples/aws-agentic-document-assistant -- https://api.github.com/repos/aws-samples/aws-agentic-document-assistant

## Citation verification
- verified: 0 -- []
- unverified: 0

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW  
**Rationale:** Panda et al. 2025, “Adaptive LLM Routing under Budget Constraints” / PILOT, is a real novelty hit: it uses LinUCB-style online contextual-bandit routing with offline preference warm start and online feedback for evolving LLM-routing workloads. This is PARTIAL, not FATAL, because it routes across LLMs under budget, not within serving runtime over prefill/decode pools, batching priority, speculative decoding depth, or agent-step goodput. No prior-round change: this is round 1.

**New prior art found:**
- Panda et al., 2025, “Adaptive LLM Routing under Budget Constraints” / PILOT, https://arxiv.org/abs/2508.21141 and https://aclanthology.org/2025.findings-emnlp.1301/ — PARTIAL. Mechanism overlap: LinUCB-based adaptive LLM routing, online bandit feedback, warm-started embedding/prior, budget-aware routing. Misses serving-level batching/spec-depth/prefill-decode control.
- Provided GitHub sweep repos — no verified mechanism-overlap kill. Parallem is Batch API orchestration, Notion/AWS/MEV repos are application/tooling; none are LLM serving controllers.

**Mechanism delta still standing:** The defensible delta is not “online LinUCB routing” anymore; that is already occupied. The remaining claim must be narrowed to serving-runtime control for agent workloads: goodput-aware batching/routing/speculation decisions with delayed task-success callbacks under non-stationary arrivals.
