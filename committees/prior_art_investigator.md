Now I have enough grounded references. Let me synthesize the full review.

---

## SEED A: Agent-Aware CI Cache

**VERDICT: YELLOW**

The core idea — syscall/eBPF-traced provenance for arbitrary command caching in coding agent loops — is sound but sits on well-trodden ground. Content-addressable build caches (Bazel remote cache, 2015+; Buck, 2013+) already do dependency-aware caching for build commands. `fabricate` (2009) pioneered auto-dependency-detection via strace/syscall tracing for arbitrary commands. CamFlow (Pasquier et al., USENIX Security 2017) provides whole-system provenance via LSM hooks. The novel delta is narrower than it appears: "agents issue arbitrary shell commands, not just build targets" + "invalidation must span file, env, and network state." That delta is real but thin.

**KILL_RISK:**
1. **fabricate** (2009) — syscall-traced command caching with auto-dependency detection; exact mechanism overlap on the "trace and cache arbitrary commands" claim.
2. **Bazel/Buck remote execution caching** (2015+) — content-addressable, hermetic, already handles env/toolchain fingerprinting. Agent commands that are build/test invocations are fully subsumed.

**SUBCLAIM_THAT_SURVIVES:** The invalidation semantics are agent-specific: agents mutate files mid-trajectory in ways builds don't (partial writes, reverts, tool-generated artifacts feeding back as context). A provenance graph that captures *agent-trajectory-scoped* mutations — where invalidation is per-trajectory, not per-target — is not covered by build systems.

---

## SEED B: ReplayFS / ToolCacheOS

**VERDICT: YELLOW**

Provenance-guided safe tool result reuse for agent tool calls is a memoization layer with correctness guarantees. PASS (Muniswamy-Reddy et al., USENIX ATC 2006) established provenance-aware storage. NixOS (2004+) provides deterministic, content-addressed builds with full input provenance. The agent-specific angle — caching `grep`, `cat`, `curl` results across turns when provenance hasn't changed — is somewhat novel, but "memoize pure functions with input fingerprinting" is a well-understood technique. The hard problem is *what constitutes a provenance-safe reuse* for side-effectful tools (network calls, stateful APIs).

**KILL_RISK:**
1. **PASS** (Provenance-Aware Storage System, 2006) — file-system-level provenance tracking with lineage queries; overlaps directly on mechanism.
2. **Nix/Guix functional package managers** (2004+) — content-addressed, provenance-tracked, deterministic build artifacts; the "safe reuse if inputs match" guarantee is the same design pattern.

**SUBCLAIM_THAT_SURVIVES:** Defining a *tool purity classification* for agent tool calls — which tools are safe to cache (read-only FS ops), which are conditionally safe (network GETs with TTL), which are never safe (writes, stateful APIs) — and building the runtime that enforces this classification dynamically based on observed side-effects. No prior system does this for LLM agent tool calls specifically.

---

## SEED C: Agent Tool Provenance Graph

**VERDICT: YELLOW**

Dynamic dependency graph over files/env/network/tool outputs is essentially CamFlow/SPADE (Gehani & Tariq, 2012) applied to agent execution. Provenance graph systems are mature. The distinction is that agent provenance must also capture *model outputs* as nodes (the LLM decision that led to a tool call) and *inter-turn dependencies* (tool output at turn 3 influenced the prompt at turn 7). This is genuinely new territory but the graph infrastructure itself is not.

**KILL_RISK:**
1. **CamFlow** (2017) — whole-system provenance graph at kernel level; mechanism overlap on file/network/process provenance capture.
2. **SPADE** (Gehani & Tariq, 2012) — cross-host provenance graphs with pluggable reporters; similar architecture.

**SUBCLAIM_THAT_SURVIVES:** The *model-output-as-provenance-node* aspect — where the LLM's textual reasoning is a first-class node in the dependency graph, enabling queries like "which tool calls were downstream of this hallucination?" This is not covered by any existing provenance system because they track data flow, not inference flow.

---

## SEED D: Deterministic Agent Replay

**VERDICT: YELLOW**

