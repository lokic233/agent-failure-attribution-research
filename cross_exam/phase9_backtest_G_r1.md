# Phase 9 Backtest — Idea G Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T11:17:20.044939+00:00_

## Recency sweep summary
[no recent results]

## Citation verification
- verified: 2 -- ['2310.06770', 'ReproZip,']
- unverified (cannot hard-kill): 7

## Hostile review
## Round 1 verdict
**LABEL:** RED  
**Rationale:** BuildXL is a fatal prior-art match on the central mechanism: observed file accesses for non-hermetic/weakly specified process executions, weak/strong fingerprints over command plus actual reads, and cached output reuse. Bazel remote caching is partial because it needs declared hermetic actions; Ekstazi is partial because it records dynamic file dependencies for test selection but does not cache arbitrary command outputs. Fabricate/Tup further weaken the claim by showing long-standing command-level automatic dependency discovery and skip/reuse behavior outside fully declared build graphs.  
**New prior art found this round:**
- [AgentSight: Zero-Instrumentation LLM Agent Observability with eBPF (2025), https://github.com/eunomia-bpf/agentsight]
- [PROV-AGENT: Unified Provenance for Tracking AI Agent Interactions in Agentic Workflows (2025), https://arxiv.org/abs/2508.02866]
- [fabricate (2009), https://github.com/brushtechnology/fabricate]
- [tup (2009), https://gittup.org/tup/]
**Mechanism delta still standing:** The only real delta is packaging this for coding-agent edit/test loops and caching JUnit/log-style test results plus dependency downloads. That is an application/integration story, not a defensible systems mechanism novelty over BuildXL-style observed-input caching.
