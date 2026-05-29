# Phase 9 Backtest — Idea A_agent_aware_ci_cache Round 4

_Reviewer CLI: metacode_
_Time: 2026-05-29T10:45:11.362932+00:00_

## Recency sweep summary
[no recent results]

## Citation verification
- verified: 5 -- ['Curtsinger & Barowy, USENIX ATC', 'Unmaintained since', 'Mike Shal,', 'USENIX', 'NeurIPS']
- unverified (cannot hard-kill): 3

## Hostile review
4 skills discovered
4 skills discovered
## Round 4 verdict
**LABEL:** RED
**Rationale:** BuildXL (2019, https://github.com/microsoft/BuildXL) sandboxes process execution, intercepts observed file accesses (Detours on Windows, ptrace on Linux, and documented eBPF support), builds strong fingerprints from command line plus content hashes of inputs, and caches/restores outputs with strict invalidation—mechanistically identical to the proposed syscall-traced, content-addressed command cache. Riker (2022, https://www.usenix.org/conference/atc22/presentation/curtsinger) uses ptrace to trace file-system syscalls, automatically discovers true dependencies, and enables correct incremental rebuilds without manifests, matching the provenance-record and invalidation core. The eBPF-over-ptrace and “agent-specific” deltas are erased by BuildXL’s Linux eBPF sandbox docs and by AgentSight (2025) demonstrating eBPF tracing of AI agents. With BuildXL and Riker now verified in multiple public sources, the overlap is fatal.
**New prior art found this round:**
- AgentSight: System-Level Observability for AI Agents Using eBPF (2025), https://arxiv.org/abs/2508.02736
- AgentSight GitHub (2025), https://github.com/eunomia-bpf/agentsight
**Mechanism delta still standing:** No substantive delta remains; the only surviving distinction is an optional cache-hit statistics API for agent planners, which is a thin UI layer atop the same provenance cache and does not salvage novelty.
## Round 4 verdict
**LABEL:** RED
**Rationale:** BuildXL (2019, https://github.com/microsoft/BuildXL) sandboxes process execution, intercepts observed file accesses (Detours on Windows, ptrace on Linux, and documented eBPF support), builds strong fingerprints from command line plus content hashes of inputs, and caches/restores outputs with strict invalidation—mechanistically identical to the proposed syscall-traced, content-addressed command cache. Riker (2022, https://www.usenix.org/conference/atc22/presentation/curtsinger) uses ptrace to trace file-system syscalls, automatically discovers true dependencies, and enables correct incremental rebuilds without manifests, matching the provenance-record and invalidation core. The eBPF-over-ptrace and “agent-specific” deltas are erased by BuildXL’s Linux eBPF sandbox docs and by AgentSight (2025) demonstrating eBPF tracing of AI agents. With BuildXL and Riker now verified in multiple public sources, the overlap is fatal.
**New prior art found this round:**
- AgentSight: System-Level Observability for AI Agents Using eBPF (2025), https://arxiv.org/abs/2508.02736
- AgentSight GitHub (2025), https://github.com/eunomia-bpf/agentsight
**Mechanism delta still standing:** No substantive delta remains; the only surviving distinction is an optional cache-hit statistics API for agent planners, which is a thin UI layer atop the same provenance cache and does not salvage novelty.
