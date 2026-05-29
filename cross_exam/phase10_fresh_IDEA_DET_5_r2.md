# Phase 10 Fresh-Direction Backtest -- IDEA_DET_5 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T13:00:15.587266+00:00_
_Source: determinism_ideas.md_

## Idea title
Provenance for Reasoning, Not Just I/O

## Recency sweep
- (s2, 2025) MindGuard: Tracking, Detecting, and Attributing MCP Tool Poisoning Attack via Decision Dependence Graph -- https://www.semanticscholar.org/paper/fb85d6f6409127704402f4794400800873f2f40c
- (s2, 2025) MindGuard: Intrinsic Decision Inspection for Securing LLM Agents Against Metadata Poisoning -- https://www.semanticscholar.org/paper/40ac3c276357b35087f7e3335bd5174e823bd6bd
- (s2, 2025) From Generation to Attribution: Music AI Agent Architectures for the Post-Streaming Era -- https://www.semanticscholar.org/paper/84b5eb0a73cfc6ade285f8bc1af00376ed1718c3
- (s2, 2026) MASPrism: Lightweight Failure Attribution for Multi-Agent Systems Using Prefill-Stage Signals -- https://www.semanticscholar.org/paper/81b752f6111f75911b3a13eff62d5f4f85638fa2
- (s2, 2026) Evaluating Tool Cloning in Agentic-AI Ecosystems -- https://www.semanticscholar.org/paper/41a35de7aef95f97beb5760db0be9fd21b94d2fa
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) GMOS: Grounding Moving Object Segmentation in 3D Space and Time -- http://arxiv.org/abs/2605.30352v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) LLMSurgeon: Diagnosing Data Mixture of Large Language Models -- http://arxiv.org/abs/2605.30348v1
- (arxiv, 2026) AdaState: Self-Evolving Anchors for Streaming Video Generation -- http://arxiv.org/abs/2605.30349v1

## Citation verification
- verified: 4 -- ['OpenTelemetry GenAI', 'IG', 'ProvDB', 'AgentSentry']
- unverified: 0

## Hostile review
## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** MindGuard (2025) is the most damaging new find — its "Decision Dependence Graph" (DDG) captures *why* an agent chose a tool by tracing decision dependencies back through inputs, which directly overlaps the core "reasoning DAG alongside tool-I/O DAG" thesis. Combined with AgentSentry (2026, already noted R1) building execution/functionality graphs with data provenance, two independent groups are already constructing decision-level provenance graphs for LLM agents. MASPrism (2026) further erodes novelty on the attribution side by demonstrating lightweight prefill-stage failure attribution across multi-agent systems — eating into the "production-cheap attribution" claim. The surviving delta (typed WHY-query DSL, Merkle tamper-evidence, cross-run queryability at scale) is real but narrowing to a systems-engineering contribution rather than a conceptual breakthrough. Holding YELLOW; one more strong hit on the query-language or tamper-storage axis pushes to RED.

**New prior art found:**
- **MindGuard (2025)** — Decision Dependence Graph for LLM agents; intrinsic decision inspection attributes tool choices to specific input elements. MECHANISM OVERLAP: **PARTIAL-HIGH** — the DDG is structurally a reasoning provenance graph, though scoped to security (poisoning detection) rather than general audit/debug. Does not include query language or Merkle storage. [https://www.semanticscholar.org/paper/fb85d6f6409127704402f4794400800873f2f40c]
- **MASPrism (2026)** — Prefill-stage signal extraction for failure attribution in multi-agent systems; lightweight, production-oriented. MECHANISM OVERLAP: **PARTIAL** — overlaps with "production-cheap attribution" claim but restricted to failure diagnosis, not full reasoning provenance. No graph schema or query language. [https://www.semanticscholar.org/paper/81b752f6111f75911b3a13eff62d5f4f85638fa2]

**Mechanism delta still standing:** The typed graph schema with a dedicated WHY-query DSL and content-addressed Merkle storage for tamper-evident audit trails remain unclaimed by any verified prior work. However, the *reasoning DAG itself* — the headline conceptual contribution — now has direct overlap from MindGuard's DDG, reducing the idea's novelty to the queryability/integrity layer atop a graph others are already building.
