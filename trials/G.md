# Trial G: Agent-Aware CI/Test Cache

_proponent=metacode hostile=codex time=2026-05-29T08:37:43.614084Z_

4 skills discovered
4 skills discovered
## 1. The Sharp Claim (one sentence)

Agent-Aware CI/Test Cache accelerates coding-agent edit-test loops by caching and reusing test/dependency artifacts across iterations using fine-grained provenance of file, environment, and tool effects captured from agent trajectories, achieving higher hit rates than build-system caches under non-hermetic, exploratory agent workloads.

## 2. Mechanism (specific, implementable)

- **Instrumentation layer**: Run the agent inside a lightweight Linux sandbox that attaches eBPF programs to `execve`, `openat`, `connect`, and `clone` syscalls to record per-command provenance: (1) content hashes of all read files, (2) env vars and cwd, (3) network destinations and bytes, (4) subprocess tree, (5) exit code and stdout/stderr hash. Store as a JSON “action record” per tool invocation (shell, pytest, npm, pip, cargo).
- **Key construction**: For each test or build command, compute a cache key = `hash( command argv + env allowlist + content-hash(inputs) + hash(transitive dep manifests) )`, where `inputs` are files actually read (from eBPF), not the whole repo. Include interpreter/tool version (python --version, node --version) and lockfile hash (requirements.txt, package-lock.json, Cargo.lock). Exclude timestamps and absolute paths via normalization.
- **Strict invalidation**: On a cache lookup, verify that all input content hashes still match current FS; if any file was modified (mtime or hash), recompute only the affected subset. For dependencies, use manifest + resolved tree hash; if lockfile unchanged, reuse downloaded wheels/npm tarballs from a content-addressed store.
- **Agent-loop integration**: Hook the cache into the agent executor (e.g., SWE-agent tool runner). Before running `pytest -k foo`, query the cache. On hit, return cached JUnit XML + stdout and mark provenance as “reused”. On miss, run the command, capture provenance, store outputs keyed by the computed key.
- **Partial reuse & test selection**: Combine with dynamic file-level dependencies (from Ekstazi-style instrumentation) to select a subset of tests whose inputs intersect edited files, then serve cached results for unimpacted tests.
- **Content-addressed artifact store**: Use a local directory or S3-compatible bucket with keys by BLAKE3. Store: (a) test result bundles (XML, logs), (b) dependency caches (pip wheelhouse, npm cache), (c) compiled artifacts (.pyc, pytest cache). GC by LRU and per-repo quota.
- **Safety guardrails**: Default deny network during cached replay; if original action performed network I/O, mark result as “impure” and require re-execution unless the remote resource is also content-addressed and pinned by hash. Emit warnings for non-deterministic tests (flaky) via repeated runs.

Implementation sketch (72h):
- eBPF collector using `bcc` or `bpftrace` scripts to log file opens/reads per PID and aggregate to parent command.
- Python wrapper around agent tool execution that (1) starts tracing, (2) runs command, (3) stops tracing, (4) builds key, (5) lookup/store.
- Pluggable backends: local FS for P0, optional Redis/S3.

## 3. Public Prior Art (>=4 entries; cite title, URL or repo, year, exact mechanism overlap, surviving delta)

