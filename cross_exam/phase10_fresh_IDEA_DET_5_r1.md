# Phase 10 Fresh-Direction Backtest -- IDEA_DET_5 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T12:56:33.470418+00:00_
_Source: determinism_ideas.md_

## Idea title
Provenance for Reasoning, Not Just I/O

## Recency sweep
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) GMOS: Grounding Moving Object Segmentation in 3D Space and Time -- http://arxiv.org/abs/2605.30352v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) LLMSurgeon: Diagnosing Data Mixture of Large Language Models -- http://arxiv.org/abs/2605.30348v1
- (arxiv, 2026) AdaState: Self-Evolving Anchors for Streaming Video Generation -- http://arxiv.org/abs/2605.30349v1

## Citation verification
- verified: 4 -- ['OpenTelemetry GenAI', 'IG', 'ProvDB', 'AgentSentry']
- unverified: 0

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW (DOWNGRADE)

**Rationale:** No verified citation is fatal: OpenTelemetry GenAI 2025 is PARTIAL because spans/logs are not reasoning records; Captum/Integrated Gradients 2017 is PARTIAL because attribution primitives are not agent provenance systems; ProvDB 2017 is PARTIAL because it covers database provenance/querying, not LLM decisions; Agent-Sentry 2026 is the strongest PARTIAL overlap because it builds execution/functionality graphs with data provenance, but it enforces bounds rather than explaining model-side choice. The new PACT paper is a serious novelty hit for “production provenance across agent runs,” since it tracks argument-level provenance across replanning steps, but it still stops at authority-bearing argument origins rather than attention/logit/CoT decision provenance. Changed vs prior rounds: none, this is Round 1.

**New prior art found:**
- The Granularity Mismatch in Agent Security: Argument-Level Provenance Solves Enforcement and Isolates the LLM Reasoning Bottleneck, 2026, https://arxiv.org/abs/2605.11039 — PACT assigns semantic roles to tool arguments, tracks value provenance across replanning steps, and checks role-specific trust contracts. Strong overlap with typed, cross-step agent provenance; partial overlap only with reasoning provenance.
- COMPOSE: Composing Future Theorems from Citations and Formal Structure, 2026, https://arxiv.org/abs/2605.30333 — dual-graph citation/formal-dependency conditioning overlaps weakly with structured claim/evidence graphs, but it is a generation architecture, not an auditable runtime reasoning log.
- LLMSurgeon: Diagnosing Data Mixture of Large Language Models, 2026, https://arxiv.org/abs/2605.30348 — post-hoc provenance auditing of model training mixture; mechanism is inverse estimation over generated text, not per-action agent reasoning provenance.

**Mechanism delta still standing:** The surviving delta is specifically model-decision provenance: top alternative actions/logits, attribution over prompt tokens for chosen tool args, and structural CoT claim-evidence records tied into a tamper-evident reasoning DAG. That part is still not killed, but the systems novelty around “agent provenance graph + queryable audit” is now much thinner.
