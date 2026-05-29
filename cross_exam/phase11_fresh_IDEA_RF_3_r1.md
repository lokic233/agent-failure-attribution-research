# Phase 11 Fresh-Direction Backtest -- IDEA_RF_3 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T16:56:01.992859+00:00_
_Source: reframed_round2.md_

## Idea title
PromptDelta — Provably-Sound Static Taint Analysis for LLM Prompt Edits

## Recency sweep
[no recent results]

## Citation verification
- verified: 3 -- ['Guo & Engler', 'Chirigati', 'EuroSys']
- unverified: 1

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW

**Rationale:** Recent work now directly occupies “taint/information-flow for LLM prompt boundaries,” especially Xu et al. 2026, which explicitly targets taint propagation, dependency analysis, backward slicing, and change-impact analysis across the NL/PL boundary. Wang et al. 2026 and Cai et al. 2026 further weaken the “no precedent” claim by doing LLM-agent taint tracking over prompt/tool/memory flows. None appears to prove edit-disjoint cache reuse over a typed prompt AST, so this is not killed, but the contribution must be narrowed hard.

**New prior art found:**
- Xu et al., 2026, “Where Code Meets Natural Language: Taxonomy-Driven Information Flow Analysis for LLM-Integrated Applications,” https://arxiv.org/abs/2603.28345 — **PARTIAL:** prompt placeholders cross an LLM boundary and are labeled for information preservation; used for taint propagation and backward slicing/change-impact-style reduction. Very close mechanism family, but not prompt-edit cache reuse or a typed AST soundness theorem.
- Wang et al., 2026, “Demystifying and Detecting Agentic Workflow Injection Vulnerabilities in GitHub Actions,” https://arxiv.org/abs/2605.07135 — **PARTIAL:** TaintAWI statically tracks untrusted GitHub event data into agent prompt boundaries, derived outputs, and workflow sinks. Same prompt/tool taint framing, different security objective.
- Cai et al., 2026, “Ghost in the Agent: Redefining Information Flow Tracking for LLM Agents,” https://arxiv.org/abs/2604.23374 — **PARTIAL:** NeuroTaint tracks semantic/causal/persistent taint through LLM agents and tools. It is dynamic/offline provenance rather than static prompt-edit analysis, but it attacks the same “traditional taint fails for LLMs” premise.
- Lumer et al., 2026, “Don’t Break the Cache: An Evaluation of Prompt Caching for Long-Horizon Agentic Tasks,” https://arxiv.org/abs/2601.06007 — **PARTIAL:** studies cache block control and dynamic-tool-result exclusion for agent prompts. No static proof, but it eats into the systems motivation and empirical baseline.

**Mechanism delta still standing:** A formal typed prompt-AST calculus with an explicit edit/taint soundness theorem for cache reuse still looks distinct. The surviving paper must stop claiming “no static taint precedent” and instead sell “first formally sound prompt-edit invalidation analysis,” with Xu et al. as the main foil.
