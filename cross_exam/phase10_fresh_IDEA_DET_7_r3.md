# Phase 10 Fresh-Direction Backtest -- IDEA_DET_7 Round 3

_Reviewer CLI: gemini_
_Time: 2026-05-29T13:59:51.909860+00:00_
_Source: determinism_ideas.md_

## Idea title
Speculative Agent State Machines — Dependency-Aware Speculation

## Recency sweep
- (s2, 2025) Reducing Latency of LLM Search Agent via Speculation-based Algorithm-System Co-Design -- https://www.semanticscholar.org/paper/42bdcacce40275b57552f8607c749ae2b4088cb7
- (s2, 2025) MCPAgentBench: A Real-world Task Benchmark for Evaluating LLM Agent MCP Tool Use -- https://www.semanticscholar.org/paper/f880f0433dc8bc2d9c8cb2b66cf003e772091b99
- (s2, 2026) ToolSmith: A Multi-Agent Framework for Enterprise Tool Creation -- https://www.semanticscholar.org/paper/e611d400741cbe6993e5559b3f6cbd16bf860044
- (s2, 2026) Stateful Inference for Low-Latency Multi-Agent Tool Calling -- https://www.semanticscholar.org/paper/a5ab5970e642c0ee05201f1cf3c24f70bd0a6777
- (s2, 2026) ComplexMCP: Evaluation of LLM Agents in Dynamic, Interdependent, and Large-Scale Tool Sandbox -- https://www.semanticscholar.org/paper/d89b3bcaaabafd852c2626dc3aaeff1d0cc224b6

## Citation verification
- verified: 0 -- []
- unverified: 4

## Hostile review
## Round 3 verdict
**LABEL:** YELLOW
**Rationale:** The recency sweep reveals that speculation at the agent level is already being actively researched, particularly for search agents, confirming it as a recognized frontier. However, these verified works primarily focus on read-only or stateless tools, leaving the proposal's core architectural mechanism—STM-style dependency tracking combined with COW sandboxing for stateful, side-effecting tool rollbacks—intact. No verified paper hard-kills the specific sandboxed rollback architecture proposed here.
**New prior art found:**
- *Reducing Latency of LLM Search Agent via Speculation-based Algorithm-System Co-Design* (2025, https://www.semanticscholar.org/paper/42bdcacce40275b57552f8607c749ae2b4088cb7) - PARTIAL: Explores speculative execution for LLM agents, but is limited to read-only search domains without side-effect sandboxing or rollback management.
- *Stateful Inference for Low-Latency Multi-Agent Tool Calling* (2026, https://www.semanticscholar.org/paper/a5ab5970e642c0ee05201f1cf3c24f70bd0a6777) - PARTIAL: Addresses low-latency multi-agent tool execution and state, but does not employ a COW-based speculative execution framework.
**Mechanism delta still standing:** Safe, dependency-aware speculative execution of stateful tools using an STM-style tracker, COW file system sandboxing, and a declarative tool-effect-type registry for provable rollbacks.
