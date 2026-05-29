# Phase 9 Backtest — Idea A_agent_aware_ci_cache Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T10:10:01.598014+00:00_

## Recency sweep summary
[no recent results]

## Citation verification
- verified: 2 -- ['Curtsinger & Barowy, USENIX ATC', 'Google,']
- unverified (cannot hard-kill): 6

## Hostile review
## Round 1 verdict
**LABEL:** RED
**Rationale:** BuildXL (2019, https://github.com/microsoft/BuildXL) is fatal: it already sandboxes process executions, records observed file accesses including reads/probes/directory enumerations, builds strong fingerprints from command line plus hashes of observed inputs, and caches/restores outputs. Its public sandboxing docs now also describe a Linux eBPF-based sandbox, removing the claimed eBPF-over-ptrace delta. Riker (2022, https://www.usenix.org/conference/atc22/presentation/curtsinger) is partial-to-strong overlap: syscall-discovered dependencies and strict invalidation are the same core idea, though scoped to Make/incremental builds rather than arbitrary agent commands.
**New prior art found this round:**
- BuildXL Sandboxing: eBPF-based sandbox (2025 docs update), https://github.com/microsoft/BuildXL/blob/main/Documentation/Specs/Sandboxing.md
**Mechanism delta still standing:** Only the agent-facing wrapper/API and workload framing remain. Narrow this to agent planner integration and empirical characterization of coding-agent edit-test loops; the provenance cache mechanism itself is already taken.
