# Trial C: Agent Tool Provenance Graph

_proponent=codex hostile=claude time=2026-05-29T07:52:07.605769Z_

## 1. The Sharp Claim (one sentence)

Coding agents need a dynamic provenance graph that records each tool call’s concrete file, environment, process, and network dependencies so downstream infrastructure can safely answer “what did this tool result depend on?” without relying on declared build metadata.

## 2. Mechanism (specific, implementable)

Wrap every agent tool invocation in a provenance collector that emits a versioned DAG:

- Nodes: agent step, tool call, process, argv, cwd, env var, file content hash, directory listing hash, absent-path probe, network endpoint, response digest, stdout/stderr digest, exit code.
- Edges: `spawned`, `read`, `wrote`, `stat/probed`, `enumerated`, `env-read`, `connect`, `produced-output`, `consumed-tool-output`.
- Capture path: Linux P0 via `strace -ff` or eBPF/ptrace wrapper around shell/test/build commands; later via eBPF for lower overhead.
- File semantics: content hashes for reads/writes; directory membership hashes for `readdir`; explicit absent probes for “file did not exist” dependencies.
- Network semantics: endpoint, method if visible, DNS result, TLS SNI/host when available, byte counts, response hash when proxied; otherwise mark opaque network dependency.
- Query API: given a prior tool result, return its dependency slice and invalidation reason under a changed workspace/env/network state.
- Storage: append-only JSONL/protobuf events plus materialized SQLite/DuckDB graph tables for 72h P0.

## 3. Public Prior Art (>=4 entries; cite title, URL or repo, year, exact mechanism overlap, surviving delta)

1. **BuildXL / Microsoft Build Accelerator**, https://github.com/microsoft/BuildXL, open-sourced 2019.  
   Exact overlap: runtime file-access monitoring, process “pips,” observed file reads, absent probes, directory enumerations, content fingerprints, cache keys.  
   Surviving delta: BuildXL is a build engine with a declared pip graph; agent tool provenance targets arbitrary agent-issued shell/browser/file/network tools without an up-front build graph.

2. **Bazel Remote Caching**, https://bazel.build/remote/caching, Bazel open-sourced 2015.  
   Exact overlap: action cache keyed by command, environment, declared inputs, and output artifacts.  
   Surviving delta: Bazel assumes hermetic declared actions; the agent setting needs dynamic discovery for ad hoc commands like `pytest -k`, `pip install`, `grep`, `curl`, and generated scripts.

3. **ReproZip: Using Provenance to Support Computational Reproducibility**, https://www.usenix.org/system/files/conference/tapp13/tapp13-final16.pdf, 2013.  
   Exact overlap: system-call tracing to identify files, packages, environment, and execution dependencies for reproducible command runs.  
   Surviving delta: ReproZip packages one computation for reproduction; the agent graph must be incremental across many interleaved tool calls and support invalidation/attribution queries during an agent trajectory.

4. **CDE: Using System Call Interposition to Automatically Create Portable Software Packages**, https://pg.ucsd.edu/publications/CDE-create-portable-Linux-packages-short-paper_USENIX-2011.pdf, 2011.  
   Exact overlap: syscall interposition to capture runtime file dependencies of arbitrary Linux commands.  
   Surviving delta: CDE captures a portable bundle; it does not model multi-step LLM-agent trajectories, tool-output dependencies, or change-impact queries.

5. **noWorkflow: Capturing and Analyzing Provenance of Scripts**, https://braganholo.github.io/papers/murta2014-ipaw.pdf, 2014.  
   Exact overlap: provenance capture for script executions without requiring workflow systems.  
   Surviving delta: noWorkflow is centered on scientific/Python script provenance; agent infra needs OS/tool-level capture across heterogeneous commands and agent decision steps.

6. **Nix: A Safe and Policy-Free System for Software Deployment**, https://www.usenix.org/conference/lisa-04/nix-safe-and-policy-free-system-software-deployment, 2004.  
   Exact overlap: content-addressed dependency closure and reproducible software environments.  
   Surviving delta: Nix solves package/build environment determinism; it does not observe arbitrary agent tool calls or infer dependencies from unstructured trajectories.

7. **Tup file-based build system**, https://github.com/gittup/tup, initial public project circa 2009.  
   Exact overlap: file DAG tracking and minimal rebuilds based on changed files.  
   Surviving delta: Tup still lives in build-system land; it does not capture network/env/tool-output provenance for autonomous coding-agent sessions.

## 4. Workload Signal (does the workload exist publicly? if no public traces, say "no public traces")

Public coding-agent workloads exist: SWE-bench, SWE-agent trajectories on Hugging Face, OpenHands benchmarks, and public GitHub repos with reproducible issue-fix tasks.

But public syscall-level provenance traces for coding-agent tool calls appear to be **no public traces**. Existing public traces usually contain prompts/actions/logs, not precise file/env/network dependency graphs.

## 5. 72h P0 Experiment (what to build, what to measure, what counts as a positive signal)

Build a Linux wrapper that runs 20-50 public SWE-bench/OpenHands/SWE-agent style tool trajectories inside Docker and records provenance for each shell/test/build command.

Measure:

- Capture coverage: percent of tool calls with complete file read/write/probe/dir/env/process dependency slices.
- Overhead: wall-clock slowdown versus untraced execution.
- Invalidation accuracy: mutate files/env vars/package lockfiles and ask whether prior tool outputs should be considered stale.
- Diagnostic utility: for failed or changed test results, produce the minimal dependency slice explaining which changed input could affect the result.
- Agent specificity: count dependencies that are invisible to build metadata, e.g. `.env`, `pyproject.toml`, generated temp files, missing files, `pip` cache, network fetches.

Positive signal:

- >=90% of non-browser shell/test/build calls produce usable dependency slices.
- <=2x overhead with `strace` P0, with a plausible path to lower overhead via eBPF.
- Invalidation precision/recall beats naive “any repo file changed invalidates everything” by a large margin, e.g. >50% fewer invalidations at >95% recall on replayed edits.
- At least 3 concrete agent failures become explainable by the graph: stale dependency, undeclared env input, network/package drift, generated file race, or wrong working directory.

## 6. Strongest Hostile Attack (the most damaging mechanism-overlap or 'not a paper' attack)

This is BuildXL/ReproZip/CDE/noWorkflow rebranded for agents: dynamic provenance over files/env/processes has been solved for more than a decade, and “LLM agent tool call” is just a process execution label, not a new systems mechanism.

The paper also risks being infrastructure plumbing with no theorem, no new scheduler/cache/runtime semantics, no public trace corpus, and no clear ASPLOS/MLSys/SOSP-level result beyond “we logged dependencies.”

## 7. Proponent Rebuttal (specific, no hand-waving)

The standalone graph is not enough; the defensible contribution must be the **agent-specific dependency model and queries**.

The rebuttal only works if the system shows phenomena that build/reproducibility systems do not handle well:

- Tool calls are chosen online by an LLM, not from a static build graph.
- Dependencies include natural-language tool outputs consumed by later model steps, not only files.
- The graph must connect `model decision -> tool output -> later command -> failure`, not merely `process -> file`.
- Agent loops repeatedly run partial tests, ad hoc scripts, package managers, search commands, and generated commands outside declared build systems.
- The output is not just provenance capture; it powers invalidation, attribution, replay slicing, or safe reuse for agent infrastructure.

Without one of those downstream uses, the hostile attack wins.

## 8. Risk Register (5+ ways this dies in review)

- Prior art collision with BuildXL runtime monitoring and cache fingerprinting.
- Prior art collision with ReproZip/CDE syscall provenance.
- Reviewers say “agent” is only a workload label, not a mechanism.
- Public traces lack low-level provenance, making evaluation look synthetic.
- Network/browser provenance is either too opaque or too invasive to capture cleanly.
- `strace` overhead makes the system impractical unless eBPF path is demonstrated.
- Cross-platform story is weak: Linux eBPF does not cover macOS/Windows agent sandboxes.
- Dependency graphs become huge and noisy, with poor signal-to-noise for actual agent decisions.
- If no cache/replay/attribution system consumes the graph, the contribution is a logging substrate.
- Security/privacy review concerns arise if provenance captures env vars, paths, URLs, or command output.

## 9. VERDICT: one of GREEN | YELLOW | RED | MUTATE | MERGE -- with a 2-line justification

MUTATE

As a standalone “Agent Tool Provenance Graph,” this is too close to BuildXL/ReproZip/CDE and likely dies as repackaged provenance. Mutate it into a downstream claim: provenance-driven safe tool reuse, causal replay, or failure attribution for coding agents, where the graph is the enabling mechanism rather than the paper.


---

## Hostile Counter-Attack

The "surviving delta" from BuildXL is paper-thin. BuildXL already monitors *arbitrary process trees* — not just declared pips — via Detours/ptrace, tracking file reads, writes, absent-path probes, directory enumerations, and environment variable accesses for every spawned child process. The trial claims the delta is "no up-front build graph," but BuildXL's observed-input tracking works precisely because it does *not* require inputs to be declared: it discovers them at runtime via interposition and then fingerprints them. Swapping "build action" for "agent tool call" is a relabeling exercise, not a research contribution. The same critique applies to **CamFlow** (Pasquier et al., "Practical Whole-System Provenance Capture," SoSP 2017, https://camflow.org), which implements Linux Security Module–based whole-system provenance capture with a W3C PROV–compliant DAG of process, file, and network dependencies — exactly the node/edge schema proposed here, minus the branding. CamFlow already handles interleaved heterogeneous processes, network flows, and IPC, and has been evaluated on real multi-process workloads. The trial's proposal is CamFlow with a SQLite materializer and a marketing deck that says "agent."

The experiment design reveals the deeper problem: *there is no consumer*. The trial never specifies what downstream agent infrastructure actually queries this graph, or what decision it makes differently with provenance versus without. "Invalidation accuracy" presupposes a caching layer that doesn't exist in any public agent framework. "Diagnostic utility" presupposes an agent that re-reads its own dependency slices — but coding agents are stateless turn-by-turn executors that don't introspect prior tool results' causal lineage. The 72h experiment measures whether `strace` works (it does, since 1992) and whether file hashing detects changes (it does, since `make`). Meanwhile, the network provenance concession — "mark opaque network dependency" for anything not proxied — silently voids the value proposition for the highest-entropy dependencies (PyPI fetches, API calls, container pulls). **SPADE** (Gehani & Tariq, "SPADE: Support for Provenance Auditing in Distributed Environments," Middleware 2012, https://github.com/ashish-gehani/SPADE) already demonstrated cross-layer provenance collection combining audit, LLVM, and network sources, with a proper query algebra — and even SPADE struggled with the "opaque network" problem a decade ago. This trial proposes to punt on the same problem and call it P0.

The workload signal section candidly admits "no public traces" for the actual artifact this claims to produce. Combined with the absence of a concrete consumer, the proposal reduces to: instrument SWE-bench runs with strace, produce a DAG nobody queries, and declare success if capture coverage is high. That's a systems exercise, not a research hypothesis.

## Hostile Verdict

**RED** — The mechanism is a relabeling of CamFlow/BuildXL observed-input tracking onto agent tool calls, with no identified consumer of the provenance graph and no hypothesis about what agent-infrastructure decision changes with this data versus without it.