Record/replay for LLM agents faces the fundamental challenge that LLM inference is non-deterministic (temperature, sampling). `rr` (Mozilla, 2017) provides deterministic replay for native code via syscall interception. SWE-bench (Jimenez et al., 2024) provides reproducible agent evaluation harnesses. Recent blog posts (Debugg.ai, Tianpan.co, 2026) describe the *need* for deterministic agent replay but don't present systems papers. The gap is real: no one has built a full record/replay system that captures prompt, model output, tool I/O, filesystem state, and environment as a replayable trace with deterministic guarantees.

**KILL_RISK:**
1. **rr** (Mozilla, 2017) — deterministic record/replay at the syscall level; if agents run in a single process, rr could subsume most of the mechanism. Counter-argument: rr doesn't capture LLM API calls or prompt semantics.
2. **SWE-bench / SWE-agent harnesses** (2024) — containerized, reproducible agent evaluation with logged traces; partial overlap on the "replay agent execution in identical environment" claim.

**SUBCLAIM_THAT_SURVIVES:** *Semantic replay* — replaying with a different model version and comparing divergence points — requires capturing prompt/response as first-class replay objects, not just syscalls. This enables "what would GPT-5 have done differently at step 7?" which is not addressable by rr or container snapshots.

---

## SEED E: Failure Attribution for Coding Agents

**VERDICT: GREEN**

This is the strongest seed. Existing agent benchmarks (SWE-bench, SWE-bench+, Devin) measure *pass/fail* but do not attribute *why* an agent failed. Was it a model reasoning error, a flaky test, a tool timeout, an environment misconfiguration, a dependency version mismatch? iDFlakies (Lam et al., ICST 2019) detects flaky tests but doesn't operate in an agent context. No published system systematically classifies agent failures across the full stack (model / tool / env / test / dep / network). This is a high-impact gap because agent reliability is the #1 blocker for production adoption, and nobody can improve what they can't measure.

**KILL_RISK:**
1. **iDFlakies** (2019) + **DeFlaker** (2018) — flaky test detection and classification; overlaps on the "was this a flaky test?" sub-question but not on the full attribution taxonomy.
2. **SWE-bench+** (Aleithan et al., 2024) — enhanced benchmark with failure categorization; partial overlap on taxonomy but focused on benchmark quality, not runtime attribution.

**SUBCLAIM_THAT_SURVIVES:** The *runtime attribution engine* that, given a failed agent trajectory, automatically classifies the root cause into {model_error, tool_error, flaky_test, env_drift, dep_conflict, network_transient} with evidence — this is entirely unaddressed. The taxonomy + automated classification + evidence extraction is the novel contribution.

---

## SEED F: Agent Infra x LLM Serving Interface

**VERDICT: RED**

This seed has been substantially scooped. **Parrot** (Lin et al., OSDI 2024) introduces "semantic variables" that let LLM-based applications expose inter-request dependencies, enabling the serving system to optimize scheduling, priority, and cancellation at the *application* level rather than request level. **Continuum** (2025, arXiv 2511.02230) addresses multi-turn agent scheduling with KV cache awareness. **AgentIR** (Modi et al., 2025) proposes workflow-aware predictive scheduling for agent graph serving. The core claim — "agent-level signals should drive serving decisions" — is exactly what these systems do.

**KILL_RISK:**
1. **Parrot** (OSDI 2024) — semantic variables expose app-level structure to the serving layer for priority, DAG-aware scheduling, cancellation; near-total mechanism overlap.
2. **Continuum** (2025) — multi-turn agent scheduling with KV cache management, robustness to agent failures; overlaps on agent-turn-aware serving.

**SUBCLAIM_THAT_SURVIVES:** *Speculative budget allocation* — where the serving system predicts whether an agent trajectory will succeed or fail and dynamically adjusts compute budget (e.g., using cheaper models for likely-failing branches) — is not in Parrot/Continuum, which assume all requests deserve equal quality.

---

## SEED G: Agent-Aware CI/Test Cache

**VERDICT: YELLOW (DOWNGRADE risk from overlap with Seed A)**

This overlaps heavily with Seed A but is narrower: specifically test selection and test result caching in agent edit-test loops. Google's TAP system (Memon et al., 2017) and predictive test selection (widely deployed at scale) already optimize test execution. The agent-specific angle — agents run the same tests repeatedly across minor code edits in a tight loop — could benefit from edit-aware test selection, but the mechanism (dependency analysis + test impact analysis) is well-known.

**KILL_RISK:**
1. **Google TAP / Predictive Test Selection** (2017+) — file-level test impact analysis, already used at scale to skip unaffected tests.
2. **Seed A overlap** — if Seed A is pursued, G is subsumed as a special case.

