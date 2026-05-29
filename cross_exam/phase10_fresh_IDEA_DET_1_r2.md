# Phase 10 Fresh-Direction Backtest -- IDEA_DET_1 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T12:33:12.725228+00:00_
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
## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** No paper in the recency sweep attacks the core mechanism (canonicalized equivalence classes over tool-call signatures + constrained-decoding steering on replay divergence). The closest new hit, arXiv:2605.30335 ("Locally Coherent, Globally Incoherent," Busbib et al., 2026), analyzes compositional agent behavior by bounding incoherence across components — it shares the *concern* of structural trace analysis but operates at a different abstraction level (bounding global incoherence from local coherence, not defining bisimulation equivalence for replay acceptance). DFAH and LangGraph time-travel remain PARTIAL from R1; neither defines an equivalence relation over tool calls nor implements steering. The hand-crafted signature concern from R1 is still the strongest attack surface.

**New prior art found:**
- **"Locally Coherent, Globally Incoherent" (2026, arXiv:2605.30335)** — Analyzes multi-component LLM agent behavior via compositional incoherence bounds. Shares the structural-trace-analysis space but mechanism is incoherence measurement, not bisimulation replay or equivalence-class acceptance. **PARTIAL.**
- **"Physics Is All You Need?" (Nguyen, 2026, arXiv:2605.30353)** — Documents agent supervision via changelogs and session traces, identifies symptom-vs-root-cause patterns. Tangential to trace analysis but zero mechanism overlap with equivalence classes or constrained-decoding steering. **NOT OVERLAPPING.**

**Mechanism delta still standing:** The idea's core — defining parameterized semantic equivalence classes (normalized AST / embedding-quantized text / state hash) over tool calls, accepting replay within-class, and steering via logit bias before falling back to record-mode — has no direct competitor in verified prior art. The 3-tier outcome taxonomy (BISIMILAR / STEERED / DIVERGED) and the precision/recall curve over signature granularity remain novel contributions.
