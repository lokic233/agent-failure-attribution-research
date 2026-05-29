# Adversarial Trial: Idea A — Agent-Aware CI Cache

**Idea:** Arbitrary command cache for coding agents using dynamic syscall/eBPF provenance + strict invalidation.

---

## 1. The Sharp Claim (one sentence)

Coding agents waste 40–80% of their edit-test loop time re-running commands (tests, linters, type-checkers, builds) whose inputs have not changed since the last iteration, and a syscall-traced, content-addressed command cache with strict provenance-based invalidation can eliminate this redundancy without requiring build-system-specific integration or declared dependency manifests.

---

## 2. Mechanism (specific, implementable)

**Core idea:** Intercept every command the agent executes inside its sandbox. For each command invocation, trace (via eBPF on Linux ≥5.8, or ptrace fallback) all file reads, file writes, environment variable accesses, and network syscalls. Construct a *provenance record*: a content-addressed key composed of `hash(command + args + {hash(f) for f in files_read} + {env_vars_accessed} + tool_versions)`. Store the mapping `provenance_key → {stdout, stderr, exit_code, files_written}`. On subsequent invocations of the same command, recompute the key from current file contents; on cache hit, replay the stored outputs and write the cached output files, skipping actual execution.

**Specific components:**

1. **Tracer layer (eBPF preferred, ptrace fallback):** Attach eBPF probes to `openat`, `read`, `write`, `execve`, `getenv`-equivalent accesses (via `/proc/self/environ` reads), `connect`/`sendto` (network). On first execution of any command, record the set of files read (with content hashes) and files written (with content hashes). eBPF is chosen over ptrace for lower overhead (<5% vs. 20–50% for ptrace on syscall-heavy workloads) and no TOCTOU races between trace and actual I/O. Fallback to ptrace+seccomp on older kernels.

2. **Provenance key construction:** For each traced command, the key is:
   ```
   SHA256(canonical(cmd, args) || sorted({path: SHA256(content) for path in files_read}) || sorted({k: v for k,v in env_vars_accessed}) || network_access_flag)
   ```
   If the command accessed the network, the result is marked **non-cacheable** (conservative default; opt-in network caching for known-deterministic fetches like content-addressed package managers).

3. **Cache store:** Local content-addressed store (similar to Nix store or CAS). Each entry: `{key, stdout, stderr, exit_code, written_files: [{path, content_hash, permissions}], timestamp, ttl}`. Eviction policy: LRU with configurable max size.

4. **Replay on hit:** Before executing a command, check if a provenance key can be computed from declared or previously-observed inputs. If so, look up the cache. On hit: write cached output files to disk, replay stdout/stderr to the agent, return cached exit code. The agent sees identical behavior.

5. **Strict invalidation:** Any change to any file in the `files_read` set (by content hash) invalidates the entry. Any new file appearing in a directory that was `readdir`'d invalidates directory-scanning entries. Environment variable changes invalidate. This is *conservative*: false invalidation (cache miss on unchanged semantics) is acceptable; false cache hits are not.

6. **Agent integration:** The cache sits as a transparent wrapper around the agent's shell executor. No agent code changes required — the wrapper intercepts `exec` calls. An optional API exposes cache hit/miss statistics to the agent's planner for cost-aware decision-making (e.g., "this test suite is fully cached, run it to confirm; that one will take 90s").

**Key design choices:**
- Network-accessing commands are not cached by default (strict correctness).
- Commands that read `/dev/urandom`, timestamps, or PIDs are marked non-deterministic and excluded.
- First run of every unique command pays tracing overhead (~3–8% with eBPF); subsequent cache hits skip execution entirely.
- The system does NOT require the agent to declare dependencies — they are discovered dynamically.

---

## 3. Public Prior Art (>=4 entries)