**SUBCLAIM_THAT_SURVIVES:** *Edit-delta-aware test prioritization* for agent loops: given that the agent's edit between turns is typically a small, localized patch, test scheduling can be more aggressive about skipping tests than general CI (which must handle arbitrary diffs). The tight feedback-loop latency requirement (sub-second test result for agent to iterate) is a novel constraint not present in human-CI.

---

## SEED H: Safe Tool Capability Runtime

**VERDICT: GREEN**

Dynamic least-privilege for agent tools based on trajectory is genuinely under-explored at the systems level. **Capsicum** (Watson et al., USENIX Security 2010) provides capability-based sandboxing but is static — capabilities are set at process creation, not adjusted mid-execution based on observed behavior. **ToolSandbox** (Gao et al., 2024, Apple) is an *evaluation benchmark* for agent tool use, not a runtime enforcement system. NVIDIA's sandboxing guidance (2025) is a best-practices document, not a system. No published work dynamically narrows agent permissions based on the agent's trajectory (e.g., "this agent has only done read operations so far, so revoke write access until it explicitly requests it with justification").

**KILL_RISK:**
1. **Capsicum** (2010) — capability-based least privilege at OS level; mechanism overlap on capability model, but Capsicum is static while this is dynamic.
2. **Seccomp-BPF** (Linux, 2012+) — syscall filtering that could be used for dynamic policy, but no one has built the trajectory-aware policy engine on top.

**SUBCLAIM_THAT_SURVIVES:** The *trajectory-conditioned policy engine* — where the set of permitted tool capabilities narrows or widens based on what the agent has done so far, what it has declared it intends to do, and what the model's confidence signals are — is novel. The mechanism is "capabilities as a function of trajectory, not just identity."

---

## SEED I: Multi-Agent Workspace Conflict Runtime

**VERDICT: YELLOW**

Concurrent editing and merging is a solved problem in some domains (CRDTs, OT for text; git merge for code). **MAGIS** (Tao et al., NeurIPS 2024) is a multi-agent framework for GitHub issue resolution but delegates conflict resolution to standard git. No system handles *semantic* conflict detection — e.g., two agents editing different files that create a type error when merged, or concurrent changes that individually pass tests but fail together.

**KILL_RISK:**
1. **Git merge + CI** (standard practice) — for textual conflicts, git merge already works; for semantic conflicts, CI catches them post-merge. The question is whether a dedicated runtime adds value over "merge and test."
2. **MAGIS** (NeurIPS 2024) — multi-agent coding with role separation; partially addresses coordination but not conflict *detection and resolution*.

**SUBCLAIM_THAT_SURVIVES:** *Pre-merge semantic conflict detection* using provenance: before merging two agents' changes, statically analyze whether their respective file-dependency cones overlap, and if so, run targeted tests on the merged result before committing. This avoids the cost of full CI on every merge attempt.

---

## SEED J: Agent Tool Scheduler under Contention

**VERDICT: YELLOW**

Scheduling tool calls under resource contention is an OS/systems scheduling problem applied to agents. Standard OS schedulers (CFS, BPF scheduler), container orchestrators (Kubernetes), and job schedulers (Slurm) handle resource contention for generic workloads. The agent-specific angle is that tool call patterns are *predictable* from the agent trajectory (e.g., after a code edit, a test run will follow, which will be CPU-heavy). **Speculative Actions** (Liargkovas et al., 2025, arXiv 2510.04371) speculatively executes predicted tool calls in parallel with LLM inference, which partially overlaps the scheduling angle.

**KILL_RISK:**
1. **Speculative Actions** (2025) — predictive tool execution overlapping with model inference; overlaps on the "predict and pre-schedule agent tool calls" mechanism.
2. **Kubernetes resource scheduling** + **cgroups** — general-purpose resource contention management; the question is whether agent-specific patterns justify a custom scheduler.

**SUBCLAIM_THAT_SURVIVES:** *Multi-agent contention arbitration* — when 10+ concurrent agents share a single machine/container, their tool calls create correlated resource spikes (all agents run tests after editing). A scheduler that understands agent phase patterns (edit → lint → test → model call) can stagger execution to smooth contention. This is distinct from generic scheduling because the workload is highly predictable from the agent state machine.

---

