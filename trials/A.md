# Trial A: Agent-Aware CI Cache

_proponent=claude hostile=codex time=2026-05-29T08:12:09.439764Z_

## 1. The Sharp Claim (one sentence)

A coding-agent CI cache can safely skip repeated arbitrary shell/test commands by learning syscall-level file/env/network provenance on first execution and invalidating strictly on the observed dependency frontier, cutting edit-test-loop latency without requiring build-system annotations.

## 2. Mechanism (specific, implementable)

Run every agent-issued command through `agent-cache run -- <cmd>` inside a Linux sandbox/overlay workspace.

On cold execution:

- Trace process tree with eBPF or `strace` fallback: `open/openat/stat/access/getdents/readlink/execve`, env reads from `execve`, cwd, argv, uid/gid, locale, selected kernel/tool versions.
- Record read set: file path, inode/device, content hash, mode, mtime only as optimization.
- Record directory enumeration set: directory path plus sorted child names and hashes for glob-sensitive commands.
- Record executable/toolchain closure: interpreter, shared libs if practical, package lockfiles, `PATH` resolution result.
- Record write set: files created/modified/deleted under workspace, stdout/stderr, exit code, duration.
- Treat network as cache poison by default; allow cache only for explicitly mirrored endpoints or when response body hash is captured.

On lookup:

- Key by normalized command, cwd, env allowlist/full env policy, executable digest, platform image digest, and previous provenance schema.
- Rehash all observed read files and directory enumeration snapshots.
- Reject hit if any dependency changed, disappeared, or if a new untracked source of nondeterminism was detected last run.
- On hit, materialize write set into overlay, replay stdout/stderr/exit code, and emit a provenance explanation: “hit because only files outside read frontier changed.”

Agent-specific layer:

- Scope cache to agent trajectory/session and repo commit lineage.
- Bias caching toward commands agents repeat: `pytest`, `npm test`, `mypy`, `ruff`, `go test`, `cargo test`, package install/check commands.
- Expose “why miss” feedback to the agent so it can avoid low-value repeated commands.

## 3. Public Prior Art (>=4 entries; cite title, URL or repo, year, exact mechanism overlap, surviving delta)

1. **Bazel Remote Caching**, https://bazel.build/remote/caching, public Bazel docs, 2015+  
   Mechanism overlap: action cache maps action hashes to output metadata; action definition includes command line, declared inputs, output names, and environment variables; cache reuses build outputs across CI/developer machines.  
   Surviving delta: Bazel requires declared build actions and hermeticity discipline; A targets arbitrary coding-agent shell commands with dynamic syscall provenance and no build-rule authoring.

2. **BuildXL / Microsoft Build Accelerator**, https://github.com/microsoft/BuildXL, open source repo, 2020 public OSS; internal system older  
   Mechanism overlap: process sandboxing, observed file access logging, build cache, pip-level traces, large-scale distributed build output reuse. Its `TraceFile.md` documents per-process observed file operations persisted even for cache hits.  
   Surviving delta: this is the most dangerous overlap. A survives only if framed around agent-issued arbitrary CI/test commands, agent feedback loops, network/env policy, and public coding-agent workloads rather than “better BuildXL.”

3. **ReproZip: Using Provenance to Support Computational Reproducibility**, https://fchirigati.com/publication/2013-reprozip-tapp and PDF https://fchirigati.com/files/papers/chirigati-tapp2013.pdf, 2013  
   Mechanism overlap: traces system calls to capture files, environment, and dependencies needed to reproduce command executions.  
   Surviving delta: ReproZip packages and replays computational experiments; it is not an online invalidating cache for repeated coding-agent CI commands.

4. **Nix / NixOS reproducible build research**, https://nixos.org/research/, 2004+  
   Mechanism overlap: derivation-based build identity, isolated builds, content-addressed store, binary cache reuse.  
   Surviving delta: Nix needs packaging/derivation boundaries; A claims zero-annotation dynamic provenance for ad hoc commands agents actually run inside existing repos.