### 3.1. Riker — Always-Correct and Fast Incremental Builds from Simple Specifications
- **Citation:** Curtsinger & Barowy, USENIX ATC 2022
- **URL:** https://www.usenix.org/conference/atc22/presentation/curtsinger
- **Mechanism:** Uses ptrace to intercept file-system syscalls during Make-based builds, automatically discovering true dependencies. Enables correct incremental rebuilds without explicit dependency declarations.
- **Overlap:** Core mechanism is nearly identical — syscall-level interception to discover file I/O for caching/incremental execution. Riker builds provenance records from traced file accesses and uses them for invalidation.
- **Surviving delta:** (1) Riker is build-system-specific (wraps Make); this targets arbitrary agent commands including tests, linters, formatters, type-checkers, and custom scripts. (2) Riker uses ptrace (20–50% overhead); this proposes eBPF (<5% overhead). (3) Riker does not address the agent workload pattern (rapid iterative single-file edits with repeated full-suite runs). (4) Riker has no agent-facing API for cache-aware planning.

### 3.2. BuildXL (Microsoft Build Accelerator)
- **Citation:** Microsoft, open-sourced 2019
- **URL:** https://github.com/microsoft/BuildXL
- **Mechanism:** Sandboxes every build process and intercepts all file-system accesses (Detours on Windows, ptrace on Linux, kext on macOS) to determine actual inputs/outputs. Uses content-hash-based caching with observed dependencies.
- **Overlap:** Same fundamental approach — observe I/O, hash inputs, cache outputs. BuildXL's "observed file accesses" and content-hash keying is mechanistically very close.
- **Surviving delta:** (1) BuildXL is a full build orchestration engine, not a transparent command wrapper. (2) It requires a BuildXL-specific build specification (not arbitrary commands). (3) It does not target agent workloads or agent-specific patterns (rapid single-file edits). (4) No eBPF — uses ptrace/Detours with higher overhead.

### 3.3. fabricate — Python build tool with strace-based dependency detection
- **Citation:** brushtechnology, 2009–2019
- **URL:** https://github.com/brushtechnology/fabricate
- **Mechanism:** Uses strace (Linux) or file-timestamp comparison to automatically detect which files each build command reads and writes. Performs incremental rebuilds based on discovered dependencies.
- **Overlap:** Automatic dependency discovery via syscall tracing for command-level caching. Nearly identical in concept to the per-command provenance approach.
- **Surviving delta:** (1) fabricate is a build tool, not a general command cache. (2) strace-based (very high overhead, 2–10x slowdown). (3) No content-addressable caching — uses timestamps, which are weaker for correctness. (4) Unmaintained since 2019. (5) No agent workload awareness.

### 3.4. tup — Build system with FUSE-based dependency tracking
- **Citation:** Mike Shal, 2009–present
- **URL:** https://gittup.org/tup/
- **Mechanism:** Uses FUSE to interpose on the filesystem and monitor which files each build command reads/writes. Maintains a dependency DAG in SQLite for precise incremental rebuilds. Uses inotify to detect source changes.
- **Overlap:** OS-level automatic dependency discovery for correct incremental execution. FUSE interposition is another mechanism for the same goal.
- **Surviving delta:** (1) FUSE has higher per-operation overhead than eBPF and requires kernel module. (2) tup is a build system with its own DAG scheduler, not a transparent cache. (3) No content-addressable output caching. (4) No agent integration.

### 3.5. Bazel Remote Cache / Action Cache
- **Citation:** Google, 2015–present
- **URL:** https://bazel.build/remote/caching
- **Mechanism:** Content-hash-based action cache where each build action is keyed by `hash(command + inputs + toolchain)`. Supports remote caching and remote execution. Requires hermetic build rules with explicitly declared inputs/outputs.
- **Overlap:** Content-addressed command caching is the same abstract idea. Bazel's action cache is the production gold standard.
- **Surviving delta:** (1) Bazel requires explicit dependency declarations (BUILD files) — this discovers them automatically. (2) Bazel cannot cache arbitrary commands outside its build graph. (3) Bazel is not designed for the agent edit-test pattern. (4) No dynamic provenance.

### 3.6. PASS — Provenance-Aware Storage System
- **Citation:** Muniswamy-Reddy et al., USENIX 2006
- **URL:** https://www.usenix.org/legacy/events/usenix06/tech/muniswamy-reddy.html
- **Mechanism:** Modified Linux kernel to automatically record provenance (which processes read/write which files) at the OS level, building a provenance graph for data lineage.
- **Overlap:** OS-level automatic provenance tracking of file I/O.
- **Surviving delta:** (1) PASS is a storage/lineage system, not a cache. (2) Kernel-modified approach is impractical for containers; eBPF is deployable without kernel mods. (3) No caching semantics, no replay. (4) 20-year-old system with no agent relevance.