## SEED K: Agent Observability with Causal Replay

**VERDICT: YELLOW**

Causal profiling (Coz, Curtsinger & Berger, SOSP 2015) is the foundational technique — virtually speed up one component to estimate its causal effect on end-to-end performance. Distributed tracing (Jaeger, Zipkin, OpenTelemetry) provides the instrumentation layer. Combining both for agent execution — causal replay that answers "if tool X had been 2x faster, would the agent have succeeded?" — is novel but heavily derivative. The risk is that this collapses into "apply Coz to agent traces," which is a good engineering contribution but may not clear the systems novelty bar at ASPLOS/SOSP.

**KILL_RISK:**
1. **Coz** (SOSP 2015) — causal profiling via virtual speedups; direct mechanism overlap if applied to agent tool calls.
2. **OpenTelemetry + distributed tracing** (2019+) — the instrumentation layer is commoditized; the novelty must be in the causal analysis, not the tracing.

**SUBCLAIM_THAT_SURVIVES:** *Counterfactual replay* — "if the model had chosen tool A instead of tool B at step 5, what would have happened?" — requires replaying from a checkpoint with a different action, which is not addressed by Coz (which only varies *speed*, not *choice*). This bridges observability with failure attribution (Seed E).

---

## REPLACEMENT IDEAS

### R1: Agent Trajectory Compaction with Fidelity Guarantees

