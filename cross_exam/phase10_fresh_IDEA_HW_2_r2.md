# Phase 10 Fresh-Direction Backtest -- IDEA_HW_2 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T14:11:43.590081+00:00_
_Source: hardware_ideas.md_

## Idea title
Online Runtime Learning for Agent Routing/Batching

## Recency sweep
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) SchGen: PCB Schematic Generation with Semantic-Grounded Code Representations -- http://arxiv.org/abs/2605.30345v1
- (arxiv, 2026) REST3D: Reconstructing Physically Stable 3D Scenes from a Single Image -- http://arxiv.org/abs/2605.30338v1
- (arxiv, 2026) Locally Coherent, Globally Incoherent: Bounding Compositional Incoherence in Multi-Component LLM Agents -- http://arxiv.org/abs/2605.30335v1
- (arxiv, 2026) SoundnessBench: Can Your AI Scientist Really Tell Good Research Ideas from Bad Ones? -- http://arxiv.org/abs/2605.30329v1
- (github, ) parallem-ai/parallem -- https://api.github.com/repos/parallem-ai/parallem
- (github, ) urani-trade/solana-mev-agent-py -- https://api.github.com/repos/urani-trade/solana-mev-agent-py
- (github, ) Balneario-de-Cofrentes/notion-cli-agent -- https://api.github.com/repos/Balneario-de-Cofrentes/notion-cli-agent
- (github, ) namidairo777/Distributed-MADDPG -- https://api.github.com/repos/namidairo777/Distributed-MADDPG
- (github, ) aws-samples/aws-agentic-document-assistant -- https://api.github.com/repos/aws-samples/aws-agentic-document-assistant

## Citation verification
- verified: 0 -- []
- unverified: 0

## Hostile review
## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** The recency sweep surfaced zero relevant prior art — the closest candidate ("Locally Coherent, Globally Incoherent," arxiv 2605.30335) addresses compositional failure modes in multi-component agents, not serving-layer routing or scheduling. The R1 partial hit (Panda et al. 2025, PILOT — LinUCB online routing across LLMs under budget) remains the most threatening overlap, but its scope (inter-model routing with budget constraints) is mechanistically distinct from intra-serving-cluster decisions (prefill/decode pool assignment, batch priority, spec-decode depth gating). No new verified paper narrows the gap. The idea survives another round but the YELLOW stands because (a) PILOT demonstrates the bandit-for-LLM-routing concept is already in the air, reducing the "first to try bandits here" novelty, and (b) the delayed-reward credit-assignment concern remains structurally unresolved — decomposing into immediate-latency + noisy-delayed-success is hand-waved, not validated.

**New prior art found:**
- None from this sweep. "Locally Coherent, Globally Incoherent" (2026, arxiv 2605.30335) — analyzes failure propagation in multi-agent pipelines; tangentially relevant to understanding *why* agent-level goodput matters, but proposes no routing/scheduling mechanism. **No overlap.**

**Mechanism delta still standing:** Online contextual-bandit control over *intra-cluster* serving decisions (prefill/decode routing, batch priority, spec-decode depth) with agent-step-aware composite reward remains unclaimed. PILOT operates at inter-model selection under budget; this idea operates at intra-serving-infrastructure scheduling under non-stationary agent workloads — the action space and reward structure are different enough to survive as a distinct contribution, pending credible credit-assignment validation in the 72h prototype.