---

## 4. Workload Signal

**Partial public signal exists, but no complete public traces.**

**Evidence that the workload pattern is real:**

1. **SWE-bench task logs** (public): SWE-agent, OpenHands, and Agentless all run `pytest` suites repeatedly during single-task resolution. SWE-agent's paper (Yang et al., NeurIPS 2024) shows agents averaging 15–30 tool calls per task, with test execution being the dominant time cost. Public SWE-bench Docker images include the test infrastructure.

2. **OpenHands evaluation traces** (partially public): OpenHands reports that running SWE-bench Verified takes ~1 hour on a single machine with Docker optimization. Their blog (https://www.openhands.dev/blog/evaluation-of-llms-as-coding-agents-on-swe-bench-at-30x-speed) documents that test suite execution dominates wall-clock time.

3. **Cursor/Codex/Devin usage patterns** (inferred from public docs): OpenAI Codex documentation describes agents running in sandboxes with iterative edit-test loops. Cursor's architecture (public blog posts) shows repeated lint/test cycles during AI-assisted development.

4. **Quantitative gap:** No public dataset provides per-command provenance traces (which files each test command read/wrote) for agent edit-test loops. The key missing data is: *what fraction of commands in a multi-iteration agent session have unchanged inputs?* This must be measured in the P0 experiment.

**Assessment:** The workload exists (agents run repeated commands in edit-test loops), but the *cacheability signal* (what fraction of those commands have unchanged provenance across iterations) has no public measurement. The hypothesis that 40–80% of commands are redundant is plausible but unproven.

---

## 5. 72h P0 Experiment

### What to build (48h implementation budget)

1. **Minimal syscall-traced command cache (ptrace-based, eBPF stretch goal):**
   - Python/C wrapper that interposes on `execve` calls inside a Docker container.
   - Uses `ptrace` (or `strace -f -e trace=openat,read,write,execve`) to capture file reads/writes for each command.
   - Computes content-hash-based provenance key from observed file reads.
   - Stores `{key → (stdout, stderr, exit_code, files_written)}` in a local SQLite-backed CAS.
   - On cache hit: replays stored outputs, writes cached output files, returns cached exit code.

2. **Integrate with SWE-agent or OpenHands on 20–50 SWE-bench Verified tasks:**
   - Instrument the agent's shell executor to route commands through the cache wrapper.
   - Run each task twice: once without cache (baseline), once with cache (treatment).
   - Collect per-command: wall-clock time, cache hit/miss, provenance key, files in read-set.

3. **eBPF tracer (stretch goal if ptrace works):**
   - Implement eBPF-based tracer using `bpftrace` or `libbpf` for lower-overhead tracing.
   - Compare overhead: ptrace vs. eBPF on the same workload.

### What to measure

| Metric | Target for positive signal |
|--------|--------------------------|
| **Cache hit rate** (fraction of commands where provenance key matches a prior run) | ≥30% of non-first-iteration commands |
| **Wall-clock speedup** (end-to-end task completion time with cache vs. without) | ≥1.5x on cache-eligible tasks |
| **Correctness** (cached results produce same agent outcome — same tests pass/fail) | 100% (zero false cache hits) |
| **Tracing overhead** (slowdown on first-run commands due to syscall tracing) | <15% with ptrace, <5% with eBPF |
| **Command breakdown** (which command types are most cacheable: pytest, mypy, flake8, pip, etc.) | Identify top-3 cacheable command categories |

### What counts as a positive signal

- Cache hit rate ≥30% AND wall-clock speedup ≥1.3x AND zero correctness violations.
- If cache hit rate <15%, the idea is likely not impactful enough for a paper.
- If correctness violations occur, the invalidation strategy needs redesign (but the idea is not dead — the mechanism needs tightening).

---

## 6. Strongest Hostile Attack

**"This is Riker (ATC '22) with an eBPF tracer and a marketing rename. The only novelty is the target workload."**

The attack proceeds:

1. **Mechanism overlap with Riker is ~85%.** Riker already does: (a) ptrace-based syscall interception, (b) automatic file dependency discovery, (c) content-hash-based invalidation, (d) no-declared-dependencies provenance. The proposed system adds eBPF (an engineering optimization, not a research contribution) and applies the same idea to agent commands instead of Make builds. Swapping ptrace for eBPF is a known performance improvement documented extensively in the systems literature (e.g., Falco, Cilium, Tetragon all moved from ptrace/audit to eBPF for the same reason).

2. **"Agent-aware" is workload-selection, not mechanism innovation.** Reviewers may say: "You took an existing build-caching technique and ran it on a new workload. Where is the systems contribution?" The cache mechanism, provenance key construction, and invalidation logic are all well-understood from 20 years of build systems research (PASS 2006, fabricate 2009, tup 2009, Riker 2022, Bazel, BuildXL). The agent workload does not require fundamentally new mechanisms — it's the same file-based invalidation problem.

3. **"Benchmark paper" smell.** If the main result is "we measured cache hit rates on SWE-bench," this could be dismissed as an empirical observation on a specific benchmark, not a systems contribution. Reviewers at SOSP/OSDI/ASPLOS expect new abstractions or mechanisms, not measurements of known techniques on new workloads.

4. **eBPF is not novel in systems.** Every major cloud provider and observability vendor (Datadog, Cilium, Falco, Pixie) uses eBPF for syscall-level tracing. Proposing "use eBPF to trace file I/O" is engineering, not research.

---

## 7. Proponent Rebuttal

The attack correctly identifies Riker as the closest prior art, but mischaracterizes the delta as "only workload selection." The rebuttal rests on three structural differences:

**R1: Agent workloads have fundamentally different provenance structure than build workloads.**
Build systems have deep, wide DAGs where each node has many declared inputs. Agent edit-test loops have a characteristic *narrow-edit, full-rerun* pattern: the agent modifies 1–3 files per iteration but re-executes the entire test suite, linter, and type-checker. This creates a *high temporal locality* in provenance keys that builds do not exhibit — the vast majority of the read-set is identical between iterations, with only the edited files changing. This structural property means that (a) cache hit rates should be dramatically higher than in build workloads, and (b) there are novel opportunities for *incremental provenance key update* (only rehash the changed files, not the full read-set) that are not useful in build contexts.

**R2: The cache must handle non-hermetic, stateful agent commands that build caches explicitly forbid.**
Riker, Bazel, and BuildXL all assume or enforce hermeticity — commands should not access the network, use timestamps, or read non-deterministic state. Agent workloads routinely invoke `pip install`, `npm install`, `curl`, and other network-accessing commands. The proposed system introduces a *tiered caching policy*: hermetic commands are fully cached; network-accessing commands with content-addressed fetches (e.g., `pip install package==version`) are cached with version-pinned keys; truly non-deterministic commands are excluded. This tiered policy is a novel design point not addressed by any prior build cache.

**R3: The cache-aware agent planning interface is a new systems abstraction.**
Build caches are passive — the build system never *reasons* about cache state. We propose exposing cache hit/miss predictions to the agent's planning layer, enabling the agent to make cache-aware decisions: "run the fast-cached lint check first to get quick signal; defer the slow uncached integration test." This bidirectional interface between cache state and agent planning is a new abstraction with no analog in build systems.

**On eBPF:** We agree that eBPF is not novel in isolation. The contribution is not "eBPF exists" but rather the specific eBPF program design for *command-granularity provenance in containerized agent sandboxes*, including handling of overlayfs layers, bind mounts, and `/proc` accesses that are unique to container environments. The engineering is non-trivial and the overhead comparison (eBPF vs. ptrace vs. FUSE) in the agent workload context is a useful systems contribution.

**On "benchmark paper":** The paper is not "we measured cache hit rates." The paper introduces a new system with a specific mechanism (eBPF-traced command cache with tiered caching policy and agent-facing planning API), demonstrates that the agent workload exhibits structural properties (narrow-edit temporal locality) that make this mechanism dramatically more effective than in traditional build workloads, and shows end-to-end speedup on real agent tasks. The system contribution is the mechanism + abstraction, not the measurement.

---

## 8. Risk Register

| # | Risk | Severity | Mitigation |
|---|------|----------|------------|
| 1 | **"It's just Riker on agents" — reviewers see insufficient novelty over ATC '22** | HIGH | Emphasize tiered caching policy, agent planning API, and structural workload differences. Must demonstrate that naive Riker-on-agents leaves significant performance on the table (e.g., mishandles network commands, no incremental key update). |
| 2 | **Cache hit rate is low (<15%) in practice** — agents modify too many files per iteration, or test suites have high non-determinism (timestamps, random seeds, parallelism-dependent output) | HIGH | Mitigated by P0 experiment. If hit rate is low, the paper dies or must pivot to characterizing why (which is a contribution, but a weaker one). |
| 3 | **ptrace/eBPF overhead negates caching benefit** — tracing every syscall of a large test suite (thousands of file reads) makes first-run commands too slow, and agents don't repeat commands often enough for cache hits to amortize | MEDIUM | eBPF overhead is well-characterized at <5% for file-tracing workloads. ptrace is 20–50% — if ptrace is all that works in 72h, the overhead may eat the benefit on short-running commands. Focus P0 on eBPF. |
| 4 | **Correctness violations in practice** — subtle non-determinism (process IDs in outputs, timestamps in logs, test ordering) causes false cache hits that change agent behavior | MEDIUM | Conservative: mark any command with non-deterministic reads (e.g., `/proc/self/stat`, `/dev/urandom`) as non-cacheable. May reduce hit rate. Need to characterize the non-determinism surface. |
| 5 | **Container/sandbox compatibility** — eBPF requires CAP_SYS_ADMIN or CAP_BPF, which many agent sandboxes (Docker default, gVisor, Firecracker) restrict. ptrace may be blocked by seccomp profiles. | MEDIUM | Test on standard Docker (ptrace works with default seccomp); eBPF requires privileged mode or BPF-enabled kernel. May need to run outside the sandbox and trace from the host. This is an engineering constraint, not a research blocker. |
| 6 | **Reviewers demand comparison against Bazel/Nix** — "why not just use Bazel with declared deps?" | MEDIUM | The whole point is that agent commands are not Bazel targets. Agents run `pytest`, `mypy`, arbitrary scripts — not declared build actions. This is the motivating gap. Make this argument crisp in the paper. |
| 7 | **SWE-bench is not representative of production agent workloads** — production agents (Codex, Devin) may have very different command profiles | LOW-MEDIUM | Use multiple benchmarks: SWE-bench, AIDER-bench, possibly real OSS repos with manually-scripted agent-like edit-test sequences. Acknowledge limitation. |
| 8 | **Concurrent with industry deployment** — OpenAI/Anthropic/Cursor may ship command caching before the paper is published, making it appear incremental | MEDIUM | Move fast. Publish preprint early. Emphasize the principled mechanism and evaluation, not "first to ship." |
| 9 | **Build systems community vs. agent infra community** — paper falls between two communities. Build systems reviewers say "just use Riker." Agent infra reviewers say "where's the agent-specific mechanism?" | MEDIUM | Target ASPLOS or MLSys where systems + ML intersection is valued. Frame as "agent infrastructure" not "build systems." |

---

## 9. VERDICT: YELLOW

**Justification:** The mechanism has significant prior art overlap with Riker (ATC '22) and the build-systems literature, but the agent workload creates three defensible deltas: (1) the narrow-edit/full-rerun temporal locality structure that amplifies cache effectiveness, (2) the tiered caching policy for non-hermetic commands, and (3) the cache-aware agent planning API. The idea survives if the P0 experiment shows ≥30% cache hit rate with meaningful speedup — but dies quickly if the workload signal is weak or if non-determinism makes strict caching impractical. The strongest risk is "incremental novelty over Riker" at a top venue; the strongest opportunity is that *no one has built or measured this for agents*, and the result could be both practically impactful and scientifically interesting if the structural workload analysis is sharp.
