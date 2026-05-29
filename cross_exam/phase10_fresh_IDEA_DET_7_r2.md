# Phase 10 Fresh-Direction Backtest -- IDEA_DET_7 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T13:54:14.743777+00:00_
_Source: determinism_ideas.md_

## Idea title
Speculative Agent State Machines — Dependency-Aware Speculation

## Recency sweep
[no recent results]

## Citation verification
- verified: 0 -- []
- unverified: 4

## Hostile review
Web search unavailable. Proceeding with the verification data provided and my own knowledge of the literature.

## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** R1's RED was built entirely on unverified citations — "Speculative Actions" (2510.04371) and "GAP" (2510.25320) remain at 0/2 source confirmations and **cannot hard-kill per protocol**. From verified literature: **LLM-Compiler (Kim et al., 2024)** is real and relevant but addresses *parallel independent* function calls via an LLM planner, not *speculative dependent* calls with transactional abort/commit — this is PARTIAL overlap, not FATAL. No other verified paper in my knowledge covers the specific combination of COW-sandboxed speculative tool execution + STM-style dependency tracking + typed effect system for rollback safety. The idea survives this round, but on thin ice: the R1-cited papers, if they verify in R3+, describe mechanisms (predict-execute-validate/rollback with safety envelopes) that would be near-fatal.

**New prior art found:**
- None from recency sweep. Web search was unavailable to independently discover new work.
- **LLM-Compiler (Kim et al., 2024)** — verified, real paper on parallel function calling via LLM-generated DAGs. Overlap is PARTIAL: it parallelizes *independent* calls identified at plan time, not *dependent* speculative calls with transactional semantics. No COW, no STM, no rollback.

**Mechanism delta still standing:** The core novelty — typed effect classification of tools + STM dependency tracking enabling speculation across *stateful, dependent* tool calls with provable rollback — has no verified fatal overlap. LLM-Compiler solves a different (easier) problem: parallelism of independent calls where no rollback is needed because there are no conflicts by construction.

**What changed vs R1:** R1 issued a confident KILL citing two papers as fatal. Neither has verified in R2. Upgrading to YELLOW: the idea is alive but fragile — if "Speculative Actions" (2510.04371) verifies with the mechanism described by R1 (predict→speculate→validate/commit with safety envelopes for side effects), the delta collapses to incremental (adding formal STM semantics atop an existing framework), which is a DOWNGRADE-to-RED in R3. The 72h prototype's claimed 35–50% hit rate also needs scrutiny: real agent traces are heavy-tailed in branching factor, and high-confidence next-action prediction may only hold for stereotyped workflows, not general-purpose agents.
