# Phase 9 Backtest — Idea G Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T11:25:08.544731+00:00_

## Recency sweep summary
[no recent results]

## Citation verification
- verified: 5 -- ['ISSTA', 'Public releases from', 'Documented', 'Ekstazi, ISSTA', 'ReproZip,']
- unverified (cannot hard-kill): 4

## Hostile review
## Round 2 verdict

**LABEL:** RED

**Rationale:** BuildXL remains a fatal prior-art match on the central mechanism: it observes actual file accesses during arbitrary process execution (via Detours/sandbox interposition — functionally equivalent to the proposed eBPF approach), constructs strong fingerprints from command identity plus observed-input content hashes, and caches/reuses outputs keyed by those fingerprints. This is not partial overlap — it is the same cache-key-from-observed-IO design. The proposal's claimed delta ("agent commands rather than enterprise builds") is a deployment context, not a mechanism contribution; BuildXL's execution engine is agnostic to whether the sandboxed process is `cl.exe` or `pytest -k foo`. Fabricate (2009, strace-based automatic dependency discovery and command-level skip/reuse) and Tup (2009, FUSE-based file access tracking for incremental rebuild) further demonstrate that the observe-then-cache pattern has been independently reinvented multiple times across build tooling. The "agent trajectory" enrichment (which model wrote which edit) is never shown to improve cache hit rates beyond what file-content hashing already provides — it is metadata decoration, not a mechanism that changes invalidation semantics.

**New prior art found this round:** 
- No new prior art from the recency sweep (none surfaced for 2025+). The prior-round citations already cover the space.

**Mechanism delta still standing:** The only surviving delta is the specific combination of eBPF (vs. ptrace/Detours/FUSE) as the interposition layer and the packaging as a drop-in wrapper for agent tool runners — both are engineering choices within a well-established design space, not publishable mechanism contributions at ASPLOS/SOSP level.
