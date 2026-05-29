# Phase 10 Fresh-Direction Backtest -- IDEA_DET_4 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T12:53:26.440989+00:00_
_Source: determinism_ideas.md_

## Idea title
Agent JIT — Trace-Specialized Plan Compilation

## Recency sweep
- (s2, 2025) Prompt Injection Attack to Tool Selection in LLM Agents -- https://www.semanticscholar.org/paper/eb6cbd2b06a980d8fabc1d7615575498385b35c8
- (s2, 2025) IPIGuard: A Novel Tool Dependency Graph-Based Defense Against Indirect Prompt Injection in LLM Agents -- https://www.semanticscholar.org/paper/9ddcbbff1e23b7f995fc363ad5123091f8866748
- (s2, 2025) Agent Skills Enable a New Class of Realistic and Trivially Simple Prompt Injections -- https://www.semanticscholar.org/paper/64d23577d2a98b29dd80949c5fbb3b6d44d44a84
- (s2, 2026) Prompt Injection Attacks in Large Language Models and AI Agent Systems: A Comprehensive Review of Vulnerabilities, Attack Vectors, and Defense Mechanisms -- https://www.semanticscholar.org/paper/ebd1f47a013b7b488bef0ddbf500bd0423c345ba
- (s2, 2026) Breaking the Protocol: Security Analysis of the Model Context Protocol Specification and Prompt Injection Vulnerabilities in Tool-Integrated LLM Agents -- https://www.semanticscholar.org/paper/a4acc9e39473f642ab9cf1f05201effe95600fba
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
## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** The Round 2 recency sweep surfaced zero papers with mechanism overlap to trace-specialized plan compilation or deopt-guard synthesis. The results are dominated by prompt-injection/security papers (5 of the Semantic Scholar hits) and entirely unrelated domains (PCB schematics, 3D reconstruction, mathematical theorem generation). The single tangentially relevant hit — "Locally Coherent, Globally Incoherent" (arXiv 2605.30335, 2026) — analyzes compositional failure modes in multi-component LLM agents, which is orthogonal: it characterizes *when* composed agent plans break, not *how* to compile them. It could be cited as motivation for deopt guards but does not overlap with the compilation mechanism. The verified closest papers (COMPOSE 2605.30333; Physics-supervised AI 2605.30353) have no relevance to agent JIT whatsoever. Original PARTIAL overlaps from R1 (Mem^p, CompileAgent, Agentic Compilation, LLM-Compiler) remain unchanged — none does trace-driven specialization with explicit deopt.

**New prior art found:**
- *None with mechanism overlap.* "Locally Coherent, Globally Incoherent" (2605.30335, 2026) is a compositional-incoherence analysis paper — relevant to the *correctness argument* for deopt guards but NOT a competing compilation approach. PARTIAL at best, and only as related work, not as threat.

**Mechanism delta still standing:** No sweep hit compiles observed agent traces into a restricted DSL with typed deopt guards that fall back to the full LLM agent. The core systems contribution — trace profiling → hot-path extraction → guard synthesis → deopt-to-full-agent — remains unclaimed by any verified paper across two rounds.