5. **ccache**, https://ccache.dev/manual/latest.html, 2002+  
   Mechanism overlap: command-result reuse for compiler invocations using source/options/header dependency information; strict invalidation is central to correctness.  
   Surviving delta: ccache is compiler-specific; A generalizes to arbitrary test/build/lint/install commands and captures dynamic process-tree provenance.

6. **Tup file-based build system**, https://github.com/gittup/tup and https://gittup.org/tup/manual.html, 2009+  
   Mechanism overlap: file-based dependency graph and minimal rebuilds based on file changes.  
   Surviving delta: Tup is a build system with explicit DAG semantics; A is a transparent cache around agent tool calls.

## 4. Workload Signal (does the workload exist publicly? if no public traces, say "no public traces")

Public workload signal exists, but it is imperfect.

- SWE-agent documents trajectory output files: https://swe-agent.com/latest/usage/trajectories/
- Public SWE-agent trajectory datasets exist, for example https://huggingface.co/datasets/nebius/SWE-agent-trajectories
- OpenHands/SWE-bench ecosystems publish agent runs and evaluation artifacts, though command-level trace completeness varies.
- Public repos in SWE-bench provide realistic edit-test loops, but many traces are model/tool logs rather than OS-level provenance traces.

So: public agent trajectories exist; public syscall-level traces for coding-agent CI loops are likely not available.

## 5. 72h P0 Experiment (what to build, what to measure, what counts as a positive signal)

Build a Linux prototype around `strace -f` first, eBPF later.

Implementation:

- Wrapper: `agent-cache run -- pytest ...`
- Capture reads, directory listings, env, exec chain, stdout/stderr, exit code, write set.
- Store cache records in SQLite plus content blobs.
- Support `pytest`, `npm test`, `ruff`, `mypy`, `go test`, and generic shell commands.
- Conservative policy: any network access, `/tmp` nondeterminism, clock/random reads, or writes outside workspace disables caching.
- Replay only when all recorded inputs and directory listings match.

Workload:

- Take 20-50 SWE-bench repos/tasks.
- Reconstruct repeated agent-like loops: edit unrelated file, rerun test; edit relevant file, rerun test; run lint/test/install repeatedly.
- Optionally replay public SWE-agent/OpenHands command histories where available.

Measure:

- Hit rate by command class.
- End-to-end saved wall time.
- False-hit rate, checked by periodically executing cached commands for validation.
- Miss explanation categories.
- Tracing overhead on cold runs.
- Cache record size.

Positive signal:

- `>30%` wall-clock reduction on repeated edit-test loops.
- `0` false hits in validation sample.
- Cold-run overhead below `15%` for common test/lint commands.
- At least one nontrivial class where Bazel/Nix/ccache would not apply without repo migration.

## 6. Strongest Hostile Attack (the most damaging mechanism-overlap or 'not a paper' attack)

“This is BuildXL/Bazel/ReproZip for coding agents, with weaker correctness and no new systems idea.”

BuildXL already does sandboxed process execution, observed file access tracing, cache hits, distributed output reuse, and cache-miss analysis. Bazel already gives reliable CI-scale cache reuse when actions are declared. ReproZip already showed syscall provenance capture. A reviewer can say the only novelty is wrapping these known ideas around agent commands, which is an application/engineering paper, not ASPLOS/MLSys/SOSP.

## 7. Proponent Rebuttal (specific, no hand-waving)

Do not claim novelty in “dynamic dependency tracing” or “command caching.”

Claim novelty in the mismatch between coding-agent behavior and build-system assumptions:

- Agents issue repeated ad hoc commands outside declared build graphs.
- Agents often rerun tests after tiny edits, dependency installs, failed commands, and exploratory shell probes.
- Existing caches either need build integration, language specificity, or packaging discipline.
- The system can use agent trajectory context to decide when to trace, when to bypass, how to explain misses, and how to steer future tool use.
- Correctness can be intentionally conservative: cache only pure workspace-local commands with fully observed read/enumeration sets, and prove no false hits empirically by shadow execution.