**Mechanism:** Long-running agents accumulate massive context (tool outputs, file contents, error traces). Current compaction (Microsoft Semantic Kernel, Claude Code's built-in summarization) is lossy with no guarantees. Build a system that compacts agent context while providing *provable fidelity bounds*: a compacted trajectory must preserve all information needed to reproduce the same tool-call sequence if replayed. Uses information-theoretic analysis of which context tokens actually influenced model decisions (via attention attribution) to identify safe-to-drop spans.

**72h P0 experiment:** Instrument an open-source coding agent (SWE-agent or Aider). Log full trajectories on SWE-bench tasks. Implement a compactor that drops tool-output spans below an attention-weight threshold. Measure: (a) context reduction ratio, (b) task success rate delta vs. uncompacted, (c) whether the compacted trace replays identically.

**Prior-art risk:** Medium. Microsoft Semantic Kernel compaction (2025) is heuristic, no fidelity guarantees. LLMLingua (Jiang et al., 2023) compresses prompts but not trajectories. No systems paper formalizes fidelity-bounded trajectory compaction.

**Candidate artifact:** System + benchmark showing X% compaction with <Y% success rate degradation on SWE-bench, with formal fidelity bounds.

### R2: Agent Environment Drift Detector

**Mechanism:** Agents fail silently when their environment drifts between turns (pip install changes a transitive dep, a background process modifies a file, system load changes timing behavior). Build a lightweight runtime that continuously fingerprints the agent's environment (installed packages, file hashes, env vars, listening ports, system load) and raises a structured alert when drift is detected mid-trajectory, *before* the agent wastes tokens on a doomed path. Uses eBPF to intercept environment-mutating syscalls in real-time.

**72h P0 experiment:** Instrument SWE-agent running SWE-bench tasks in Docker. Inject controlled environment drift (mutate a dep version, change an env var, add CPU load) at random trajectory points. Measure: (a) how many turns the agent wastes before failing, (b) whether early drift detection + agent notification reduces wasted turns.

**Prior-art risk:** Low. Environment fingerprinting exists in CI (Docker content trust, Nix flakes) but no system does *continuous, mid-trajectory* drift detection for agents. Closest is CRIU (checkpoint/restore) but that's for migration, not drift detection.

**Candidate artifact:** eBPF-based drift detector + SWE-bench evaluation showing X% reduction in wasted agent turns.

### R3: Agent Tool Latency Hiding via Asynchronous Prefetch

**Mechanism:** Agents spend most wall-clock time waiting: waiting for model inference, waiting for tool execution, waiting for test results. Build a system that analyzes agent trajectory patterns to *prefetch* likely-needed tool results during model inference time. Unlike Speculative Actions (Liargkovas et al., 2025) which speculatively executes tool calls, this system prefetches *read-only* tool results (file contents, grep results, test outputs for unchanged code) into a local cache, and the agent's tool runtime serves them from cache when the prediction hits. Correctness is guaranteed because only read-only operations are prefetched, and cache entries are invalidated on any write.

**72h P0 experiment:** Analyze 1000 SWE-bench trajectories to build a tool-call prediction model (simple n-gram over action sequences). Implement a prefetch daemon that issues predicted read-only tool calls during model inference. Measure: (a) prediction accuracy, (b) cache hit rate, (c) wall-clock speedup.

**Prior-art risk:** Medium-High. Speculative Actions (2025) is close but executes *all* tool calls speculatively, including writes, requiring rollback. This is narrower (read-only prefetch, no rollback needed) which is both less novel and more practical. Differentiation: prefetch is safe by construction, no correctness risk.

**Candidate artifact:** Prefetch system + SWE-bench latency benchmark.

### R4: Agent Failure Flywheel — Continuous Learning from Production Agent Failures

**Mechanism:** Build an infrastructure that captures every production agent failure, attributes it (Seed E), extracts a minimal reproduction case, and feeds it back as a regression test for the agent system. Over time, the agent's test suite grows organically from real failures, creating a flywheel where failures make the system more robust. The system must handle the unique challenge that "reproduction" for an LLM agent requires model snapshot + prompt + tool state, not just a unit test.

**72h P0 experiment:** Deploy a coding agent on 200 real GitHub issues. Capture all failures. Build a pipeline that extracts minimal reproduction cases (smallest prompt + initial state that triggers the same failure class). Measure: (a) how many failure classes are captured, (b) whether re-running the agent with fixes on the extracted repro suite catches regressions.

**Prior-art risk:** Low. Fuzzing and regression test generation (AFL, Csmith) exist for traditional software. No system does this for LLM agent failures. SWE-bench is a static benchmark, not a continuous flywheel.

**Candidate artifact:** Failure capture + repro extraction pipeline + evidence that the flywheel improves agent reliability over N iterations.

---

## TOP 2 RECOMMENDATIONS

### 1. SEED E: Failure Attribution for Coding Agents

**Why:** This is the highest-impact, lowest-kill-risk seed. Agent reliability is the #1 production concern, and nobody can systematically diagnose *why* agents fail. The taxonomy (model / tool / flaky test / env / dep / network) is intuitive, the evaluation methodology is clear (SWE-bench provides ground truth for success/failure), and the contribution is a *system*, not a benchmark. It naturally feeds into Seeds D (replay), K (observability), and Replacement R4 (failure flywheel), making it a strong anchor paper. The 72h P0 is straightforward: run an existing agent on SWE-bench, capture failures, manually label 100 with root causes, build an automated classifier, measure agreement. ASPLOS/SOSP reviewers will appreciate the practical impact + clean evaluation.

### 2. SEED H: Safe Tool Capability Runtime

**Why:** Dynamic least-privilege for agent tools based on trajectory is a clean, novel systems contribution with no direct prior art at the mechanism level. Capsicum/Seccomp provide the enforcement primitives, but the *policy engine* that conditions capabilities on agent trajectory is new. This is the kind of paper systems venues love: a concrete threat model (agent with shell access), a principled defense (capability narrowing), and measurable evaluation (does the policy prevent damage without blocking legitimate agent actions?). The 72h P0: implement a seccomp-BPF policy engine that hooks into SWE-agent, define 5 trajectory-based rules (e.g., "no network access after first file write"), measure false-positive rate on SWE-bench tasks. It also pairs well with Seed E — attribution tells you *what* went wrong, capabilities prevent *future* damage.

---

## STRONGEST SELF-REJECTION

**Against Seed E (Failure Attribution):** The deepest risk is that failure attribution for coding agents may be *intractable to automate at the granularity claimed*. The boundary between "model reasoning error" and "tool error" is often fuzzy — did the agent fail because the model chose the wrong tool, or because the tool returned an unhelpful error message that a smarter model would have recovered from? Many real failures are *multi-causal* (flaky test + model sensitivity to error format + env-specific path), and any automated classifier will collapse these into a single label, losing the interaction effects that matter most. An ASPLOS/SOSP reviewer could argue that the "clean taxonomy" is an oversimplification that doesn't hold up under real-world failure complexity, and that manual labeling agreement (inter-annotator kappa) on the taxonomy will be low, undermining the entire evaluation. The counter-argument — that even a coarse-grained attribution is far better than the current state of zero attribution — is true but may not satisfy reviewers expecting systems-level rigor.