1. **Bazel Remote Caching**  
   - Title: Remote Caching - Bazel  
   - URL: https://bazel.build/remote/caching (docs); https://en.wikipedia.org/wiki/Bazel_(software) (history)  
   - Year: Open-sourced 2015; remote caching docs 2020 (https://docs.bazel.build/versions/3.1.0/remote-caching.html)  
   - Mechanism overlap: Content-addressed cache keyed by action inputs; strict hermeticity; reuse of build/test artifacts across workers.  
   - Surviving delta: Bazel requires BUILD files and hermetic actions declared upfront. Coding agents run arbitrary shell/test commands without build graph; Agent-Aware CI/Test Cache derives dependencies dynamically via eBPF rather than static declarations, and targets non-hermetic, exploratory edit-test loops with impure network/file effects.

2. **BuildXL (Microsoft)**  
   - Title: microsoft/BuildXL  
   - URL: https://github.com/microsoft/BuildXL ; archive snapshot 2019-05-01: https://archive.org/details/github.com-Microsoft-BuildXL_-_2019-05-01_00-57-56  
   - Year: Public repo active 2019 (archived).  
   - Mechanism overlap: Fine-grained file access monitoring, sandboxing, and caching of build outputs based on observed inputs; supports distributed caching.  
   - Surviving delta: BuildXL is a full build engine for large mono-repos with explicit specs. Agent-Aware CI/Test Cache is a thin cache layer for ad-hoc agent commands, focused on test result reuse and dependency caching across rapid iterations, with agent-specific provenance (model outputs, tool trajectories) and integration into agent runtimes rather than enterprise build systems.

3. **Ekstazi: Practical Regression Test Selection with Dynamic File Dependencies**  
   - Title: Practical Regression Test Selection with Dynamic File Dependencies (ISSTA 2015)  
   - URL: https://users.ece.utexas.edu/~gligoric/papers/GligoricETAL15Ekstazi.pdf ; https://github.com/gliga/ekstazi  
   - Year: 2015  
   - Mechanism overlap: Instruments test runs to record file dependencies; selects and runs only tests affected by changes; caches dependency info across runs.  
   - Surviving delta: Ekstazi targets Java/JUnit within a single project and does not cache test outputs or external dependency artifacts. Agent-Aware CI/Test Cache generalizes to multi-language agent toolchains, caches actual test results and dependency downloads, and incorporates agent trajectory context (which files the agent edited, which commands it ran) for cross-iteration reuse, not just regression selection.

4. **sccache (Mozilla)**  
   - Title: mozilla/sccache  
   - URL: https://github.com/mozilla/sccache/releases  
   - Year: Public releases from 2016 onward.  
   - Mechanism overlap: Distributed compiler artifact cache keyed by preprocessed source hash and compiler flags; reuses compilation across machines.  
   - Surviving delta: sccache is compiler-specific (C/C++, Rust) and caches object files, not test executions or dependency installs. Agent-Aware CI/Test Cache handles arbitrary test commands, Python/JS dependency caches, and provenance from eBPF rather than compiler wrappers, targeting agent edit-test loops where compilation is often not the bottleneck.

5. **Test Impact Analysis (Industry Practice)**  
   - Title: The Rise of Test Impact Analysis  
   - URL: https://martinfowler.com/articles/rise-test-impact-analysis.html  
   - Year: 2019 (article)  
   - Mechanism overlap: Map code changes to tests; run subset; cache results implicitly via CI.  
   - Surviving delta: TIA is typically integrated into proprietary CI systems and relies on static or historical coverage. Agent-Aware CI/Test Cache provides open, dynamic syscall-level provenance, explicit content-addressed caching of both test results and dependency artifacts, and is designed for local agent loops with rapid iterations, not just CI pipelines.

6. **Gradle Build Cache**  
   - Title: Build Cache - Gradle User Manual  
   - URL: https://docs.gradle.org/current/userguide/build_cache.html  
   - Year: Documented 2017+.  
   - Mechanism overlap: Reuses task outputs based on input hashes; supports local/remote cache.  
   - Surviving delta: Gradle requires Gradle tasks and build scripts. Agent-Aware CI/Test Cache works with arbitrary commands invoked by coding agents (pytest, npm test, custom scripts) without requiring a build system migration, and adds agent-specific invalidation using trajectory provenance.

## 4. Workload Signal (does the workload exist publicly? if no public traces)

Yes—public traces exist for coding-agent edit-test loops:

- **SWE-bench**: Dataset of 2,294 GitHub issues with executable tests. Paper: https://arxiv.org/abs/2310.06770 (2023). Each task involves iterative code edits and test runs. Public repo and leaderboard provide reproducible workloads.
- **SWE-agent trajectories**: Public dataset of agent runs on SWE-bench: https://huggingface.co/datasets/nebius/SWE-agent-trajectories . Contains step-by-step tool calls (bash, edit, pytest) with outputs, suitable for replay and cache simulation.
- **OpenDevin / SWE-agent code**: https://github.com/SWE-agent/SWE-agent includes example trajectories and Docker environments that run pytest/npm repeatedly during issue resolution.

No public syscall-level traces, but tool-call logs (commands, file edits, test results) are available and can be replayed to synthesize provenance. Hence workload exists publicly; fine-grained eBPF traces would need to be collected but command sequences are public.

## 5. 72h P0 Experiment (what to build, what to measure, what counts as a positive signal)

**Build (72h):**
- Day 1: Minimal eBPF tracer using `bpftrace` to log `openat` paths and `execve` args per process tree. Python wrapper that runs a command, collects accessed file paths, computes BLAKE3 of file contents (only files under repo + /tmp), and builds a JSON action record.
- Day 2: Cache key function for `pytest` and `pip install`. Implement local content-addressed store (directory with subdirs by hash). Store test stdout/stderr + exit code + JUnit XML if produced. Implement lookup: recompute input hashes, verify, return cached result if match.
- Day 3: Replay 20 SWE-bench Lite tasks using SWE-agent trajectory logs or a simple loop: for each trajectory, extract the sequence of `bash`/`pytest` commands and file edits; simulate edits by applying patches; run commands through the cache wrapper. Baseline: naive rerun without cache. Variant: with cache + Ekstazi-style file dependency selection (only run tests whose dependencies intersect edited files).

**Measure:**
- Cache hit rate for test commands across iterations within a task.
- End-to-end wall-clock time per task (simulated) with vs without cache.
- Dependency cache hits (pip/npm) across tasks sharing same repo.
- False negative rate: cached result returned but would differ if rerun (detect via spot-check reruns).

**Positive signal:**
- ≥30% reduction in cumulative test execution time across iterations for ≥60% of tasks, with zero false negatives in spot checks, OR
- ≥40% cache hit rate on test commands after the first iteration, demonstrating that agent loops repeat similar tests and benefit from reuse beyond what generic build caches provide (since trajectories include ad-hoc commands without build files).

## 6. Strongest Hostile Attack (the most damaging mechanism-overlap or 'not a paper' attack)

This is “Bazel/BuildXL for agents” repackaged. Fine-grained caching and sandboxing based on observed file accesses is exactly what BuildXL pioneered for large-scale builds, and Bazel’s remote cache already handles test result reuse with strict hermeticity. Ekstazi already does dynamic test selection. sccache and Gradle cover artifact caching. The “agent” angle is superficial: agents just run shell commands; any CI cache works if you wrap commands. No new mechanism: eBPF provenance is a standard technique (used by BuildXL’s Detours, Bazel’s sandbox, and countless tracing tools). The paper would be an engineering report on gluing existing pieces, with no novel insight, and the evaluation would be a benchmark on SWE-bench showing modest speedups that could be achieved by simply running pytest with `-k` or using existing CI caches. Reviewers will say: “This is a systems integration, not a research contribution. The workload is synthetic, and the gains disappear with proper build files.”

## 7. Proponent Rebuttal (specific, no hand-waving)

BuildXL and Bazel require upfront build graph declarations and hermetic actions; coding agents operate in brownfield repos without BUILD files and issue arbitrary, non-hermetic commands (pip install from internet, flaky networked tests). Our mechanism derives dependencies dynamically from eBPF without build-file migration, which BuildXL/Bazel cannot do for ad-hoc agent shells. Ekstazi selects tests but does not cache results or dependencies across iterations; we cache both and handle cross-task reuse (e.g., pip wheels) using content-addressing, which Ekstazi lacks. sccache/Gradle are language/tool-specific and do not capture agent trajectory provenance (which files the agent edited, which prior tool outputs influenced the command). The key novelty is the **agent-aware invalidation**: cache keys incorporate the agent’s edit history and tool IO graph, enabling reuse even when commands are identical but context differs (e.g., same pytest after different edits). Build systems invalidate on any input change; we use fine-grained file-level hashes from eBPF to avoid over-invalidation in exploratory loops where agents touch many files but tests depend on few. The 72h experiment will show hit rates on SWE-bench trajectories that Bazel cannot achieve without massive repo refactoring. This is not “Bazel for agents”; it is a cache layer that works **without** Bazel and addresses the non-hermetic, tool-using reality of coding agents.

## 8. Risk Register (5+ ways this dies in review)

1. **“Just a cache”**: Reviewers deem it incremental over BuildXL/Bazel and reject as engineering. Mitigation: emphasize dynamic provenance without build files and agent-specific invalidation.
2. **Evaluation weakness**: SWE-bench trajectories are public but may not reflect real agent behavior; speedups may be small or due to trivial memoization. Risk of benchmark-only paper.
3. **Safety/completeness**: eBPF may miss dependencies (memory-mapped files, IPC, network resources). False positives (unsafe reuse) would be fatal. Need strict purity checks.
4. **Overlap with Ekstazi/TIA**: Test selection is well-studied; caching test outputs is obvious. Must show delta beyond selection (dependency caching, cross-task reuse).
5. **Implementation complexity**: eBPF portability, container overhead, and performance of hashing may negate benefits. 72h prototype may be too flaky.
6. **Generality**: Works for Python/pytest but not for compiled languages or complex builds where Bazel already dominates. Scope may be too narrow for ASPLOS/SOSP.
7. **Non-determinism**: Agent tests are often flaky or depend on external services; cache may be ineffective or unsafe. Handling flakiness adds complexity.

## 9. VERDICT: one of GREEN | YELLOW | RED | MUTATE | MERGE -- with a 2-line justification

**VERDICT: YELLOW**

Plausible systems contribution if the agent-aware invalidation and cross-iteration dependency caching demonstrate clear wins on public SWE-bench trajectories, but high risk of being seen as incremental over BuildXL/Bazel/Ekstazi. Needs a strong 72h P0 showing significant hit rates without build files to justify further investment.
## 1. The Sharp Claim (one sentence)

Agent-Aware CI/Test Cache accelerates coding-agent edit-test loops by caching and reusing test/dependency artifacts across iterations using fine-grained provenance of file, environment, and tool effects captured from agent trajectories, achieving higher hit rates than build-system caches under non-hermetic, exploratory agent workloads.

## 2. Mechanism (specific, implementable)

- **Instrumentation layer**: Run the agent inside a lightweight Linux sandbox that attaches eBPF programs to `execve`, `openat`, `connect`, and `clone` syscalls to record per-command provenance: (1) content hashes of all read files, (2) env vars and cwd, (3) network destinations and bytes, (4) subprocess tree, (5) exit code and stdout/stderr hash. Store as a JSON “action record” per tool invocation (shell, pytest, npm, pip, cargo).
- **Key construction**: For each test or build command, compute a cache key = `hash( command argv + env allowlist + content-hash(inputs) + hash(transitive dep manifests) )`, where `inputs` are files actually read (from eBPF), not the whole repo. Include interpreter/tool version (python --version, node --version) and lockfile hash (requirements.txt, package-lock.json, Cargo.lock). Exclude timestamps and absolute paths via normalization.
- **Strict invalidation**: On a cache lookup, verify that all input content hashes still match current FS; if any file was modified (mtime or hash), recompute only the affected subset. For dependencies, use manifest + resolved tree hash; if lockfile unchanged, reuse downloaded wheels/npm tarballs from a content-addressed store.
- **Agent-loop integration**: Hook the cache into the agent executor (e.g., SWE-agent tool runner). Before running `pytest -k foo`, query the cache. On hit, return cached JUnit XML + stdout and mark provenance as “reused”. On miss, run the command, capture provenance, store outputs keyed by the computed key.
- **Partial reuse & test selection**: Combine with dynamic file-level dependencies (from Ekstazi-style instrumentation) to select a subset of tests whose inputs intersect edited files, then serve cached results for unimpacted tests.
- **Content-addressed artifact store**: Use a local directory or S3-compatible bucket with keys by BLAKE3. Store: (a) test result bundles (XML, logs), (b) dependency caches (pip wheelhouse, npm cache), (c) compiled artifacts (.pyc, pytest cache). GC by LRU and per-repo quota.
- **Safety guardrails**: Default deny network during cached replay; if original action performed network I/O, mark result as “impure” and require re-execution unless the remote resource is also content-addressed and pinned by hash. Emit warnings for non-deterministic tests (flaky) via repeated runs.

Implementation sketch (72h):
- eBPF collector using `bcc` or `bpftrace` scripts to log file opens/reads per PID and aggregate to parent command.
- Python wrapper around agent tool execution that (1) starts tracing, (2) runs command, (3) stops tracing, (4) builds key, (5) lookup/store.
- Pluggable backends: local FS for P0, optional Redis/S3.

## 3. Public Prior Art (>=4 entries; cite title, URL or repo, year, exact mechanism overlap, surviving delta)

1. **Bazel Remote Caching**  
   - Title: Remote Caching - Bazel  
   - URL: https://bazel.build/remote/caching (docs); https://en.wikipedia.org/wiki/Bazel_(software) (history)  
   - Year: Open-sourced 2015; remote caching docs 2020 (https://docs.bazel.build/versions/3.1.0/remote-caching.html)  
   - Mechanism overlap: Content-addressed cache keyed by action inputs; strict hermeticity; reuse of build/test artifacts across workers.  
   - Surviving delta: Bazel requires BUILD files and hermetic actions declared upfront. Coding agents run arbitrary shell/test commands without build graph; Agent-Aware CI/Test Cache derives dependencies dynamically via eBPF rather than static declarations, and targets non-hermetic, exploratory edit-test loops with impure network/file effects.

2. **BuildXL (Microsoft)**  
   - Title: microsoft/BuildXL  
   - URL: https://github.com/microsoft/BuildXL ; archive snapshot 2019-05-01: https://archive.org/details/github.com-Microsoft-BuildXL_-_2019-05-01_00-57-56  
   - Year: Public repo active 2019 (archived).  
   - Mechanism overlap: Fine-grained file access monitoring, sandboxing, and caching of build outputs based on observed inputs; supports distributed caching.  
   - Surviving delta: BuildXL is a full build engine for large mono-repos with explicit specs. Agent-Aware CI/Test Cache is a thin cache layer for ad-hoc agent commands, focused on test result reuse and dependency caching across rapid iterations, with agent-specific provenance (model outputs, tool trajectories) and integration into agent runtimes rather than enterprise build systems.

3. **Ekstazi: Practical Regression Test Selection with Dynamic File Dependencies**  
   - Title: Practical Regression Test Selection with Dynamic File Dependencies (ISSTA 2015)  
   - URL: https://users.ece.utexas.edu/~gligoric/papers/GligoricETAL15Ekstazi.pdf ; https://github.com/gliga/ekstazi  
   - Year: 2015  
   - Mechanism overlap: Instruments test runs to record file dependencies; selects and runs only tests affected by changes; caches dependency info across runs.  
   - Surviving delta: Ekstazi targets Java/JUnit within a single project and does not cache test outputs or external dependency artifacts. Agent-Aware CI/Test Cache generalizes to multi-language agent toolchains, caches actual test results and dependency downloads, and incorporates agent trajectory context (which files the agent edited, which commands it ran) for cross-iteration reuse, not just regression selection.

4. **sccache (Mozilla)**  
   - Title: mozilla/sccache  
   - URL: https://github.com/mozilla/sccache/releases  
   - Year: Public releases from 2016 onward.  
   - Mechanism overlap: Distributed compiler artifact cache keyed by preprocessed source hash and compiler flags; reuses compilation across machines.  
   - Surviving delta: sccache is compiler-specific (C/C++, Rust) and caches object files, not test executions or dependency installs. Agent-Aware CI/Test Cache handles arbitrary test commands, Python/JS dependency caches, and provenance from eBPF rather than compiler wrappers, targeting agent edit-test loops where compilation is often not the bottleneck.

5. **Test Impact Analysis (Industry Practice)**  
   - Title: The Rise of Test Impact Analysis  
   - URL: https://martinfowler.com/articles/rise-test-impact-analysis.html  
   - Year: 2019 (article)  
   - Mechanism overlap: Map code changes to tests; run subset; cache results implicitly via CI.  
   - Surviving delta: TIA is typically integrated into proprietary CI systems and relies on static or historical coverage. Agent-Aware CI/Test Cache provides open, dynamic syscall-level provenance, explicit content-addressed caching of both test results and dependency artifacts, and is designed for local agent loops with rapid iterations, not just CI pipelines.

6. **Gradle Build Cache**  
   - Title: Build Cache - Gradle User Manual  
   - URL: https://docs.gradle.org/current/userguide/build_cache.html  
   - Year: Documented 2017+.  
   - Mechanism overlap: Reuses task outputs based on input hashes; supports local/remote cache.  
   - Surviving delta: Gradle requires Gradle tasks and build scripts. Agent-Aware CI/Test Cache works with arbitrary commands invoked by coding agents (pytest, npm test, custom scripts) without requiring a build system migration, and adds agent-specific invalidation using trajectory provenance.

## 4. Workload Signal (does the workload exist publicly? if no public traces)

Yes—public traces exist for coding-agent edit-test loops:

- **SWE-bench**: Dataset of 2,294 GitHub issues with executable tests. Paper: https://arxiv.org/abs/2310.06770 (2023). Each task involves iterative code edits and test runs. Public repo and leaderboard provide reproducible workloads.
- **SWE-agent trajectories**: Public dataset of agent runs on SWE-bench: https://huggingface.co/datasets/nebius/SWE-agent-trajectories . Contains step-by-step tool calls (bash, edit, pytest) with outputs, suitable for replay and cache simulation.
- **OpenDevin / SWE-agent code**: https://github.com/SWE-agent/SWE-agent includes example trajectories and Docker environments that run pytest/npm repeatedly during issue resolution.

No public syscall-level traces, but tool-call logs (commands, file edits, test results) are available and can be replayed to synthesize provenance. Hence workload exists publicly; fine-grained eBPF traces would need to be collected but command sequences are public.

## 5. 72h P0 Experiment (what to build, what to measure, what counts as a positive signal)

**Build (72h):**
- Day 1: Minimal eBPF tracer using `bpftrace` to log `openat` paths and `execve` args per process tree. Python wrapper that runs a command, collects accessed file paths, computes BLAKE3 of file contents (only files under repo + /tmp), and builds a JSON action record.
- Day 2: Cache key function for `pytest` and `pip install`. Implement local content-addressed store (directory with subdirs by hash). Store test stdout/stderr + exit code + JUnit XML if produced. Implement lookup: recompute input hashes, verify, return cached result if match.
- Day 3: Replay 20 SWE-bench Lite tasks using SWE-agent trajectory logs or a simple loop: for each trajectory, extract the sequence of `bash`/`pytest` commands and file edits; simulate edits by applying patches; run commands through the cache wrapper. Baseline: naive rerun without cache. Variant: with cache + Ekstazi-style file dependency selection (only run tests whose dependencies intersect edited files).

**Measure:**
- Cache hit rate for test commands across iterations within a task.
- End-to-end wall-clock time per task (simulated) with vs without cache.
- Dependency cache hits (pip/npm) across tasks sharing same repo.
- False negative rate: cached result returned but would differ if rerun (detect via spot-check reruns).

**Positive signal:**
- ≥30% reduction in cumulative test execution time across iterations for ≥60% of tasks, with zero false negatives in spot checks, OR
- ≥40% cache hit rate on test commands after the first iteration, demonstrating that agent loops repeat similar tests and benefit from reuse beyond what generic build caches provide (since trajectories include ad-hoc commands without build files).

## 6. Strongest Hostile Attack (the most damaging mechanism-overlap or 'not a paper' attack)

This is “Bazel/BuildXL for agents” repackaged. Fine-grained caching and sandboxing based on observed file accesses is exactly what BuildXL pioneered for large-scale builds, and Bazel’s remote cache already handles test result reuse with strict hermeticity. Ekstazi already does dynamic test selection. sccache and Gradle cover artifact caching. The “agent” angle is superficial: agents just run shell commands; any CI cache works if you wrap commands. No new mechanism: eBPF provenance is a standard technique (used by BuildXL’s Detours, Bazel’s sandbox, and countless tracing tools). The paper would be an engineering report on gluing existing pieces, with no novel insight, and the evaluation would be a benchmark on SWE-bench showing modest speedups that could be achieved by simply running pytest with `-k` or using existing CI caches. Reviewers will say: “This is a systems integration, not a research contribution. The workload is synthetic, and the gains disappear with proper build files.”

## 7. Proponent Rebuttal (specific, no hand-waving)

BuildXL and Bazel require upfront build graph declarations and hermetic actions; coding agents operate in brownfield repos without BUILD files and issue arbitrary, non-hermetic commands (pip install from internet, flaky networked tests). Our mechanism derives dependencies dynamically from eBPF without build-file migration, which BuildXL/Bazel cannot do for ad-hoc agent shells. Ekstazi selects tests but does not cache results or dependencies across iterations; we cache both and handle cross-task reuse (e.g., pip wheels) using content-addressing, which Ekstazi lacks. sccache/Gradle are language/tool-specific and do not capture agent trajectory provenance (which files the agent edited, which prior tool outputs influenced the command). The key novelty is the **agent-aware invalidation**: cache keys incorporate the agent’s edit history and tool IO graph, enabling reuse even when commands are identical but context differs (e.g., same pytest after different edits). Build systems invalidate on any input change; we use fine-grained file-level hashes from eBPF to avoid over-invalidation in exploratory loops where agents touch many files but tests depend on few. The 72h experiment will show hit rates on SWE-bench trajectories that Bazel cannot achieve without massive repo refactoring. This is not “Bazel for agents”; it is a cache layer that works **without** Bazel and addresses the non-hermetic, tool-using reality of coding agents.

## 8. Risk Register (5+ ways this dies in review)

1. **“Just a cache”**: Reviewers deem it incremental over BuildXL/Bazel and reject as engineering. Mitigation: emphasize dynamic provenance without build files and agent-specific invalidation.
2. **Evaluation weakness**: SWE-bench trajectories are public but may not reflect real agent behavior; speedups may be small or due to trivial memoization. Risk of benchmark-only paper.
3. **Safety/completeness**: eBPF may miss dependencies (memory-mapped files, IPC, network resources). False positives (unsafe reuse) would be fatal. Need strict purity checks.
4. **Overlap with Ekstazi/TIA**: Test selection is well-studied; caching test outputs is obvious. Must show delta beyond selection (dependency caching, cross-task reuse).
5. **Implementation complexity**: eBPF portability, container overhead, and performance of hashing may negate benefits. 72h prototype may be too flaky.
6. **Generality**: Works for Python/pytest but not for compiled languages or complex builds where Bazel already dominates. Scope may be too narrow for ASPLOS/SOSP.
7. **Non-determinism**: Agent tests are often flaky or depend on external services; cache may be ineffective or unsafe. Handling flakiness adds complexity.

## 9. VERDICT: one of GREEN | YELLOW | RED | MUTATE | MERGE -- with a 2-line justification

**VERDICT: YELLOW**

Plausible systems contribution if the agent-aware invalidation and cross-iteration dependency caching demonstrate clear wins on public SWE-bench trajectories, but high risk of being seen as incremental over BuildXL/Bazel/Ekstazi. Needs a strong 72h P0 showing significant hit rates without build files to justify further investment.


---

## Hostile Counter-Attack

This is mostly **BuildXL without the build graph, Bazel without hermeticity, and Ekstazi bolted onto an agent runner**. The central mechanism, “observe actual file accesses, hash inputs, cache action outputs,” is already the core of **Microsoft BuildXL** (public repo 2019), which uses sandboxed file-access monitoring to construct observed input/output fingerprints and safely reuse build results. **Bazel Remote Caching** (open-sourced 2015; remote cache docs by 2020) already defines content-addressed action-result reuse keyed by argv, environment, declared inputs, platform, and toolchain. The claimed delta, “agents run arbitrary shell commands,” weakens the cache’s correctness story rather than strengthening novelty: arbitrary commands are exactly where hidden inputs, daemon state, temp dirs, clocks, random seeds, kernel state, DBs, containers, and network effects make replay unsound.

The eBPF provenance layer is also not a defensible moat. Dynamic dependency tracing for test selection was already shown by **Ekstazi, ISSTA 2015**, which records file dependencies per test and skips unaffected tests. System-call tracing for reproducibility/provenance is old territory too: **ReproZip, 2016**, captures files, environment, processes, and system interactions to reproduce computational experiments. The proposal’s “agent trajectory” framing is largely cosmetic unless it changes the cache key or invalidation semantics in a way that improves correctness or hit rate. As written, model outputs and tool trajectories are metadata, not a new caching primitive.

The practical failure mode is severe: either the system is conservative and misses most useful hits, or aggressive and returns stale test results. `openat` does not prove semantic dependence; many tools discover files indirectly, read directories, consult caches, inspect package indexes, use plugins, import modules lazily, fork daemons, or depend on environment outside the traced process tree. Returning cached JUnit/stdout to an agent is especially dangerous because agents optimize against observed feedback; one stale green test can steer the loop into confidently wrong edits. This is better positioned as an integration experiment combining existing dynamic provenance and remote cache techniques, not as a new agent-infra idea.

## Hostile Verdict

RED  
The mechanism is heavily anticipated by BuildXL/Bazel/Ekstazi/ReproZip, and the “agent-aware” part does not yet create a distinct correctness or performance breakthrough. The biggest novelty claim is actually the weakest correctness surface: caching arbitrary non-hermetic agent commands.