The paper must present this as an **agent tool-result reuse substrate with strict provenance**, not as a generic build cache.

## 8. Risk Register (5+ ways this dies in review)

1. **BuildXL overlap is fatal**: dynamic observed-input build caching already exists at production scale.
2. **Correctness holes**: time, randomness, network, kernel state, daemons, hidden IPC, package managers, and databases can break replay.
3. **Low hit rate**: real agents may change relevant files often enough that cache reuse is modest.
4. **Tracing overhead**: syscall/eBPF provenance may erase gains for short commands.
5. **Benchmark weakness**: SWE-bench traces may not include enough repeated command behavior; synthetic loops look benchmark-only.
6. **Scope creep**: arbitrary command support can collapse into a giant policy matrix.
7. **Not venue-shaped**: without a crisp abstraction or formal invalidation model, this reads like tooling.
8. **Security concerns**: materializing cached writes and replaying outputs can hide flaky or malicious behavior.
9. **Build-system reviewers object**: they may argue the right answer is “use Bazel/Nix/Buck2,” not invent a transparent cache.
10. **Network/package-manager reality**: many expensive agent commands touch external registries, lockfiles, caches, or system state.

## 9. VERDICT: MUTATE

As stated, A is too close to BuildXL/Bazel/ReproZip and likely dies as “known build-cache machinery applied to agents.”

Mutate toward **ReplayFS / ToolCacheOS for coding-agent tool calls**, with agent trajectory context, conservative provenance, causal miss explanations, and public SWE-agent/OpenHands workload evidence as the core contribution.


---

## Hostile Counter-Attack

The core claim is overbroad: “safely skip repeated arbitrary shell/test commands” is exactly the hard part existing systems narrowed with hermetic action models, sandbox contracts, or domain-specific semantics. BuildXL already implements the dangerous center of this proposal: process sandboxing, observed file access logging, absent-path and directory dependency tracking, and cached output replay for build “pips” (Microsoft BuildXL, OSS 2020, https://github.com/microsoft/BuildXL). Bazel remote caching similarly proves the value of command/output reuse but only after forcing declared inputs, environment discipline, and action boundaries (Bazel Remote Caching, 2015+, https://bazel.build/remote/caching). This proposal mostly swaps explicit declarations for syscall observation, which is not a novelty moat; it is the known compromise BuildXL already occupies.

The safety story also collapses under “arbitrary shell.” Syscall tracing catches file reads, but not semantic dependencies on time, randomness, scheduling, kernel state, `/proc`, IPC, local daemons, databases, sockets, signals, resource limits, filesystem ordering quirks, or test isolation assumptions unless the system poisons so aggressively that hit rates become weak. Directory enumeration and negative dependency tracking are underspecified but essential: globbing, import discovery, test collection, package managers, and config discovery often depend on files that do not yet exist. ReproZip showed syscall provenance can package executions (2013, https://fchirigati.com/publication/2013-reprozip-tapp), but converting provenance into a sound online cache is much stricter than replaying an experiment.

The agent angle is the weakest surviving delta. “Agents repeat pytest/mypy/npm test” is a workload observation, not a defensible systems contribution. If the cache works, it is because it reimplements BuildXL-style dynamic dependency caching; if it is agent-scoped and conservative enough to be safe, the contribution shrinks to UI: “why miss” explanations and command-selection hints. That is useful product work, but not the sharp infrastructure claim being made.

## Hostile Verdict

MERGE

Merge into an “agent-facing policy and explanation layer over existing sandboxed build-cache/provenance systems.” Do not pitch as novel arbitrary-command CI caching; that claim is already occupied and likely unsound without BuildXL-grade restrictions.

