# Idea Registry v2 (mutated)
_Generated 2026-05-29T09:15:02.081079Z_

## Phase-3 verdicts

- A: **MERGE**
- A_agent_aware_ci_cache: **YELLOW**
- B: **UNKNOWN**
- C: **UNKNOWN**
- D: **MUTATE**
- D_deterministic_agent_replay: **RED**
- E: **UNKNOWN**
- F: **RED**
- G: **RED**
- H: **UNKNOWN**
- I: **UNKNOWN**
- J: **RED**
- K: **UNKNOWN**
- R1: **RED**
- R2: **MUTATE**
- R3: **UNKNOWN**
- R4: **UNKNOWN**
- R4_agent_partial_progress_checkpoint_protocol: **YELLOW**

## Per-idea mutation directives


### B (UNKNOWN)
## Mutation: Observed-Dependency Narrowing via Read-Set Provenance

### The weakness to fix

The current delta vs Bazel is thin: "dynamic provenance instead of BUILD files." A reviewer will counter that Bazel's sandboxed actions already content-hash inputs and cache results — the only difference is who writes the dependency list. That's a tooling convenience, not a systems contribution.

### The mutation

**Cache keys should be built from the *observed read-set*, not the *declared or inferred input-set*.** eBPF interposition gives you something Bazel structurally cannot: the subset of files a tool process actually `read()` at byte level, not the set it was *allowed* to access.

Concretely: a test binary like `pytest tests/` may depend on 200 source files by import graph. But a single test function reads 4 of them. The eBPF trace captures `openat` + `read` syscalls with content hashes of the bytes actually consumed. The cache key becomes `H(tool_binary, argv, env_allow, {sha256(f) for f in actually_read_files})` — not the full transitive closure.

**Why this matters for agents specifically:** coding agents make small, localized edits then rerun broad test suites. With declared-dependency caching (Bazel), changing `utils.py` invalidates every action that lists it as an input. With observed-read-set caching, only actions whose processes actually read the changed bytes of `utils.py` are invalidated. In a typical edit-test loop where the agent touches 1-2 files per turn, this converts O(test_suite) re-execution into O(affected_tests) — and the system discovers "affected" empirically, not via static analysis.

### What makes this defensible

1. **Bazel/Buck cannot do this.** Their sandboxes enforce declared deps but don't track which declared inputs were actually consumed. Narrowing requires runtime read-set observation, which is fundamentally dynamic.

2. **Build-prediction systems (e.g., Facebook's Target Determinator, Google's TAP)** use historical coverage or static analysis to *predict* affected tests. This uses *causal observation* from the current execution — no training data, no staleness, no coverage-database maintenance. Cite Memon et al., "Taming Google-Scale Continuous Testing" (ICSE 2017) as the prediction-based contrast.

3. **The measurable claim sharpens.** Instead of "we cache tool results," the claim becomes: "observed-read-set keying achieves X% higher cache hit rate than declared-dependency keying in agent edit-test loops, with zero false positives (proved by background verification sampling)." This is a quantifiable systems result suitable for ASPLOS/MLSys.

### 72h proof sketch

Instrument 5-10 SWE-bench tasks under a ptrace-based prototype (eBPF optional for P0). Log declared deps (import graph) vs observed read-sets per `pytest` invocation. Measure cache-hit-rate delta across agent turns. If observed narrowing yields ≥30% more hits with zero correctness violations across the benchmark, the mechanism holds.



### F (RED)
## Smallest Surviving Subclaim

The surviving piece of Trial F is **not** “agent-aware LLM serving” broadly. That is too close to Parrot/SGLang/vLLM/Orca-style application-aware serving and scheduling.

A narrower subclaim may survive:

> Coding-agent runtimes can reduce wasted generation by issuing **branch-supersession cancellation signals** when tool results, tests, or edits make an in-flight LLM request obsolete, and serving systems should expose cancellation-latency and post-supersession-token metrics as first-class observability.

This is small but non-trivial because the unit is not a generic request, prompt prefix, or semantic variable. It is a **coding-agent branch** whose liveness is determined by external tool/test outcomes. The measurable claim is also tight: tokens generated after branch death, cancellation latency, and impact on p95 interactive latency under concurrent agent workloads.

Prior-art risk remains high:
- Orca, 2022: iteration-level scheduling/selective batching.
- vLLM/PagedAttention, 2023: continuous batching and request cancellation substrate.
- SGLang, 2024: structured LLM program execution.
- Parrot, 2024: application semantics exposed to serving.
- Llumnix, 2024: dynamic scheduling/migration.

So this is likely a **workshop-sized systems observation**, not an ASPLOS/MLSys/SOSP paper by itself.

## Replacement Direction: Agent Tool Critical-Path Scheduler

Replace F with:

> A coding-agent runtime can improve wall-clock solve time by scheduling shell/test/build/tool calls using an online estimate of each tool call’s position on the agent trajectory critical path, rather than FIFO or per-agent fair sharing.

Mechanism:
- Instrument public coding-agent loops to emit `trajectory_id`, `phase`, command, files touched, expected duration, dependency edges, and whether the LLM is blocked on the result.
- Maintain a dynamic DAG of pending/running tool calls.
- Prioritize calls that unblock an LLM turn, gate many downstream branches, or sit on the estimated critical path.
- Deprioritize speculative/background calls when CPU, disk, network, or test workers are saturated.
- Export metrics: tool queue delay, LLM idle time waiting for tools, wasted completed work after branch death, solve-time p50/p95.

Prior-art risk:
- Classic cluster schedulers and critical-path scheduling are old.
- Build systems like Bazel/Ninja already schedule dependency DAGs.
- The delta is **online, agent-generated, partially wrong DAGs under tool contention**, with LLM idle time as the objective.

72h P0:
- Build a small harness around SWE-bench-lite or real GitHub issues.
- Simulate 8-32 concurrent agents issuing `pytest`, `ripgrep`, `mypy`, `npm test`, and build commands.
- Compare FIFO, fair-share, shortest-job-first, and agent-critical-path priority.
- Show whether LLM-blocked wait time and solve wall-clock drop without increasing failure rate.



### R4_agent_partial_progress_checkpoint_protocol (YELLOW)
4 skills discovered
4 skills discovered
# Recommendation: (a) Narrowed Scope — “Cross-Model Semantic Checkpoints for Coding Agents”

## What to keep

Restrict the work to **coding-task-specific, semantically-typed milestones** and **cross-model handoff** on public benchmarks. Drop claims about generic agent checkpointing, sandboxing, or KV correctness.

**Narrowed mechanism**

* **Scope**: Only coding agents on software engineering tasks (bug fix / test repair). No generic tool graphs.
* **Milestones**: Emit checkpoints only at observable coding signals:  
  `ISSUE_UNDERSTOOD` (first plan with reproduction steps), `DIFF_APPLIED` (non-empty `git diff`), `TESTS_RUN` (structured test harness output), `FAILURE_DIAGNOSED` (retry/backtrack with cause). No generic graph supersteps.
* **Schema**: Minimal, typed fields: `issue_summary`, `diff` (unified), `test_evidence` (pass/fail/error per test), `failure_state` (model/tool/env/flaky), `env_snapshot` (repo commit, lockfile hash), `prior_attempts` (compressed). No raw CoT or model-specific traces.
* **Resume protocol**: Consumer agent (possibly different model) receives the checkpoint only—no transcript. Baselines: (A) raw transcript replay, (B) structured checkpoint, (C) git-diff-only.
* **Evaluation**: Public SWE-bench Lite (or similar) with public agents: **SWE-agent** and **OpenHands** (formerly OpenDevin). Metric: success rate under fixed wall-clock/token budget when resuming mid-task with a different model (e.g., start with Model X, resume with Model Y). Report ablations on which milestone fields matter.

## Why this survives the kill list

* Avoids “generic agent runtime” and “sandbox checkpoint/rollback”. It is **not** a runtime; it is a **schema + resume protocol** evaluated on coding tasks.
* Does not touch KV residency, fault injection, or GPU pinning.

## Public prior art and deltas

* **LangGraph Checkpointing (2024)**: Graph-level checkpoints at every superstep with pluggable stores and time-travel.  
  Repo: https://github.com/langchain-ai/langgraph  
  Delta: LangGraph is structural (channels/state at graph nodes). No coding-specific milestone semantics, no test-evidence schema, no cross-model transfer study on SWE tasks.
* **CrewAI Checkpointing (2024–2025)**: Event-driven snapshots on configurable events (`task_completed`, etc.) with full runtime state and lineage; resume via `from_checkpoint=`.  
  Repo: https://github.com/crewAIInc/crewAI  
  Delta: Events are user-configured, not semantically inferred from coding signals; no standardized diff/test/failure schema; no evaluation of cross-model handoff quality.
* **SWE-agent** (public coding agent with tool use and test execution).  
  Repo: https://github.com/SWE-agent/SWE-agent  
  Use as instrumentation target for milestone emitters and resume consumer.
* **OpenHands** (public coding agent).  
  Repo: https://github.com/All-Hands-AI/OpenHands  
  Second agent for cross-model experiments.
* **SWE-bench** (public benchmark of real GitHub issues).  
  Site: https://www.swebench.com/  
  Provides reproducible tasks and test harnesses for the resume evaluation.

## 72-hour P0 experiment (public-only)

1. Instrument SWE-agent to emit checkpoints at the four coding signals, writing the minimal schema to JSON.
2. Run 30–50 SWE-bench Lite issues with Model A until first `TESTS_RUN` or failure, save checkpoint.
3. Resume each with Model B using (i) checkpoint only, (ii) raw transcript, (iii) diff-only. Fixed budget.
4. Report success rate, time-to-success, and token use. Ablate fields (`prior_attempts`, `failure_state`).

This narrows R4 from “generic progress checkpoints” to a **coding-specific, cross-model handoff protocol** with a concrete public evaluation, distinct from LangGraph/CrewAI’s structural checkpointing.
# Recommendation: (a) Narrowed Scope — “Cross-Model Semantic Checkpoints for Coding Agents”

## What to keep

Restrict the work to **coding-task-specific, semantically-typed milestones** and **cross-model handoff** on public benchmarks. Drop claims about generic agent checkpointing, sandboxing, or KV correctness.

**Narrowed mechanism**

* **Scope**: Only coding agents on software engineering tasks (bug fix / test repair). No generic tool graphs.
* **Milestones**: Emit checkpoints only at observable coding signals:  
  `ISSUE_UNDERSTOOD` (first plan with reproduction steps), `DIFF_APPLIED` (non-empty `git diff`), `TESTS_RUN` (structured test harness output), `FAILURE_DIAGNOSED` (retry/backtrack with cause). No generic graph supersteps.
* **Schema**: Minimal, typed fields: `issue_summary`, `diff` (unified), `test_evidence` (pass/fail/error per test), `failure_state` (model/tool/env/flaky), `env_snapshot` (repo commit, lockfile hash), `prior_attempts` (compressed). No raw CoT or model-specific traces.
* **Resume protocol**: Consumer agent (possibly different model) receives the checkpoint only—no transcript. Baselines: (A) raw transcript replay, (B) structured checkpoint, (C) git-diff-only.
* **Evaluation**: Public SWE-bench Lite (or similar) with public agents: **SWE-agent** and **OpenHands** (formerly OpenDevin). Metric: success rate under fixed wall-clock/token budget when resuming mid-task with a different model (e.g., start with Model X, resume with Model Y). Report ablations on which milestone fields matter.

## Why this survives the kill list

* Avoids “generic agent runtime” and “sandbox checkpoint/rollback”. It is **not** a runtime; it is a **schema + resume protocol** evaluated on coding tasks.
* Does not touch KV residency, fault injection, or GPU pinning.

## Public prior art and deltas

* **LangGraph Checkpointing (2024)**: Graph-level checkpoints at every superstep with pluggable stores and time-travel.  
  Repo: https://github.com/langchain-ai/langgraph  
  Delta: LangGraph is structural (channels/state at graph nodes). No coding-specific milestone semantics, no test-evidence schema, no cross-model transfer study on SWE tasks.
* **CrewAI Checkpointing (2024–2025)**: Event-driven snapshots on configurable events (`task_completed`, etc.) with full runtime state and lineage; resume via `from_checkpoint=`.  
  Repo: https://github.com/crewAIInc/crewAI  
  Delta: Events are user-configured, not semantically inferred from coding signals; no standardized diff/test/failure schema; no evaluation of cross-model handoff quality.
* **SWE-agent** (public coding agent with tool use and test execution).  
  Repo: https://github.com/SWE-agent/SWE-agent  
  Use as instrumentation target for milestone emitters and resume consumer.
* **OpenHands** (public coding agent).  
  Repo: https://github.com/All-Hands-AI/OpenHands  
  Second agent for cross-model experiments.
* **SWE-bench** (public benchmark of real GitHub issues).  
  Site: https://www.swebench.com/  
  Provides reproducible tasks and test harnesses for the resume evaluation.

## 72-hour P0 experiment (public-only)

1. Instrument SWE-agent to emit checkpoints at the four coding signals, writing the minimal schema to JSON.
2. Run 30–50 SWE-bench Lite issues with Model A until first `TESTS_RUN` or failure, save checkpoint.
3. Resume each with Model B using (i) checkpoint only, (ii) raw transcript, (iii) diff-only. Fixed budget.
4. Report success rate, time-to-success, and token use. Ablate fields (`prior_attempts`, `failure_state`).

This narrows R4 from “generic progress checkpoints” to a **coding-specific, cross-model handoff protocol** with a concrete public evaluation, distinct from LangGraph/CrewAI’s structural checkpointing.



### G (RED)
## Smallest Surviving Subclaim

The surviving piece is **agent-trajectory-aware cache admission**, not CI/test caching itself.

Concretely: coding agents repeatedly run arbitrary, partially redundant commands during edit-test-debug loops, and their **trajectory metadata** can predict whether a cached result is worth trusting or reusing better than command/file hashes alone. The minimal claim is:

> Agent traces can classify tool invocations as cacheable, replay-only, or must-run by using prior model intent, edited-file provenance, command history, and observed impurity signals.

That survives because it avoids claiming a new cache architecture. Bazel remote caching, Buck2, Gradle build cache, ccache/sccache, pytest-testmon, Ekstazi, Nix, ReproZip, and CDE already cover action caches, dynamic dependencies, test selection, and reproducible execution. The delta is narrower: **cache policy for messy agent behavior**, not cache correctness.

## Replacement Direction: Causal Failure Attribution for Coding Agents

Build an **Agent Failure Attribution Runtime** that explains failed edit-test loops as one of: model mistake, bad tool invocation, flaky test, dependency/environment drift, network impurity, or workspace conflict.

Mechanism:

Instrument a public coding-agent runner such as SWE-agent or OpenHands. For each turn, record a causal DAG over model output, shell command, file reads/writes, env vars, dependency manifests, network calls, test output, exit codes, and git diff. On failure, run small counterfactual probes:

- rerun same test without edits to detect flakiness
- rerun with clean dependency install to detect dep/env drift
- rerun previous passing revision to detect external breakage
- replay same command with same files/env to detect nondeterminism
- map stack traces and failing tests to edited hunks for model-attribution evidence

Output a machine-readable attribution label plus confidence and supporting evidence.

Prior-art risk:

OpenTelemetry covers tracing, LangSmith/Langfuse cover LLM observability, ReproZip/CDE capture execution environments, rr records deterministic program replay, and CI systems expose flaky-test/retry signals. The surviving delta is **causal diagnosis across LLM decision, tool execution, workspace mutation, and test behavior**, specifically for coding-agent loops.

72h P0:

Use SWE-bench Lite or small public GitHub repos. Wrap `pytest`/shell execution with provenance logging, inject three failure classes: bad patch, flaky test, missing dependency/env drift. Show attribution accuracy versus baselines: exit-code-only, stack-trace-only, and git-diff heuristic. Deliver a table of attribution precision plus 3 replay case studies.



### C (UNKNOWN)
## Mutation: Add Model-Decision Provenance Edges

### Diagnosis

The current delta over BuildXL/ReproZip/CDE is "same syscall tracing, but for agent steps instead of build actions." That's an engineering repackaging. Every listed prior-art system already captures file reads, env vars, process trees, and content hashes at the OS level. Calling the target "arbitrary commands" instead of "build pips" doesn't change the tracing mechanism — it just removes the declared graph. A reviewer will note that BuildXL's observed-input mode already handles undeclared dependencies, and noWorkflow already handles multi-step scripts without a workflow spec.

### The Mutation: Cognitive-Causal Edges

Introduce a **second edge class** that no build/script tracer can express: the causal link between a tool result's *content* and the agent's *decision* to invoke the next tool with specific arguments.

Concretely: at each agent step, record which prior tool-output tokens were present in the LLM's context window when it chose the next action. Emit a `influenced-decision` edge from each referenced tool-output node to the new tool-call node, annotated with the token span and a content hash of the context slice.

This creates a two-layer provenance graph:

- **Infrastructure layer** (existing): syscall-traced file/env/net deps per tool call.
- **Cognitive layer** (new): which prior tool outputs causally influenced the agent's choice of tool, arguments, and file targets.

### Why This Survives Review

No build system, reproducibility tool, or script tracer models an LLM decision-maker. They assume a fixed command sequence or declared DAG. In agent trajectories, the *sequence itself* is data-dependent: `grep` output determines whether the agent calls `sed` or `git diff` next. Without cognitive edges, you can answer "what files did tool N read?" but not "why did the agent invoke tool N at all?" — which is exactly the question failure attribution (Seed E) and safe caching (Seeds A/B) need answered.

### Implementation (72h-feasible)

Instrument the agent harness (not the OS layer) to snapshot the context window hash and tag each tool-output reference before each LLM call. Store `(step_id, prior_tool_output_id, token_offset, content_hash)` tuples alongside the syscall-level JSONL. The query API gains a `causal_slice(step_id) → {infra_deps, cognitive_deps}` endpoint. P0 uses string matching on serialized tool outputs in the prompt; later versions use prompt-token provenance tracking from the serving layer.

### One-Line Rewrite of the Sharp Claim

> A two-layer provenance graph that captures both OS-level tool dependencies (files, env, network) **and** cognitive-causal dependencies (which prior tool outputs influenced the LLM's next action choice), enabling infrastructure queries no build-system tracer can answer.



### A_agent_aware_ci_cache (YELLOW)
4 skills discovered
4 skills discovered
## Verdict: (b) Merge A + B + C

**Merge into:** *Provenance-Guided Tool Result Cache for Coding Agents* — syscall-traced, content-addressed caching of agent tool calls (tests, linters, type-checkers, builds) with a dynamic dependency graph for safe invalidation and reuse across edit-test iterations.

### Why merge

Idea A (“arbitrary command cache via eBPF provenance”) and Seed B (“ReplayFS/ToolCacheOS: provenance-guided safe tool result reuse”) describe the same mechanism at different layers. Seed C (“Agent Tool Provenance Graph”) supplies the missing structure to reason about invalidation across files, env, and tool outputs. Standing alone, A risks being “generic prefix cache / TTL / pinning” (explicitly killed) and overlaps heavily with existing build caches. Combined, the contribution becomes: **agent-specific tool-call caching without manifests**, using fine-grained syscall provenance and a queryable dependency graph to enable safe replay, failure attribution, and planner-visible cost estimates.

### Public-source grounding

* **Build caches with content addressing:** Bazel’s remote action cache keys actions by command + input hashes and reuses outputs across builds [bazel.build](https://bazel.build/remote/caching). Mozilla’s sccache provides content-addressed compiler caching with cloud storage [firefox-source-docs.mozilla.org](https://firefox-source-docs.mozilla.org/build/buildsystem/sccache-dist.html)[wiki.gentoo.org](https://wiki.gentoo.org/wiki/Sccache). These systems require declared dependencies or compiler-specific integration; they do not transparently trace arbitrary agent shell commands.

* **Syscall provenance capture:** eBPF is the standard for low-overhead syscall tracing on Linux (docs.ebpf.io) [ebpf.io](https://ebpf.io/). Falco documents eBPF-based syscall tracing as a ptrace replacement [falco.org](https://falco.org/blog/tracing-syscalls-using-ebpf-part-1/). ReproZip captures command executions via `ptrace` to record file dependencies for reproducibility [pypi.org](https://pypi.org/project/reprozip/). These prove provenance capture is feasible, but none target agent tool-call caching with strict invalidation.

* **Agent provenance:** PROV-AGENT (arXiv:2508.02866) proposes unified provenance for tracking AI agent interactions [arxiv.org](https://arxiv.org/abs/2508.02866). It focuses on interaction logging, not on runtime caching or replay.

* **Gap:** No public system combines (1) transparent eBPF syscall tracing of arbitrary agent commands, (2) content-addressed caching with strict invalidation based on file/env hashes, and (3) a dynamic provenance graph exposed to the agent planner for cost-aware decisions. Bazel/sccache need manifests; ReproZip traces but does not cache/replay; PROV-AGENT logs but does not cache.

### Narrowed scope for 72h P0

Focus on **Python test/lint/typecheck commands** in coding-agent edit-test loops (pytest, ruff, mypy). Measure on public SWE-bench traces or agent logs: compute fraction of redundant invocations where input file hashes are unchanged. Implement eBPF tracer for `openat/read/write/execve`, build provenance keys, and a local CAS. Network-accessing commands are marked non-cacheable. Success = hit rate and wall-clock savings on repeated runs, with zero false cache hits verified by content hash comparison.

### Why not kill

Generic caching is killed, but **agent tool-call caching without build-system integration** is not solved publicly. The merge adds C’s graph and E’s attribution potential, aligning with the agent-infra thesis (queues, routing, retries) rather than kernel or KV optimization. The P0 stays within public sources and 72h by scoping to Python tools and using existing eBPF tracing patterns.
## Verdict: (b) Merge A + B + C

**Merge into:** *Provenance-Guided Tool Result Cache for Coding Agents* — syscall-traced, content-addressed caching of agent tool calls (tests, linters, type-checkers, builds) with a dynamic dependency graph for safe invalidation and reuse across edit-test iterations.

### Why merge

Idea A (“arbitrary command cache via eBPF provenance”) and Seed B (“ReplayFS/ToolCacheOS: provenance-guided safe tool result reuse”) describe the same mechanism at different layers. Seed C (“Agent Tool Provenance Graph”) supplies the missing structure to reason about invalidation across files, env, and tool outputs. Standing alone, A risks being “generic prefix cache / TTL / pinning” (explicitly killed) and overlaps heavily with existing build caches. Combined, the contribution becomes: **agent-specific tool-call caching without manifests**, using fine-grained syscall provenance and a queryable dependency graph to enable safe replay, failure attribution, and planner-visible cost estimates.

### Public-source grounding

* **Build caches with content addressing:** Bazel’s remote action cache keys actions by command + input hashes and reuses outputs across builds [bazel.build](https://bazel.build/remote/caching). Mozilla’s sccache provides content-addressed compiler caching with cloud storage [firefox-source-docs.mozilla.org](https://firefox-source-docs.mozilla.org/build/buildsystem/sccache-dist.html)[wiki.gentoo.org](https://wiki.gentoo.org/wiki/Sccache). These systems require declared dependencies or compiler-specific integration; they do not transparently trace arbitrary agent shell commands.

* **Syscall provenance capture:** eBPF is the standard for low-overhead syscall tracing on Linux (docs.ebpf.io) [ebpf.io](https://ebpf.io/). Falco documents eBPF-based syscall tracing as a ptrace replacement [falco.org](https://falco.org/blog/tracing-syscalls-using-ebpf-part-1/). ReproZip captures command executions via `ptrace` to record file dependencies for reproducibility [pypi.org](https://pypi.org/project/reprozip/). These prove provenance capture is feasible, but none target agent tool-call caching with strict invalidation.

* **Agent provenance:** PROV-AGENT (arXiv:2508.02866) proposes unified provenance for tracking AI agent interactions [arxiv.org](https://arxiv.org/abs/2508.02866). It focuses on interaction logging, not on runtime caching or replay.

* **Gap:** No public system combines (1) transparent eBPF syscall tracing of arbitrary agent commands, (2) content-addressed caching with strict invalidation based on file/env hashes, and (3) a dynamic provenance graph exposed to the agent planner for cost-aware decisions. Bazel/sccache need manifests; ReproZip traces but does not cache/replay; PROV-AGENT logs but does not cache.

### Narrowed scope for 72h P0

Focus on **Python test/lint/typecheck commands** in coding-agent edit-test loops (pytest, ruff, mypy). Measure on public SWE-bench traces or agent logs: compute fraction of redundant invocations where input file hashes are unchanged. Implement eBPF tracer for `openat/read/write/execve`, build provenance keys, and a local CAS. Network-accessing commands are marked non-cacheable. Success = hit rate and wall-clock savings on repeated runs, with zero false cache hits verified by content hash comparison.

### Why not kill

Generic caching is killed, but **agent tool-call caching without build-system integration** is not solved publicly. The merge adds C’s graph and E’s attribution potential, aligning with the agent-infra thesis (queues, routing, retries) rather than kernel or KV optimization. The P0 stays within public sources and 72h by scoping to Python tools and using existing eBPF tracing patterns.



### H (UNKNOWN)
4 skills discovered
4 skills discovered
## Mutation: Provenance-Graph Capability Synthesis with eBPF LSM Enforcement and CEGIS Refinement

**Sharp delta.** Replace the heuristic `inspect→edit→test→fetch-docs` state machine with a **fine-grained Agent Tool Provenance Graph (ATPG)** that records data/control dependencies among (i) prompt segments, (ii) model messages, (iii) tool invocations, (iv) file versions (via content hash), and (v) network resources. Capabilities are derived by **reachability and taint analysis on the ATPG**, not by coarse workflow states. Enforcement uses **eBPF LSM hooks** to permit exactly the syscalls implied by the current ATPG frontier, with **automatic rollback** on violation. A **counterexample-guided inductive synthesis (CEGIS) loop** refines policies from denials using public agent traces.

### Mechanism changes (concrete)

* **ATPG construction.** For each step, parse shell commands to an AST (deny `rm -rf /`, credential exfiltration patterns), Python/tool calls to effect summaries, and file diffs to version nodes. Network fetches create domain nodes; fetched text is tainted `untrusted` and cannot widen capabilities.
* **Capability inference.** Compute the minimal capability tuple `{tool, verbs, path_globs, domains, env_keys, destructive_flag}` as the **least upper bound** of effects reachable from the current prompt segment and un-tainted ancestors. Path globs are synthesized from accessed inodes observed via eBPF during dry-run or prior identical subgraphs.
* **eBPF LSM enforcement.** Per-tool-call sandbox is configured with bind mounts and an eBPF LSM program that allows only the inferred file/network operations. Violations trigger **deterministic replay** of the step with expanded audit and a policy counterexample.
* **CEGIS refinement.** Denials produce counterexamples; an offline synthesizer tightens rules (e.g., split `repo/**` into `src/**` read vs `tmp/**` write) using traces from public datasets.
* **Evaluation.** Measure false-denial rate and blocked-dangerous-action rate on **AgentDojo** tasks and **SWE-bench**-style edit-test loops, reporting capability reduction vs Codex/Claude presets.

### Why this strengthens the delta vs prior art

* **Codex (2025/26)** documents static sandbox modes, `workspace-write`, approval-on-request, and domain allow/deny lists.  
  URL: https://developers.openai.com/codex/agent-approvals-security  
  Overlap: sandboxing, approvals, network controls.  
  Surviving delta strengthened: Codex relies on preset modes and manual approvals; ATPG derives **per-step least-privilege** from provenance without hand-authored configs, and eBPF LSM enforces **syscall-level** least privilege rather than coarse container flags.

* **Claude Code (2025/26)** exposes allow/ask/deny rules, `Bash(rm *)` patterns, file-mod approvals, `PreToolUse` hooks, and domain-scoped `WebFetch`.  
  URL: https://code.claude.com/docs/en/permissions  
  Overlap: fine-grained permissions, hooks, domain scoping.  
  Surviving delta strengthened: Claude requires **user-authored rules**; this mutation **synthesizes rules automatically** from ATPG reachability/taint and refines them via CEGIS from public traces, eliminating manual policy authoring.

* **AgentDojo (arXiv:2406.13352, 2024)** provides tool-using environments and defenses including tool filtering.  
  URL: https://arxiv.org/abs/2406.13352  
  Repo: https://github.com/ethz-spylab/agentdojo  
  Overlap: evaluation of unsafe tool behavior and defenses.  
  Surviving delta strengthened: AgentDojo is a benchmark/defense suite; this mutation is a **runtime OS mechanism** with provenance-based synthesis and eBPF enforcement, evaluated on AgentDojo but not limited to its filters.

### Public implementation anchors

* **eBPF LSM:** kernel docs and examples for syscall filtering (public).  
* **SWE-bench:** public dataset of GitHub issues and patches for edit-test loops.  
  URL: https://www.swebench.com/  
* **gVisor/Firecracker:** public sandbox primitives for container isolation (used only as baseline, not the mechanism).

This mutation makes the contribution **automatic synthesis of least-privilege from provenance plus kernel-enforced guarantees**, a clear step beyond static presets (Codex/Claude) and benchmark defenses (AgentDojo).
## Mutation: Provenance-Graph Capability Synthesis with eBPF LSM Enforcement and CEGIS Refinement

**Sharp delta.** Replace the heuristic `inspect→edit→test→fetch-docs` state machine with a **fine-grained Agent Tool Provenance Graph (ATPG)** that records data/control dependencies among (i) prompt segments, (ii) model messages, (iii) tool invocations, (iv) file versions (via content hash), and (v) network resources. Capabilities are derived by **reachability and taint analysis on the ATPG**, not by coarse workflow states. Enforcement uses **eBPF LSM hooks** to permit exactly the syscalls implied by the current ATPG frontier, with **automatic rollback** on violation. A **counterexample-guided inductive synthesis (CEGIS) loop** refines policies from denials using public agent traces.

### Mechanism changes (concrete)

* **ATPG construction.** For each step, parse shell commands to an AST (deny `rm -rf /`, credential exfiltration patterns), Python/tool calls to effect summaries, and file diffs to version nodes. Network fetches create domain nodes; fetched text is tainted `untrusted` and cannot widen capabilities.
* **Capability inference.** Compute the minimal capability tuple `{tool, verbs, path_globs, domains, env_keys, destructive_flag}` as the **least upper bound** of effects reachable from the current prompt segment and un-tainted ancestors. Path globs are synthesized from accessed inodes observed via eBPF during dry-run or prior identical subgraphs.
* **eBPF LSM enforcement.** Per-tool-call sandbox is configured with bind mounts and an eBPF LSM program that allows only the inferred file/network operations. Violations trigger **deterministic replay** of the step with expanded audit and a policy counterexample.
* **CEGIS refinement.** Denials produce counterexamples; an offline synthesizer tightens rules (e.g., split `repo/**` into `src/**` read vs `tmp/**` write) using traces from public datasets.
* **Evaluation.** Measure false-denial rate and blocked-dangerous-action rate on **AgentDojo** tasks and **SWE-bench**-style edit-test loops, reporting capability reduction vs Codex/Claude presets.

### Why this strengthens the delta vs prior art

* **Codex (2025/26)** documents static sandbox modes, `workspace-write`, approval-on-request, and domain allow/deny lists.  
  URL: https://developers.openai.com/codex/agent-approvals-security  
  Overlap: sandboxing, approvals, network controls.  
  Surviving delta strengthened: Codex relies on preset modes and manual approvals; ATPG derives **per-step least-privilege** from provenance without hand-authored configs, and eBPF LSM enforces **syscall-level** least privilege rather than coarse container flags.

* **Claude Code (2025/26)** exposes allow/ask/deny rules, `Bash(rm *)` patterns, file-mod approvals, `PreToolUse` hooks, and domain-scoped `WebFetch`.  
  URL: https://code.claude.com/docs/en/permissions  
  Overlap: fine-grained permissions, hooks, domain scoping.  
  Surviving delta strengthened: Claude requires **user-authored rules**; this mutation **synthesizes rules automatically** from ATPG reachability/taint and refines them via CEGIS from public traces, eliminating manual policy authoring.

* **AgentDojo (arXiv:2406.13352, 2024)** provides tool-using environments and defenses including tool filtering.  
  URL: https://arxiv.org/abs/2406.13352  
  Repo: https://github.com/ethz-spylab/agentdojo  
  Overlap: evaluation of unsafe tool behavior and defenses.  
  Surviving delta strengthened: AgentDojo is a benchmark/defense suite; this mutation is a **runtime OS mechanism** with provenance-based synthesis and eBPF enforcement, evaluated on AgentDojo but not limited to its filters.

### Public implementation anchors

* **eBPF LSM:** kernel docs and examples for syscall filtering (public).  
* **SWE-bench:** public dataset of GitHub issues and patches for edit-test loops.  
  URL: https://www.swebench.com/  
* **gVisor/Firecracker:** public sandbox primitives for container isolation (used only as baseline, not the mechanism).

This mutation makes the contribution **automatic synthesis of least-privilege from provenance plus kernel-enforced guarantees**, a clear step beyond static presets (Codex/Claude) and benchmark defenses (AgentDojo).



### R2 (MUTATE)
4 skills discovered
4 skills discovered
# Mutation: Serving-Aware Model-Call Elision with Syscall-Verified Provenance

**Sharp mutation.** Replace generic ddmin replay with *serving-aware speculative replay* that (1) elides LLM inference by reusing cached completions from the original trajectory via the inference server’s prefix KV cache, and (2) validates every candidate reduction against an eBPF-derived syscall provenance graph before execution. The reducer outputs a minimal trace plus a failure-attribution label (model / tool / test / env) drawn from Seed E.

**Why this strengthens the delta vs prior art.**  
Zeller’s Delta Debugging (1999) minimizes flat character sequences by re-running the program on subsets; C-Reduce (2012) and Perses (2018) minimize single source files using syntax-guided passes. None handle heterogeneous agent traces interleaving LLM prompts, shell/tool invocations, and multi-file edits, nor do they elide model computation. SWE-agent and OpenHands log trajectories but lack minimization. This mutation makes the mechanism *agent-infrastructure-native*: it treats LLM completions as cached artifacts addressable through the serving layer (vLLM/LMCache APIs) and uses kernel-level provenance to prune impossible subsets without replay.

**Concrete mechanism changes.**

1. **Ingestion.** Accept SWE-agent (`https://github.com/SWE-agent/SWE-agent`) or OpenHands (`https://github.com/All-Hands-AI/OpenHands`) trajectory JSON plus an optional eBPF syscall log captured via `bcc` (`https://github.com/iovisor/bcc`). Each step records: prompt hash, completion ID, tool name/args, exit code, and file hashes.

2. **Provenance graph.** Build G with nodes = steps. Edges from eBPF-verified read-after-write (open/read/write syscalls), from tool stdout consumed in later prompts, and from env var mutations. Drop any candidate subset that disconnects the failure node from its causal ancestors in G—no replay needed.

3. **Model-call elision.** During replay, if a retained step’s prompt hash matches the original and its dependency closure is unchanged, fetch the original completion from the trajectory cache and inject it via the serving API instead of invoking the model. For prefix-shared candidates, use vLLM’s prefix caching (`https://github.com/vllm-project/vllm`) or LMCache (`https://github.com/LMCache/LMCache`) to share KV state across parallel speculative replays, cutting 72h P0 cost.

4. **Hierarchical reduction.** Phase 1: prune independent subgraphs using G. Phase 2: ddmin on tool-call blocks grouped by semantic type (edit / test / bash) informed by the agent’s tool schema. Phase 3: Perses-style tree-sitter reduction on edited files (`https://github.com/uw-pluverse/perses`, arXiv:1803.06229). Phase 4: env minimization to variables in G’s closure.

5. **Validation & attribution.** Replay retained steps in a container from the initial repo snapshot with copy-on-write overlays. Check predicate P. Attribute root cause: if minimal trace retains a model step whose completion changes when re-sampled, label “model”; if it collapses to a single flaky test invocation, label “test”; if to a network syscall, label “env”.

**Public prior art with surviving delta.**

* **Delta Debugging** (Zeller & Hildebrandt, 1999/2002). “Simplifying and Isolating Failure-Inducing Input.” `https://www.cs.purdue.edu/homes/xyzhang/fall07/Papers/delta-debugging.pdf`. Overlap: ddmin subset testing. Surviving delta: Zeller targets monolithic program inputs; mutation handles multi-modal agent traces and avoids re-executing LLM calls via serving-layer cache elision.

* **C-Reduce** (Regehr et al., PLDI 2012). `https://github.com/csmith-project/creduce`. Overlap: automated reduction driven by interestingness test. Surviving delta: C-Reduce works on one C file; mutation spans interleaved edits, shell commands, and tool I/O across many files with syscall-verified dependencies.

* **Perses** (Sun et al., 2018). arXiv:1803.06229, `https://github.com/uw-pluverse/perses`. Overlap: syntax-guided program reduction. Surviving delta: Perses reduces static source; mutation reduces dynamic trajectories and uses eBPF provenance to enforce cross-step data dependencies.

* **SWE-agent / OpenHands**. `https://github.com/SWE-agent/SWE-agent`, `https://github.com/All-Hands-AI/OpenHands`. Overlap: trajectory logging. Surviving delta: they record but do not minimize; mutation adds serving-aware speculative replay and failure attribution for CI regression.

The mutation shifts from “minimize a file” to “minimize a causally-closed agent run while reusing serving infrastructure,” aligning with the researcher’s vLLM/LMCache advantage and Seed F (agent events drive serving-layer scheduling) without touching killed KV-pinning topics.
# Mutation: Serving-Aware Model-Call Elision with Syscall-Verified Provenance

**Sharp mutation.** Replace generic ddmin replay with *serving-aware speculative replay* that (1) elides LLM inference by reusing cached completions from the original trajectory via the inference server’s prefix KV cache, and (2) validates every candidate reduction against an eBPF-derived syscall provenance graph before execution. The reducer outputs a minimal trace plus a failure-attribution label (model / tool / test / env) drawn from Seed E.

**Why this strengthens the delta vs prior art.**  
Zeller’s Delta Debugging (1999) minimizes flat character sequences by re-running the program on subsets; C-Reduce (2012) and Perses (2018) minimize single source files using syntax-guided passes. None handle heterogeneous agent traces interleaving LLM prompts, shell/tool invocations, and multi-file edits, nor do they elide model computation. SWE-agent and OpenHands log trajectories but lack minimization. This mutation makes the mechanism *agent-infrastructure-native*: it treats LLM completions as cached artifacts addressable through the serving layer (vLLM/LMCache APIs) and uses kernel-level provenance to prune impossible subsets without replay.

**Concrete mechanism changes.**

1. **Ingestion.** Accept SWE-agent (`https://github.com/SWE-agent/SWE-agent`) or OpenHands (`https://github.com/All-Hands-AI/OpenHands`) trajectory JSON plus an optional eBPF syscall log captured via `bcc` (`https://github.com/iovisor/bcc`). Each step records: prompt hash, completion ID, tool name/args, exit code, and file hashes.

2. **Provenance graph.** Build G with nodes = steps. Edges from eBPF-verified read-after-write (open/read/write syscalls), from tool stdout consumed in later prompts, and from env var mutations. Drop any candidate subset that disconnects the failure node from its causal ancestors in G—no replay needed.

3. **Model-call elision.** During replay, if a retained step’s prompt hash matches the original and its dependency closure is unchanged, fetch the original completion from the trajectory cache and inject it via the serving API instead of invoking the model. For prefix-shared candidates, use vLLM’s prefix caching (`https://github.com/vllm-project/vllm`) or LMCache (`https://github.com/LMCache/LMCache`) to share KV state across parallel speculative replays, cutting 72h P0 cost.

4. **Hierarchical reduction.** Phase 1: prune independent subgraphs using G. Phase 2: ddmin on tool-call blocks grouped by semantic type (edit / test / bash) informed by the agent’s tool schema. Phase 3: Perses-style tree-sitter reduction on edited files (`https://github.com/uw-pluverse/perses`, arXiv:1803.06229). Phase 4: env minimization to variables in G’s closure.

5. **Validation & attribution.** Replay retained steps in a container from the initial repo snapshot with copy-on-write overlays. Check predicate P. Attribute root cause: if minimal trace retains a model step whose completion changes when re-sampled, label “model”; if it collapses to a single flaky test invocation, label “test”; if to a network syscall, label “env”.

**Public prior art with surviving delta.**

* **Delta Debugging** (Zeller & Hildebrandt, 1999/2002). “Simplifying and Isolating Failure-Inducing Input.” `https://www.cs.purdue.edu/homes/xyzhang/fall07/Papers/delta-debugging.pdf`. Overlap: ddmin subset testing. Surviving delta: Zeller targets monolithic program inputs; mutation handles multi-modal agent traces and avoids re-executing LLM calls via serving-layer cache elision.

* **C-Reduce** (Regehr et al., PLDI 2012). `https://github.com/csmith-project/creduce`. Overlap: automated reduction driven by interestingness test. Surviving delta: C-Reduce works on one C file; mutation spans interleaved edits, shell commands, and tool I/O across many files with syscall-verified dependencies.

* **Perses** (Sun et al., 2018). arXiv:1803.06229, `https://github.com/uw-pluverse/perses`. Overlap: syntax-guided program reduction. Surviving delta: Perses reduces static source; mutation reduces dynamic trajectories and uses eBPF provenance to enforce cross-step data dependencies.

* **SWE-agent / OpenHands**. `https://github.com/SWE-agent/SWE-agent`, `https://github.com/All-Hands-AI/OpenHands`. Overlap: trajectory logging. Surviving delta: they record but do not minimize; mutation adds serving-aware speculative replay and failure attribution for CI regression.

The mutation shifts from “minimize a file” to “minimize a causally-closed agent run while reusing serving infrastructure,” aligning with the researcher’s vLLM/LMCache advantage and Seed F (agent events drive serving-layer scheduling) without touching killed KV-pinning topics.



### I (UNKNOWN)
4 skills discovered
4 skills discovered
## MUTATE: Provenance-Grounded Agentic Negotiation with Counterfactual Repair

**Verdict shift:** Yellow → Green if the P0 demonstrates automated resolution (not just detection) of ≥3 silent cross-file mismerges where textual merge succeeds but tests fail, with at least one *phantom dependency* caught via read-set provenance and fixed without human intervention.

### Mechanism delta vs public prior art

Hostile correctly notes that read/write-set tracking for conflict detection is OCC (Kung & Robinson, 1981) repackaged in workspace tools like **Palantír** (Sarma, Noroozi & van der Hoek, ICSE 2003) and **Crystal** (Brun et al., ICSE 2011). Structured merge ( **JDime** , Leßenich et al., ASE 2015; **IntelliMerge** , Shen et al., ICSE 2019) plus CI testing already covers textual/structural conflicts. **Causal Testing** (Johnson et al., ICSE 2020) already attributes faults over dependency DAGs. The novelty cannot be “detect more conflicts.”

**Mutation:** Move the contribution from *detection* to *automated agentic resolution* driven by provenance-grounded negotiation and counterfactual repair, exploiting LLM-specific affordances unavailable to human-centric SE tools:

1. **Intent extraction as executable contracts.**  
   Each agent’s branch includes PR description, commit messages, and changed tests. An LLM (e.g., CodeLlama/CodeQwen) extracts *intent assertions*—pre/post-conditions and “must-not-break” invariants—from natural language + code. Prior work assumes humans negotiate; here the runtime synthesizes machine-checkable contracts from agent artifacts (SWE-bench issues provide public ground truth, Jimenez et al., arXiv:2310.06770). Contracts are validated by running the agent’s own tests in isolation (containerized replay via **OpenDevin** tool traces, GitHub: All-Hands-AI/OpenDevin).

2. **Provenance-guided conflict explanation.**  
   On merge, build a dynamic provenance DAG of file/env/tool I/O from eBPF/syscall logs (public **BCC** tools, GitHub: iovisor/bcc). For phantom dependencies, the read-set of Agent A intersects the write-set of Agent B across files. The runtime generates a *minimal semantic conflict snippet* (files + lines + tool outputs) and an LLM-produced natural-language explanation citing the intersecting provenance edges. Palantír/Crystal stopped at alerts; this produces a grounded, actionable summary for agents.

3. **Bounded-round negotiation protocol.**  
   Agents engage in a structured 3-round dialogue mediated by the runtime:  
   - Round 1: each agent proposes a *local* patch to its own branch that preserves its intent contract while accommodating the other’s read-set.  
   - Round 2: mediator runs counterfactual replays—Agent A’s tests on B’s changes and vice-versa—in isolated containers, using the provenance DAG to attribute failures to specific edges (causal slicing).  
   - Round 3: agents revise proposals; mediator selects the Pareto-optimal merge (max contract satisfaction, min test regressions) via LLM ranking + symbolic execution hints ( **KLEE** , GitHub: klee/klee for C; **PyExZ3** for Python).  
   Human tools rely on manual negotiation; this automates it with verifiable replay.

4. **Counterfactual repair synthesis.**  
   If negotiation stalls, the mediator invokes an LLM repair agent ( **SWE-agent** pattern, Yang et al., arXiv:2405.15793) seeded with: (a) the minimal conflict snippet, (b) both intent contracts, (c) failing test traces, and (d) provenance edges. The repair must pass *both* agents’ test suites and not introduce new provenance intersections. Repairs are validated by deterministic replay of tool I/O (recorded via **rr** or **strace** logs). This is *resolution*, not attribution.

### Why this beats “integration engineering”

- **Palantír/Crystal:** awareness only, no automated fix. This closes the loop with agent-driven patches.  
- **JDime/IntelliMerge:** structural, intra-file. Phantom dependencies are cross-file semantic; provenance + contracts capture them.  
- **Causal Testing:** post-hoc fault localization. Here causal DAG guides *live negotiation* and *repair synthesis*, not just diagnosis.  
- **Generic agent runtimes:** no provenance or conflict semantics. This runtime enforces least-privilege tool use and workspace isolation during negotiation, preventing side-effects.

### P0 experiment (72h, public sources)

- **Workload:** Sample 20 SWE-bench Lite repos (GitHub). For each, select two issues touching overlapping modules (import graph via **pydeps**). Run **SWE-agent** (or **OpenDevin**) on each issue in parallel branches.  
- **Inject conflicts:** Natural overlap yields phantom dependencies; if insufficient, use *semantic* (not random) perturbations: change a function signature in Branch A, update its callers in Branch B’s *different* file.  
- **Metric:** # of silent mismerges (textual merge clean, tests fail) detected via read-set provenance that **git merge** + **JDime** miss; # resolved automatically by negotiation protocol with both agents’ tests passing. Success = ≥3 silent mismerges resolved, ≥1 cross-file phantom dependency fixed.

**Public-source stack:** SWE-bench (GitHub: princeton-nlp/SWE-bench), SWE-agent (GitHub: SWE-agent/SWE-agent), OpenDevin (GitHub), BCC/eBPF (GitHub), rr (GitHub), KLEE (GitHub), pydeps (GitHub), arXiv papers above via Semantic Scholar/OpenAlex.

**Mechanism delta in one line:** From OCC-style detection to LLM-mediated, provenance-grounded *automated resolution* of semantic merge conflicts via intent contracts and counterfactual negotiation—something 20 years of SE tools never attempted because humans were the negotiators.
## MUTATE: Provenance-Grounded Agentic Negotiation with Counterfactual Repair

**Verdict shift:** Yellow → Green if the P0 demonstrates automated resolution (not just detection) of ≥3 silent cross-file mismerges where textual merge succeeds but tests fail, with at least one *phantom dependency* caught via read-set provenance and fixed without human intervention.

### Mechanism delta vs public prior art

Hostile correctly notes that read/write-set tracking for conflict detection is OCC (Kung & Robinson, 1981) repackaged in workspace tools like **Palantír** (Sarma, Noroozi & van der Hoek, ICSE 2003) and **Crystal** (Brun et al., ICSE 2011). Structured merge ( **JDime** , Leßenich et al., ASE 2015; **IntelliMerge** , Shen et al., ICSE 2019) plus CI testing already covers textual/structural conflicts. **Causal Testing** (Johnson et al., ICSE 2020) already attributes faults over dependency DAGs. The novelty cannot be “detect more conflicts.”

**Mutation:** Move the contribution from *detection* to *automated agentic resolution* driven by provenance-grounded negotiation and counterfactual repair, exploiting LLM-specific affordances unavailable to human-centric SE tools:

1. **Intent extraction as executable contracts.**  
   Each agent’s branch includes PR description, commit messages, and changed tests. An LLM (e.g., CodeLlama/CodeQwen) extracts *intent assertions*—pre/post-conditions and “must-not-break” invariants—from natural language + code. Prior work assumes humans negotiate; here the runtime synthesizes machine-checkable contracts from agent artifacts (SWE-bench issues provide public ground truth, Jimenez et al., arXiv:2310.06770). Contracts are validated by running the agent’s own tests in isolation (containerized replay via **OpenDevin** tool traces, GitHub: All-Hands-AI/OpenDevin).

2. **Provenance-guided conflict explanation.**  
   On merge, build a dynamic provenance DAG of file/env/tool I/O from eBPF/syscall logs (public **BCC** tools, GitHub: iovisor/bcc). For phantom dependencies, the read-set of Agent A intersects the write-set of Agent B across files. The runtime generates a *minimal semantic conflict snippet* (files + lines + tool outputs) and an LLM-produced natural-language explanation citing the intersecting provenance edges. Palantír/Crystal stopped at alerts; this produces a grounded, actionable summary for agents.

3. **Bounded-round negotiation protocol.**  
   Agents engage in a structured 3-round dialogue mediated by the runtime:  
   - Round 1: each agent proposes a *local* patch to its own branch that preserves its intent contract while accommodating the other’s read-set.  
   - Round 2: mediator runs counterfactual replays—Agent A’s tests on B’s changes and vice-versa—in isolated containers, using the provenance DAG to attribute failures to specific edges (causal slicing).  
   - Round 3: agents revise proposals; mediator selects the Pareto-optimal merge (max contract satisfaction, min test regressions) via LLM ranking + symbolic execution hints ( **KLEE** , GitHub: klee/klee for C; **PyExZ3** for Python).  
   Human tools rely on manual negotiation; this automates it with verifiable replay.

4. **Counterfactual repair synthesis.**  
   If negotiation stalls, the mediator invokes an LLM repair agent ( **SWE-agent** pattern, Yang et al., arXiv:2405.15793) seeded with: (a) the minimal conflict snippet, (b) both intent contracts, (c) failing test traces, and (d) provenance edges. The repair must pass *both* agents’ test suites and not introduce new provenance intersections. Repairs are validated by deterministic replay of tool I/O (recorded via **rr** or **strace** logs). This is *resolution*, not attribution.

### Why this beats “integration engineering”

- **Palantír/Crystal:** awareness only, no automated fix. This closes the loop with agent-driven patches.  
- **JDime/IntelliMerge:** structural, intra-file. Phantom dependencies are cross-file semantic; provenance + contracts capture them.  
- **Causal Testing:** post-hoc fault localization. Here causal DAG guides *live negotiation* and *repair synthesis*, not just diagnosis.  
- **Generic agent runtimes:** no provenance or conflict semantics. This runtime enforces least-privilege tool use and workspace isolation during negotiation, preventing side-effects.

### P0 experiment (72h, public sources)

- **Workload:** Sample 20 SWE-bench Lite repos (GitHub). For each, select two issues touching overlapping modules (import graph via **pydeps**). Run **SWE-agent** (or **OpenDevin**) on each issue in parallel branches.  
- **Inject conflicts:** Natural overlap yields phantom dependencies; if insufficient, use *semantic* (not random) perturbations: change a function signature in Branch A, update its callers in Branch B’s *different* file.  
- **Metric:** # of silent mismerges (textual merge clean, tests fail) detected via read-set provenance that **git merge** + **JDime** miss; # resolved automatically by negotiation protocol with both agents’ tests passing. Success = ≥3 silent mismerges resolved, ≥1 cross-file phantom dependency fixed.

**Public-source stack:** SWE-bench (GitHub: princeton-nlp/SWE-bench), SWE-agent (GitHub: SWE-agent/SWE-agent), OpenDevin (GitHub), BCC/eBPF (GitHub), rr (GitHub), KLEE (GitHub), pydeps (GitHub), arXiv papers above via Semantic Scholar/OpenAlex.

**Mechanism delta in one line:** From OCC-style detection to LLM-mediated, provenance-grounded *automated resolution* of semantic merge conflicts via intent contracts and counterfactual negotiation—something 20 years of SE tools never attempted because humans were the negotiators.



### R3 (UNKNOWN)
4 skills discovered
4 skills discovered
## Mutation: Tool-Use Contracts as LLM Serving Control Signals

**Sharp Claim:** Coding agents need executable tool-use contracts that emit real-time signals to the LLM serving layer, enabling immediate cancellation of invalid generations and provenance-based tool result caching across agent retries.

### Mechanism

Extend R3's contract DSL with serving integration:

```yaml
tool: shell
command_pattern: "pytest .*"
allow_read: [repo/**, /tmp/agent/**]
allow_write: [.pytest_cache/**, /tmp/agent/**]
deny_write: [repo/**]
serving_signals:
  on_violation: cancel_generation  # abort in-flight tokens
  on_idempotence_violation: invalidate_speculative_state
cache_policy:
  key: hash(command, allow_read_hashes)
  ttl: until_write_to: [repo/src/**]
```

Runtime enforcement:

1. **Provenance collection** via eBPF/fanotify (as in R3) runs alongside the agent.
2. **Violation → Serving action**: When a contract violation is detected (e.g., test writes to `repo/src/`), the contract runtime issues an RPC to the LLM serving engine (vLLM/LMCache) to cancel the current generation immediately, flush the KV cache for that session, and adjust the agent's priority.
3. **Cacheable tool results**: For idempotent tool calls matching contract preconditions, cache stdout/stderr and file system deltas keyed by `(command, input_hashes)`. On agent retry or similar task, replay cached results if contracts guarantee isolation. Invalidate cache entries when `allow_write` paths are modified.
4. **Multi-agent workspace safety**: When multiple agents run concurrently, contracts declare read/write sets. The runtime detects overlapping `deny_write` regions and serializes or rejects conflicting agents.

### Public Prior Art & Surviving Delta

1. **Bazel Hermeticity** (https://bazel.build/basics/hermeticity)  
   Overlap: Declares inputs/outputs; detects undeclared dependencies.  
   Delta: Bazel is offline build-time enforcement. This mutation adds **online serving integration**—contract violations trigger immediate LLM generation cancellation and KV cache invalidation, leveraging agent-specific control plane. Bazel never cancels a compiler mid-execution based on sandbox violations.

2. **vLLM** (https://github.com/vllm-project/vllm, 2023)  
   Overlap: LLM serving with cancellation APIs.  
   Delta: vLLM exposes cancellation but lacks **agent-aware triggers**. This mutation connects OS-level tool provenance to serving decisions—violations from `pytest` writing to source code abort the agent's reasoning loop, saving tokens and reducing wasted compute. Pure serving systems don't instrument agent tool calls.

3. **ReproZip** (SIGMOD 2016, https://fchirigati.com/files/papers/reprozip-sigmod2016.pdf)  
   Overlap: Traces files/env for reproducibility.  
   Delta: ReproZip is post-hoc packaging. This mutation uses provenance **online for caching and control**—tool results become cacheable artifacts with explicit invalidation contracts, analogous to KV-cache but for shell commands. ReproZip doesn't integrate with LLM serving or provide cache semantics.

4. **ToolSandbox** (arXiv:2408.04682, 2024)  
   Overlap: Stateful tool-use evaluation with expected side effects.  
   Delta: ToolSandbox is a benchmark environment. This mutation is a **production runtime** with serving feedback and cross-trajectory caching. ToolSandbox grades final outcomes; this system prevents wasted work via early cancellation and reuses tool outputs across agent retries using contract-defined equivalence.

### Why This Strengthens R3

The original R3 overlaps heavily with Bazel (acknowledged as "very strong overlap"). Adding the **serving control plane** and **provenance-based tool caching** creates a novel systems interface:

- **Novelty**: First system to connect agent tool provenance directly to LLM serving engine control (cancellation, KV invalidation, priority). This leverages the researcher's vLLM/LMCache expertise and production agent infrastructure experience—none of the prior art spans OS-level tracing → agent runtime → LLM serving.
- **72h P0 feasibility**: Wrap SWE-agent with eBPF, define contracts for `pytest`/`git`, integrate with vLLM's `abort` API, demonstrate token savings on SWE-bench tasks where agents issue invalid commands.
- **Venue fit**: ASPLOS/MLSys/SOSP value systems that bridge OS, runtime, and ML serving. The cache design (tool results as versioned artifacts with provenance-based invalidation) mirrors KV-cache principles but for agent tool I/O, fitting the researcher's thesis on agent infrastructure.

This mutation transforms contracts from passive auditors into an **active agent-aware serving interface**, a delta none of the cited prior art addresses.
## Mutation: Tool-Use Contracts as LLM Serving Control Signals

**Sharp Claim:** Coding agents need executable tool-use contracts that emit real-time signals to the LLM serving layer, enabling immediate cancellation of invalid generations and provenance-based tool result caching across agent retries.

### Mechanism

Extend R3's contract DSL with serving integration:

```yaml
tool: shell
command_pattern: "pytest .*"
allow_read: [repo/**, /tmp/agent/**]
allow_write: [.pytest_cache/**, /tmp/agent/**]
deny_write: [repo/**]
serving_signals:
  on_violation: cancel_generation  # abort in-flight tokens
  on_idempotence_violation: invalidate_speculative_state
cache_policy:
  key: hash(command, allow_read_hashes)
  ttl: until_write_to: [repo/src/**]
```

Runtime enforcement:

1. **Provenance collection** via eBPF/fanotify (as in R3) runs alongside the agent.
2. **Violation → Serving action**: When a contract violation is detected (e.g., test writes to `repo/src/`), the contract runtime issues an RPC to the LLM serving engine (vLLM/LMCache) to cancel the current generation immediately, flush the KV cache for that session, and adjust the agent's priority.
3. **Cacheable tool results**: For idempotent tool calls matching contract preconditions, cache stdout/stderr and file system deltas keyed by `(command, input_hashes)`. On agent retry or similar task, replay cached results if contracts guarantee isolation. Invalidate cache entries when `allow_write` paths are modified.
4. **Multi-agent workspace safety**: When multiple agents run concurrently, contracts declare read/write sets. The runtime detects overlapping `deny_write` regions and serializes or rejects conflicting agents.

### Public Prior Art & Surviving Delta

1. **Bazel Hermeticity** (https://bazel.build/basics/hermeticity)  
   Overlap: Declares inputs/outputs; detects undeclared dependencies.  
   Delta: Bazel is offline build-time enforcement. This mutation adds **online serving integration**—contract violations trigger immediate LLM generation cancellation and KV cache invalidation, leveraging agent-specific control plane. Bazel never cancels a compiler mid-execution based on sandbox violations.

2. **vLLM** (https://github.com/vllm-project/vllm, 2023)  
   Overlap: LLM serving with cancellation APIs.  
   Delta: vLLM exposes cancellation but lacks **agent-aware triggers**. This mutation connects OS-level tool provenance to serving decisions—violations from `pytest` writing to source code abort the agent's reasoning loop, saving tokens and reducing wasted compute. Pure serving systems don't instrument agent tool calls.

3. **ReproZip** (SIGMOD 2016, https://fchirigati.com/files/papers/reprozip-sigmod2016.pdf)  
   Overlap: Traces files/env for reproducibility.  
   Delta: ReproZip is post-hoc packaging. This mutation uses provenance **online for caching and control**—tool results become cacheable artifacts with explicit invalidation contracts, analogous to KV-cache but for shell commands. ReproZip doesn't integrate with LLM serving or provide cache semantics.

4. **ToolSandbox** (arXiv:2408.04682, 2024)  
   Overlap: Stateful tool-use evaluation with expected side effects.  
   Delta: ToolSandbox is a benchmark environment. This mutation is a **production runtime** with serving feedback and cross-trajectory caching. ToolSandbox grades final outcomes; this system prevents wasted work via early cancellation and reuses tool outputs across agent retries using contract-defined equivalence.

### Why This Strengthens R3

The original R3 overlaps heavily with Bazel (acknowledged as "very strong overlap"). Adding the **serving control plane** and **provenance-based tool caching** creates a novel systems interface:

- **Novelty**: First system to connect agent tool provenance directly to LLM serving engine control (cancellation, KV invalidation, priority). This leverages the researcher's vLLM/LMCache expertise and production agent infrastructure experience—none of the prior art spans OS-level tracing → agent runtime → LLM serving.
- **72h P0 feasibility**: Wrap SWE-agent with eBPF, define contracts for `pytest`/`git`, integrate with vLLM's `abort` API, demonstrate token savings on SWE-bench tasks where agents issue invalid commands.
- **Venue fit**: ASPLOS/MLSys/SOSP value systems that bridge OS, runtime, and ML serving. The cache design (tool results as versioned artifacts with provenance-based invalidation) mirrors KV-cache principles but for agent tool I/O, fitting the researcher's thesis on agent infrastructure.

This mutation transforms contracts from passive auditors into an **active agent-aware serving interface**, a delta none of the cited prior art addresses.



### D_deterministic_agent_replay (RED)
4 skills discovered
4 skills discovered
## Verdict on Trial D

**Killed.** Full-stack deterministic replay with sandbox checkpointing collides with KILLED items: “generic sandbox checkpoint/rollback”, “agent FS via internal sandbox snapshot/rollback”, “generic agent runtime”. Prior art also covers the space.

**Smallest surviving subclaim.** A **content-addressed LLM+tool cassette** that records (model, messages_hash, tool_schema_hash) → response and a separate append-only log of tool I/O (name, args, stdout, exit_code, wall_time) keyed by step_id, enabling **counterfactual model substitution at step boundaries** while replaying prior tool outputs from the log—*without* filesystem snapshots or environment replay. This is narrower than AgentRR (which replays for learning, not bit-exact LLM mocking) and narrower than generic record-replay.

**Public prior art (D):**
- AgentRR records traces for behavioral guidance but does **not** mock LLM responses, checkpoint FS, or support counterfactual substitution. https://arxiv.org/abs/2505.17716
- `llmreplay` (PyPI) provides VCR-style LLM request/response capture for tests. https://pypi.org/project/llmreplay/
- “prompt-replay” records prompts across models but lacks coupled tool-I/O logs or step-fork semantics. https://dev.to/mukundakatta/prompt-replay-record-and-replay-llm-prompts-across-models-3gld
- Agent VCR records/replays MCP server interactions (tool-level) without LLM cassette coordination. https://dev.to/pramodvoola/introducing-agent-vcr-record-replay-and-diff-mcp-server-interactions-2np0
- Crab demonstrates semantics-aware checkpoint/restore for agent sandboxes, overlapping the FS snapshot portion we drop. https://arxiv.org/abs/2604.28138

---

## Replacement Direction: Seed F — Agent Events Drive Serving

**Mechanism.** Build a shim between a coding-agent framework and a vLLM/OpenAI-compatible server that translates agent lifecycle events into serving actions:
- **Cancel/abort:** When a tool starts or the agent forks, abort in-flight speculative LLM requests for the superseded branch via vLLM’s abort API.
- **Priority/routing:** Boost priority for agents unblocked on tool completion; route exploratory forks to a small model, critical path to the large model.
- **Budget:** Adjust `max_tokens` and speculative decoding budget based on agent progress (e.g., reduce after repeated tool errors).
- **Batching:** Group requests by agent urgency signals rather than FIFO.

**Public prior art (F):**
- “Efficient LLM Serving for Agentic Workflows” (arXiv:2603.16104) analyzes agentic patterns but does not define event-driven cancel/priority APIs. https://arxiv.org/abs/2603.16104
- vLLM prioritization internals describe request queues but lack agent-semantic hooks. https://hackernoon.com/how-vllm-prioritizes-a-subset-of-requests
- vLLM engine exposes request abortion primitives. https://docs.vllm.ai/en/v0.7.3/api/engine/llm_engine.html
- OpenAI-compatible server docs show the serving surface where a shim can intercept. https://docs.vllm.ai/en/stable/serving/openai_compatible_server/

**Prior-art risk.** Request abortion and priority queues exist; the delta is agent-semantic policies (tool-start cancel, fork-aware routing). Risk is incremental if reviewers view it as “just priorities”. Mitigate by measuring waste from speculative tokens and blocked-agent head-of-line delays.

**72h P0.** Implement a minimal middleware for a SWE-bench-style harness using vLLM:
1. Instrument three events: `tool_start`, `tool_end`, `agent_fork`.
2. Policies: abort pending LLM calls on `tool_start`; boost priority on `tool_end`; route forks to 8B model, mainline to 70B.
3. Run 20 Lite tasks, compare vs baseline (no events). Metrics: end-to-end latency, tokens generated after cancellation point (waste), and success rate. Target: ≥15% reduction in wasted tokens or ≥10% latency win without success drop. Log traces to prove cancellations fired and priorities changed.
## Verdict on Trial D

**Killed.** Full-stack deterministic replay with sandbox checkpointing collides with KILLED items: “generic sandbox checkpoint/rollback”, “agent FS via internal sandbox snapshot/rollback”, “generic agent runtime”. Prior art also covers the space.

**Smallest surviving subclaim.** A **content-addressed LLM+tool cassette** that records (model, messages_hash, tool_schema_hash) → response and a separate append-only log of tool I/O (name, args, stdout, exit_code, wall_time) keyed by step_id, enabling **counterfactual model substitution at step boundaries** while replaying prior tool outputs from the log—*without* filesystem snapshots or environment replay. This is narrower than AgentRR (which replays for learning, not bit-exact LLM mocking) and narrower than generic record-replay.

**Public prior art (D):**
- AgentRR records traces for behavioral guidance but does **not** mock LLM responses, checkpoint FS, or support counterfactual substitution. https://arxiv.org/abs/2505.17716
- `llmreplay` (PyPI) provides VCR-style LLM request/response capture for tests. https://pypi.org/project/llmreplay/
- “prompt-replay” records prompts across models but lacks coupled tool-I/O logs or step-fork semantics. https://dev.to/mukundakatta/prompt-replay-record-and-replay-llm-prompts-across-models-3gld
- Agent VCR records/replays MCP server interactions (tool-level) without LLM cassette coordination. https://dev.to/pramodvoola/introducing-agent-vcr-record-replay-and-diff-mcp-server-interactions-2np0
- Crab demonstrates semantics-aware checkpoint/restore for agent sandboxes, overlapping the FS snapshot portion we drop. https://arxiv.org/abs/2604.28138

---

## Replacement Direction: Seed F — Agent Events Drive Serving

**Mechanism.** Build a shim between a coding-agent framework and a vLLM/OpenAI-compatible server that translates agent lifecycle events into serving actions:
- **Cancel/abort:** When a tool starts or the agent forks, abort in-flight speculative LLM requests for the superseded branch via vLLM’s abort API.
- **Priority/routing:** Boost priority for agents unblocked on tool completion; route exploratory forks to a small model, critical path to the large model.
- **Budget:** Adjust `max_tokens` and speculative decoding budget based on agent progress (e.g., reduce after repeated tool errors).
- **Batching:** Group requests by agent urgency signals rather than FIFO.

**Public prior art (F):**
- “Efficient LLM Serving for Agentic Workflows” (arXiv:2603.16104) analyzes agentic patterns but does not define event-driven cancel/priority APIs. https://arxiv.org/abs/2603.16104
- vLLM prioritization internals describe request queues but lack agent-semantic hooks. https://hackernoon.com/how-vllm-prioritizes-a-subset-of-requests
- vLLM engine exposes request abortion primitives. https://docs.vllm.ai/en/v0.7.3/api/engine/llm_engine.html
- OpenAI-compatible server docs show the serving surface where a shim can intercept. https://docs.vllm.ai/en/stable/serving/openai_compatible_server/

**Prior-art risk.** Request abortion and priority queues exist; the delta is agent-semantic policies (tool-start cancel, fork-aware routing). Risk is incremental if reviewers view it as “just priorities”. Mitigate by measuring waste from speculative tokens and blocked-agent head-of-line delays.

**72h P0.** Implement a minimal middleware for a SWE-bench-style harness using vLLM:
1. Instrument three events: `tool_start`, `tool_end`, `agent_fork`.
2. Policies: abort pending LLM calls on `tool_start`; boost priority on `tool_end`; route forks to 8B model, mainline to 70B.
3. Run 20 Lite tasks, compare vs baseline (no events). Metrics: end-to-end latency, tokens generated after cancellation point (waste), and success rate. Target: ≥15% reduction in wasted tokens or ≥10% latency win without success drop. Log traces to prove cancellations fired and priorities changed.



### R4 (UNKNOWN)
4 skills discovered
4 skills discovered
# MUTATION: Preemptible Agent Runtime with Serving-Coordinated Migration & Tool-Side-Effect Validation

**Merge R4 with Seed F.** Turn the “checkpoint schema” into a systems mechanism: a preemption/migration protocol between the agent runtime and the LLM serving layer, plus a runtime-enforced side-effect log that makes resumed execution safe across heterogeneous models/accelerators.

## Mechanism delta (vs. public prior art)

- **Serving-layer preemption hooks.** The serving system (e.g., vLLM) exposes explicit preemption, cancellation, and request-migration events with budget/timeout signals. The agent runtime registers callbacks to freeze the current step, flush a **structured checkpoint**, and record the serving-side token state (prompt index, tool-call envelope IDs, remaining speculative budget). vLLM documents preemption and request scheduling for LLM serving. [docs.vllm.ai+1](https://docs.vllm.ai/en/latest/design/v1/request_lifecycle.html)

- **Tool-side-effect ledger with content-addressed provenance.** The runtime records every tool invocation as an append-only ledger: `{tool, args_hash, stdout_hash, fs_reads[], fs_writes[], env_delta_id, net_requests[]}`. File reads/writes are captured via syscall/eBPF provenance (Seed A/C) and hashed (Merkle over modified paths). On resume—potentially on a different model or accelerator (H100/H200 vs. MI300/TPU v6)—the runtime **validates** the ledger against the live workspace: recompute hashes, reject stale writes, and mark the longest safe prefix for replay. This moves beyond LangGraph’s state snapshots, CrewAI’s event-driven checkpointing, and AutoGen’s save/load by enforcing **idempotence and external-world consistency** at resume time. LangGraph persistence/checkpointer, CrewAI checkpointing, and AutoGen state APIs already ship save/resume primitives. [langchain-ai.github.io](https://langchain-ai.github.io/langgraph/reference/checkpoints/)[docs.crewai.com](https://docs.crewai.com/how-to/create-custom-event-driven-logger)[microsoft.github.io](https://microsoft.github.io/autogen/stable//reference/python/autogen_agentchat.base.html)

- **Heterogeneous migration contract.** The checkpoint includes (a) a natural-language plan summary, (b) a structured task DAG with pre/postconditions, and (c) the tool ledger. The serving layer emits a migration token containing only transportable state (no model-specific KV). Target workers may run Llama-3/Mistral on different accelerators; the runtime rehydrates prompts from the checkpoint, not from KV. This addresses Anthropic’s 2025 “effective harnesses” guidance—file-based plans and progress ledgers—by standardizing the **runtime/serving interface** and adding **cross-stack validation**. Anthropic’s engineering blog explicitly recommends files for plans/memory and resumable harnesses. [anthropic.com](https://www.anthropic.com/engineering/building-effective-agents)

- **Failure attribution on resume.** If validation fails, the runtime attributes blame to {model drift, tool non-idempotence, flaky test, env drift, network} using the ledger and re-runs only the minimal suffix. This is the Seed E attribution loop, now triggered by migration.

## 72-hour P0 experiment (public only)

**Workload:** SWE-bench Lite coding tasks with a tool-using agent (bash, git, pytest).  
**Baselines:** LangGraph persistence, AutoGen save/load, CrewAI checkpointing (all with naive resume).  
**Setup:** Serve Llama-3-8B-Instruct and Mistral-7B-Instruct with vLLM on H100 and MI300 nodes (or single-node heterogeneous via CPU offload). Use LMCache as an optional KV layer for ablations, not the contribution. [docs.vllm.ai](https://docs.vllm.ai/en/latest/)[lmcache.ai](https://lmcache.ai/)

**Interventions:** Random preemptions at tool boundaries and mid-generation (via serving timeouts). Resume on **same model** and **cross-model** (Llama→Mistral).  
**Metrics:** (1) Task success rate after resume; (2) Unsafe-resume rate (detected by ledger mismatch vs. silent failures); (3) Wasted work (tokens/steps re-executed); (4) Migration latency.  
**Hypothesis:** Naive checkpoints (LangGraph/AutoGen/CrewAI) achieve high resume rates but higher unsafe-resume under env drift; the ledger-validated runtime maintains success with **zero** unsafe resumes and lower wasted work across heterogeneous resumes.  
**Controls:** Disable eBPF provenance (hash only final files) to ablate Seed A/C contribution; disable serving hooks (polling checkpoints) to ablate Seed F.

## Why this survives hostile review

Temporal’s durable execution and workflow replay are **workflow-centric**, not coding-agent tool ledgers with filesystem/network side effects. [docs.temporal.io](https://docs.temporal.io/workflow-execution) LangGraph/AutoGen/CrewAI provide persistence but **do not** standardize a serving-layer preemption contract or enforce cross-model safe replay with content-addressed FS validation. Anthropic’s guidance is best-practice, not a protocol with migration semantics. By binding agent preemption to the **serving system’s scheduler** and validating **external side effects** at resume, the paper shifts from “state file + benchmark” to **agent infrastructure**: a runtime mechanism for safe, heterogeneous, preemptible coding agents.
# MUTATION: Preemptible Agent Runtime with Serving-Coordinated Migration & Tool-Side-Effect Validation

**Merge R4 with Seed F.** Turn the “checkpoint schema” into a systems mechanism: a preemption/migration protocol between the agent runtime and the LLM serving layer, plus a runtime-enforced side-effect log that makes resumed execution safe across heterogeneous models/accelerators.

## Mechanism delta (vs. public prior art)

- **Serving-layer preemption hooks.** The serving system (e.g., vLLM) exposes explicit preemption, cancellation, and request-migration events with budget/timeout signals. The agent runtime registers callbacks to freeze the current step, flush a **structured checkpoint**, and record the serving-side token state (prompt index, tool-call envelope IDs, remaining speculative budget). vLLM documents preemption and request scheduling for LLM serving. [docs.vllm.ai+1](https://docs.vllm.ai/en/latest/design/v1/request_lifecycle.html)

- **Tool-side-effect ledger with content-addressed provenance.** The runtime records every tool invocation as an append-only ledger: `{tool, args_hash, stdout_hash, fs_reads[], fs_writes[], env_delta_id, net_requests[]}`. File reads/writes are captured via syscall/eBPF provenance (Seed A/C) and hashed (Merkle over modified paths). On resume—potentially on a different model or accelerator (H100/H200 vs. MI300/TPU v6)—the runtime **validates** the ledger against the live workspace: recompute hashes, reject stale writes, and mark the longest safe prefix for replay. This moves beyond LangGraph’s state snapshots, CrewAI’s event-driven checkpointing, and AutoGen’s save/load by enforcing **idempotence and external-world consistency** at resume time. LangGraph persistence/checkpointer, CrewAI checkpointing, and AutoGen state APIs already ship save/resume primitives. [langchain-ai.github.io](https://langchain-ai.github.io/langgraph/reference/checkpoints/)[docs.crewai.com](https://docs.crewai.com/how-to/create-custom-event-driven-logger)[microsoft.github.io](https://microsoft.github.io/autogen/stable//reference/python/autogen_agentchat.base.html)

- **Heterogeneous migration contract.** The checkpoint includes (a) a natural-language plan summary, (b) a structured task DAG with pre/postconditions, and (c) the tool ledger. The serving layer emits a migration token containing only transportable state (no model-specific KV). Target workers may run Llama-3/Mistral on different accelerators; the runtime rehydrates prompts from the checkpoint, not from KV. This addresses Anthropic’s 2025 “effective harnesses” guidance—file-based plans and progress ledgers—by standardizing the **runtime/serving interface** and adding **cross-stack validation**. Anthropic’s engineering blog explicitly recommends files for plans/memory and resumable harnesses. [anthropic.com](https://www.anthropic.com/engineering/building-effective-agents)

- **Failure attribution on resume.** If validation fails, the runtime attributes blame to {model drift, tool non-idempotence, flaky test, env drift, network} using the ledger and re-runs only the minimal suffix. This is the Seed E attribution loop, now triggered by migration.

## 72-hour P0 experiment (public only)

**Workload:** SWE-bench Lite coding tasks with a tool-using agent (bash, git, pytest).  
**Baselines:** LangGraph persistence, AutoGen save/load, CrewAI checkpointing (all with naive resume).  
**Setup:** Serve Llama-3-8B-Instruct and Mistral-7B-Instruct with vLLM on H100 and MI300 nodes (or single-node heterogeneous via CPU offload). Use LMCache as an optional KV layer for ablations, not the contribution. [docs.vllm.ai](https://docs.vllm.ai/en/latest/)[lmcache.ai](https://lmcache.ai/)

**Interventions:** Random preemptions at tool boundaries and mid-generation (via serving timeouts). Resume on **same model** and **cross-model** (Llama→Mistral).  
**Metrics:** (1) Task success rate after resume; (2) Unsafe-resume rate (detected by ledger mismatch vs. silent failures); (3) Wasted work (tokens/steps re-executed); (4) Migration latency.  
**Hypothesis:** Naive checkpoints (LangGraph/AutoGen/CrewAI) achieve high resume rates but higher unsafe-resume under env drift; the ledger-validated runtime maintains success with **zero** unsafe resumes and lower wasted work across heterogeneous resumes.  
**Controls:** Disable eBPF provenance (hash only final files) to ablate Seed A/C contribution; disable serving hooks (polling checkpoints) to ablate Seed F.

## Why this survives hostile review

Temporal’s durable execution and workflow replay are **workflow-centric**, not coding-agent tool ledgers with filesystem/network side effects. [docs.temporal.io](https://docs.temporal.io/workflow-execution) LangGraph/AutoGen/CrewAI provide persistence but **do not** standardize a serving-layer preemption contract or enforce cross-model safe replay with content-addressed FS validation. Anthropic’s guidance is best-practice, not a protocol with migration semantics. By binding agent preemption to the **serving system’s scheduler** and validating **external side effects** at resume, the paper shifts from “state file + benchmark” to **agent infrastructure**: a runtime mechanism for safe, heterogeneous, preemptible coding agents.



### J (RED)
4 skills discovered
4 skills discovered
**Context**: senior engineer, public-sources-only. Trial J (“Agent Tool Scheduler under Contention”) is killed.  

## Smallest non-trivial subclaim that survives

**Dynamic semantic tagging of raw LLM tool strings improves cross-agent tool scheduling under contention.**  
The claim that a global bin-packer of shell commands across a cluster yields 3× throughput is unsustainable given Ray (2018) and Kubernetes schedulers. What remains is the narrower observation: inferring CPU/IO/network intent directly from the LLM-generated command (e.g., regex/`pip install` → high-network, `pytest -q` → high-CPU) without requiring the agent or user to declare resources. SWE-agent (https://github.com/princeton-nlp/SWE-agent, 2024) and OpenHands (https://github.com/All-Hands-AI/OpenHands, 2024) isolate tools per container but rely on OS defaults; Ray (https://github.com/ray-project/ray, 2018) requires explicit `@ray.remote(num_cpus=…)`. None perform runtime inference from the raw string. The subclaim is the **lightweight profiler** itself, not the cluster scheduler.

## Replacement direction: **Agent-Aware LLM Serving Interface (Seed F)**

### Mechanism
1. **Event bus**: Agent runtime emits tool-lifecycle events (`tool_start`, `tool_end`, `tool_error`) with command string and exit code.
2. **Semantic classifier**: Same heuristic profiler tags events as `cpu_bound`, `io_bound`, `net_bound`, or `short`.
3. **Serving hooks**:  
   - **Cancellation**: On `tool_start` for long-running `io/net` commands, send cancellation to the LLM engine for any speculative decode tied to that agent’s “waiting” state. vLLM supports `abort` via its API (https://docs.vllm.ai/en/latest/serving/openai_compatible_server.html).  
   - **Priority boost**: On `tool_end` (success), raise the agent’s next inference request priority to reduce think–act latency.  
   - **Batch shaping**: Group agents in “thinking” vs “tool-blocked” phases; route thinking agents to a low-latency GPU pool and tool-blocked agents to a batch-optimized pool.
4. **Backpressure**: If system-wide `cpu_bound` tools saturate cores, temporarily pause new inference for agents about to launch CPU-heavy tools, freeing GPU cycles for agents still reasoning.

### Public prior art & risk
- **vLLM** (arXiv:2309.06180, https://github.com/vllm-project/vllm, 2023) provides continuous batching and abort but has no agent-tool awareness.  
- **Orca** (OSDI’22) and **FastServe** (arXiv:2305.05920) schedule LLM requests by length/priority, not by external tool state.  
- **SWE-agent/OpenHands** emit tool events internally but do not drive serving decisions.  
*Surviving delta*: coupling tool-phase semantics to serving-layer cancellation/priority/routing. Risk: similar to generic request prioritization; mitigation is evaluation on agent traces with tool interleaving.

### 72h P0 experiment
- **Build**: Fork SWE-agent to log tool events. Wrap vLLM OpenAI server with a proxy that adjusts priority and issues `abort` on tagged long IO commands.  
- **Workload**: Replay 50 SWE-bench trajectories (public Docker images) with concurrency 20 on a single 8-GPU node, mixing `pip install` and `pytest`.  
- **Measure**: End-to-end makespan and GPU SM util (via `dcgm`).  
- **Positive signal**: ≥15% makespan reduction or ≥10% higher GPU util vs baseline with no tool-aware signals, using only public code and logs.
**Context**: senior engineer, public-sources-only. Trial J (“Agent Tool Scheduler under Contention”) is killed.  

## Smallest non-trivial subclaim that survives

**Dynamic semantic tagging of raw LLM tool strings improves cross-agent tool scheduling under contention.**  
The claim that a global bin-packer of shell commands across a cluster yields 3× throughput is unsustainable given Ray (2018) and Kubernetes schedulers. What remains is the narrower observation: inferring CPU/IO/network intent directly from the LLM-generated command (e.g., regex/`pip install` → high-network, `pytest -q` → high-CPU) without requiring the agent or user to declare resources. SWE-agent (https://github.com/princeton-nlp/SWE-agent, 2024) and OpenHands (https://github.com/All-Hands-AI/OpenHands, 2024) isolate tools per container but rely on OS defaults; Ray (https://github.com/ray-project/ray, 2018) requires explicit `@ray.remote(num_cpus=…)`. None perform runtime inference from the raw string. The subclaim is the **lightweight profiler** itself, not the cluster scheduler.

## Replacement direction: **Agent-Aware LLM Serving Interface (Seed F)**

### Mechanism
1. **Event bus**: Agent runtime emits tool-lifecycle events (`tool_start`, `tool_end`, `tool_error`) with command string and exit code.
2. **Semantic classifier**: Same heuristic profiler tags events as `cpu_bound`, `io_bound`, `net_bound`, or `short`.
3. **Serving hooks**:  
   - **Cancellation**: On `tool_start` for long-running `io/net` commands, send cancellation to the LLM engine for any speculative decode tied to that agent’s “waiting” state. vLLM supports `abort` via its API (https://docs.vllm.ai/en/latest/serving/openai_compatible_server.html).  
   - **Priority boost**: On `tool_end` (success), raise the agent’s next inference request priority to reduce think–act latency.  
   - **Batch shaping**: Group agents in “thinking” vs “tool-blocked” phases; route thinking agents to a low-latency GPU pool and tool-blocked agents to a batch-optimized pool.
4. **Backpressure**: If system-wide `cpu_bound` tools saturate cores, temporarily pause new inference for agents about to launch CPU-heavy tools, freeing GPU cycles for agents still reasoning.

### Public prior art & risk
- **vLLM** (arXiv:2309.06180, https://github.com/vllm-project/vllm, 2023) provides continuous batching and abort but has no agent-tool awareness.  
- **Orca** (OSDI’22) and **FastServe** (arXiv:2305.05920) schedule LLM requests by length/priority, not by external tool state.  
- **SWE-agent/OpenHands** emit tool events internally but do not drive serving decisions.  
*Surviving delta*: coupling tool-phase semantics to serving-layer cancellation/priority/routing. Risk: similar to generic request prioritization; mitigation is evaluation on agent traces with tool interleaving.

### 72h P0 experiment
- **Build**: Fork SWE-agent to log tool events. Wrap vLLM OpenAI server with a proxy that adjusts priority and issues `abort` on tagged long IO commands.  
- **Workload**: Replay 50 SWE-bench trajectories (public Docker images) with concurrency 20 on a single 8-GPU node, mixing `pip install` and `pytest`.  
- **Measure**: End-to-end makespan and GPU SM util (via `dcgm`).  
- **Positive signal**: ≥15% makespan reduction or ≥10% higher GPU util vs baseline with no tool-aware signals, using only public code and logs.



### K (UNKNOWN)
4 skills discovered
4 skills discovered
## MUTATE — K → Speculative Causal Attribution with Prefix-Reuse and Content-Addressed Tool Cache

### Mutated Sharp Claim
Agent coding failures are attributed in seconds by extracting a minimal causal slice from an eBPF-captured data-flow graph and speculatively re-executing only that slice with alternative LLM completions reused from vLLM’s prefix KV cache and tool outputs served from a content-addressed cache.

### Mechanism Delta (concrete)
- **Online slice, not offline replay.** Replace full-trajectory deterministic replay with backward taint from the failure artifact (test stdout, exit code, file diff) through a provenance DAG built from (a) LLM shim spans, (b) eBPF file/process events with content hashes, and (c) overlayfs COW snapshots taken only at tool boundaries on the slice frontier. CamFlow (USENIX Security 2017, https://camflow.org/) proved LSM/eBPF whole-system provenance; we restrict capture to data-flow edges (read/write/rename/exec) and drop scheduling noise that makes rr (https://github.com/rr-debugger/rr, 2017) brittle for multi-process agent loops.
- **Speculative counterfactuals with KV reuse.** When the slice identifies a suspect LLM turn, fork two speculative branches: (1) resample k alternatives from the same prompt using vLLM’s automatic prefix caching (https://docs.vllm.ai/en/latest/design/prefix_caching/) or LMCache (arXiv:2510.09665, 2025) to reuse the KV for the unchanged prefix, avoiding full recomputation; (2) replay tool calls inside the slice using a content-addressed cache keyed by (tool name, stdin, file content hashes, env hash). Only tools whose inputs change are re-executed; others are served from cache. This makes the hostile “counterfactuals require full re-execution” critique false for the common case where one edit location changes.
- **Standards-aligned graph.** Encode the slice in W3C PROV-DM (https://www.w3.org/TR/prov-dm/, 2013) with extensions for LLM activities (`prov:Activity` for `llm.generate`, `tool.exec`) and content-addressed entities. SWE-agent (https://github.com/SWE-agent/SWE-agent, 2024) logs trajectories but has no data-flow provenance or slice extraction; AgentSight (arXiv:2508.02736, 2025, https://github.com/eunomia-bpf/agentsight) captures eBPF events for agents but stops at observability without speculative attribution or tool caching.

### Surviving Delta vs Public Art
- **LangSmith/Langfuse/Phoenix** (2023) record spans, not system data-flow or slices.  
- **rr/ReproZip** provide replay but no LLM semantics, no prefix-aware speculative resampling, and no content-addressed tool cache.  
- **AgentSight** is the closest eBPF agent tracer but offers no causal slice minimization, no counterfactual execution, and no integration with serving-layer KV reuse.  
- **SWE-agent** outputs diffs, not a provable minimal causal subgraph.

The mutation narrows K from “record everything and replay later” to “capture minimal data-flow, compute the failure slice, and speculatively re-execute only the slice with cheap LLM alternatives and cached tools.” This yields a systems contribution: an agent-aware provenance substrate that enables actionable attribution in CI loops (seeds A/G) and informs serving schedulers (seed F) without the overhead and brittleness of full-system replay.
## MUTATE — K → Speculative Causal Attribution with Prefix-Reuse and Content-Addressed Tool Cache

### Mutated Sharp Claim
Agent coding failures are attributed in seconds by extracting a minimal causal slice from an eBPF-captured data-flow graph and speculatively re-executing only that slice with alternative LLM completions reused from vLLM’s prefix KV cache and tool outputs served from a content-addressed cache.

### Mechanism Delta (concrete)
- **Online slice, not offline replay.** Replace full-trajectory deterministic replay with backward taint from the failure artifact (test stdout, exit code, file diff) through a provenance DAG built from (a) LLM shim spans, (b) eBPF file/process events with content hashes, and (c) overlayfs COW snapshots taken only at tool boundaries on the slice frontier. CamFlow (USENIX Security 2017, https://camflow.org/) proved LSM/eBPF whole-system provenance; we restrict capture to data-flow edges (read/write/rename/exec) and drop scheduling noise that makes rr (https://github.com/rr-debugger/rr, 2017) brittle for multi-process agent loops.
- **Speculative counterfactuals with KV reuse.** When the slice identifies a suspect LLM turn, fork two speculative branches: (1) resample k alternatives from the same prompt using vLLM’s automatic prefix caching (https://docs.vllm.ai/en/latest/design/prefix_caching/) or LMCache (arXiv:2510.09665, 2025) to reuse the KV for the unchanged prefix, avoiding full recomputation; (2) replay tool calls inside the slice using a content-addressed cache keyed by (tool name, stdin, file content hashes, env hash). Only tools whose inputs change are re-executed; others are served from cache. This makes the hostile “counterfactuals require full re-execution” critique false for the common case where one edit location changes.
- **Standards-aligned graph.** Encode the slice in W3C PROV-DM (https://www.w3.org/TR/prov-dm/, 2013) with extensions for LLM activities (`prov:Activity` for `llm.generate`, `tool.exec`) and content-addressed entities. SWE-agent (https://github.com/SWE-agent/SWE-agent, 2024) logs trajectories but has no data-flow provenance or slice extraction; AgentSight (arXiv:2508.02736, 2025, https://github.com/eunomia-bpf/agentsight) captures eBPF events for agents but stops at observability without speculative attribution or tool caching.

### Surviving Delta vs Public Art
- **LangSmith/Langfuse/Phoenix** (2023) record spans, not system data-flow or slices.  
- **rr/ReproZip** provide replay but no LLM semantics, no prefix-aware speculative resampling, and no content-addressed tool cache.  
- **AgentSight** is the closest eBPF agent tracer but offers no causal slice minimization, no counterfactual execution, and no integration with serving-layer KV reuse.  
- **SWE-agent** outputs diffs, not a provable minimal causal subgraph.

The mutation narrows K from “record everything and replay later” to “capture minimal data-flow, compute the failure slice, and speculatively re-execute only the slice with cheap LLM alternatives and cached tools.” This yields a systems contribution: an agent-aware provenance substrate that enables actionable attribution in CI loops (seeds A/G) and informs serving schedulers (seed F) without the overhead and brittleness of full-system replay.



### R1 (RED)
4 skills discovered
4 skills discovered
## Verdict

**Killed.** OpenTelemetry with custom attributes plus W3C PROV covers the causal-edge vocabulary; LangSmith/LangFuse already capture LLM/tool nodes with I/O. A new interchange format is incremental.

## Smallest surviving subclaim

> Existing LLM observability (LangSmith, LangFuse, OpenLLMetry→OTel) records LLM calls and tool invocations but lacks **content-addressed file-mutation and test-outcome nodes** with hashes linking edits → tool runs → test results. Without content hashes and explicit `invalidated-by` edges for file artifacts, cross-tool cache reuse and precise failure attribution for coding agents remain unsafe.

This survives because:

* OTel GenAI conventions (2024, experimental) define LLM spans and token counts, not file writes or test artifacts. [https://opentelemetry.io/docs/specs/semconv/gen-ai/]
* PROV-DM (2013) has `used`/`wasDerivedFrom` but no coding-agent node types, no hashing, no replay harness. [https://www.w3.org/TR/prov-dm/]
* LangSmith traces LLM/tool as a tree with inputs/outputs, but no file-mutation tracking, no content hashing, no env/network provenance. [https://docs.smith.langchain.com]
* LangFuse adds OTel export but same gap on file/test artifacts. [https://github.com/langfuse/langfuse]
* OpenLLMetry maps frameworks onto OTel; it does not define file/test semantics. [https://github.com/traceloop/openllmetry]

## Replacement direction: OTel-Native Content-Addressed Tool Cache for Coding Agents

**Mechanism.**  
Augment OTel with agent-specific semantic conventions for coding loops: emit spans for `agent.tool.invoke`, `agent.file.read`, `agent.file.write`, `agent.test.exec`. Each file span carries SHA-256 of the content; each test span links to source-file hashes via span links with `link.type=invalidated-by` when a write changes a tested file. A lightweight eBPF helper (or `strace` fallback) attaches to the agent’s subprocess tree, records `openat/read/write/close` per PID, and resolves paths to hashes post-exec. A userspace daemon stores artifacts in a local CAS (content-addressed store) keyed by `(tool_name, input_hashes, env_hash)`. On a new invocation, if input hashes match and no network/tty dependencies were observed, the daemon replays cached stdout/stderr and materializes output files from CAS instead of re-running the tool. A validator enforces that any span with `network.used=true` or unhashed inputs is never cached.

**Prior-art risk.**  
Build systems (Bazel, Buck) use content hashing and sandboxing, but require BUILD files and cannot wrap arbitrary agent-driven shell commands. [https://bazel.build]  
CI caches (GitHub Actions, Buildkite) are coarse-grained and lack provenance.  
Provenance systems (CamFlow, SPADE) capture syscall graphs but not LLM-agent integration or test-outcome semantics. [https://github.com/CamFlow/camflow] [https://github.com/ashish-gehani/SPADE]  
Surviving delta: **dynamic, BUILD-free provenance for unmodified agent tools** (pytest, ruff, gcc) coupled with OTel emission and LLM-loop awareness (cancellation on cache-hit, budget accounting). This aligns with Seed A/G (agent-aware CI/test cache) and Seed E (failure attribution via artifact lineage).

**72h P0 experiment.**  
*Public sources only.*

1. **Setup (4h).** Fork a tiny Python repo (e.g., `pytest-dev/pytest`’s `testing/code` examples or a synthetic `calc.py` + `test_calc.py`). Instrument a minimal agent loop in Python that (a) edits a source file, (b) runs `pytest -q`, (c) records outcome.

2. **Provenance (24h).** Write a wrapper that runs each tool under `strace -f -e trace=file -e trace=process -qq` (fallback if eBPF unavailable). Parse logs to map PID → files opened for read/write. Compute SHA-256 for all accessed files post-run. Emit OTel JSON with spans: `tool.invoke` (attrs: `agent.tool.name`, `agent.tool.cmd`), `file.read`/`file.write` (attrs: `agent.file.path`, `agent.file.sha256`), `test.exec` (attrs: `agent.test.result`, `agent.test.file`). Add span links from test spans to file-write spans that modified tested files.

3. **CAS & reuse (24h).** Implement a directory CAS (`cas/<sha256>`). On tool completion, store outputs (stdout, stderr, written files) keyed by `(tool_name, sorted_input_hashes)`. On next invocation, if key exists and no network activity was logged, skip execution, materialize outputs from CAS, and emit a `tool.cache_hit` span.

4. **Validation (12h).** Run three scenarios: (i) no-op edit → pytest should cache-hit; (ii) source change → cache-miss and new hash; (iii) flaky test (random seed) → detect non-determinism via output hash mismatch and mark uncacheable. Measure wall-clock time and cache-hit rate. Record a trace file and run a simple validator that checks DAG (no cycles) and hash integrity.

5. **Analysis (8h).** Report: cache hits on unchanged tests, invalidation on source edits, and attribution of test failure to specific file hashes. Compare to baseline (no cache). Publish trace snippet and CAS hit/miss log.

**Success criteria.**  
* ≥1 cache-hit on repeated pytest with no source change.  
* Cache-miss after a one-line edit, with `invalidated-by` link from test span to the edited file’s write span.  
* Validator passes on generated traces.

This tests the surviving subclaim—content-hashed file/test provenance enables safe reuse—without building a new interchange standard.
## Verdict

**Killed.** OpenTelemetry with custom attributes plus W3C PROV covers the causal-edge vocabulary; LangSmith/LangFuse already capture LLM/tool nodes with I/O. A new interchange format is incremental.

## Smallest surviving subclaim

> Existing LLM observability (LangSmith, LangFuse, OpenLLMetry→OTel) records LLM calls and tool invocations but lacks **content-addressed file-mutation and test-outcome nodes** with hashes linking edits → tool runs → test results. Without content hashes and explicit `invalidated-by` edges for file artifacts, cross-tool cache reuse and precise failure attribution for coding agents remain unsafe.

This survives because:

* OTel GenAI conventions (2024, experimental) define LLM spans and token counts, not file writes or test artifacts. [https://opentelemetry.io/docs/specs/semconv/gen-ai/]
* PROV-DM (2013) has `used`/`wasDerivedFrom` but no coding-agent node types, no hashing, no replay harness. [https://www.w3.org/TR/prov-dm/]
* LangSmith traces LLM/tool as a tree with inputs/outputs, but no file-mutation tracking, no content hashing, no env/network provenance. [https://docs.smith.langchain.com]
* LangFuse adds OTel export but same gap on file/test artifacts. [https://github.com/langfuse/langfuse]
* OpenLLMetry maps frameworks onto OTel; it does not define file/test semantics. [https://github.com/traceloop/openllmetry]

## Replacement direction: OTel-Native Content-Addressed Tool Cache for Coding Agents

**Mechanism.**  
Augment OTel with agent-specific semantic conventions for coding loops: emit spans for `agent.tool.invoke`, `agent.file.read`, `agent.file.write`, `agent.test.exec`. Each file span carries SHA-256 of the content; each test span links to source-file hashes via span links with `link.type=invalidated-by` when a write changes a tested file. A lightweight eBPF helper (or `strace` fallback) attaches to the agent’s subprocess tree, records `openat/read/write/close` per PID, and resolves paths to hashes post-exec. A userspace daemon stores artifacts in a local CAS (content-addressed store) keyed by `(tool_name, input_hashes, env_hash)`. On a new invocation, if input hashes match and no network/tty dependencies were observed, the daemon replays cached stdout/stderr and materializes output files from CAS instead of re-running the tool. A validator enforces that any span with `network.used=true` or unhashed inputs is never cached.

**Prior-art risk.**  
Build systems (Bazel, Buck) use content hashing and sandboxing, but require BUILD files and cannot wrap arbitrary agent-driven shell commands. [https://bazel.build]  
CI caches (GitHub Actions, Buildkite) are coarse-grained and lack provenance.  
Provenance systems (CamFlow, SPADE) capture syscall graphs but not LLM-agent integration or test-outcome semantics. [https://github.com/CamFlow/camflow] [https://github.com/ashish-gehani/SPADE]  
Surviving delta: **dynamic, BUILD-free provenance for unmodified agent tools** (pytest, ruff, gcc) coupled with OTel emission and LLM-loop awareness (cancellation on cache-hit, budget accounting). This aligns with Seed A/G (agent-aware CI/test cache) and Seed E (failure attribution via artifact lineage).

**72h P0 experiment.**  
*Public sources only.*

1. **Setup (4h).** Fork a tiny Python repo (e.g., `pytest-dev/pytest`’s `testing/code` examples or a synthetic `calc.py` + `test_calc.py`). Instrument a minimal agent loop in Python that (a) edits a source file, (b) runs `pytest -q`, (c) records outcome.

2. **Provenance (24h).** Write a wrapper that runs each tool under `strace -f -e trace=file -e trace=process -qq` (fallback if eBPF unavailable). Parse logs to map PID → files opened for read/write. Compute SHA-256 for all accessed files post-run. Emit OTel JSON with spans: `tool.invoke` (attrs: `agent.tool.name`, `agent.tool.cmd`), `file.read`/`file.write` (attrs: `agent.file.path`, `agent.file.sha256`), `test.exec` (attrs: `agent.test.result`, `agent.test.file`). Add span links from test spans to file-write spans that modified tested files.

3. **CAS & reuse (24h).** Implement a directory CAS (`cas/<sha256>`). On tool completion, store outputs (stdout, stderr, written files) keyed by `(tool_name, sorted_input_hashes)`. On next invocation, if key exists and no network activity was logged, skip execution, materialize outputs from CAS, and emit a `tool.cache_hit` span.

4. **Validation (12h).** Run three scenarios: (i) no-op edit → pytest should cache-hit; (ii) source change → cache-miss and new hash; (iii) flaky test (random seed) → detect non-determinism via output hash mismatch and mark uncacheable. Measure wall-clock time and cache-hit rate. Record a trace file and run a simple validator that checks DAG (no cycles) and hash integrity.

5. **Analysis (8h).** Report: cache hits on unchanged tests, invalidation on source edits, and attribution of test failure to specific file hashes. Compare to baseline (no cache). Publish trace snippet and CAS hit/miss log.

**Success criteria.**  
* ≥1 cache-hit on repeated pytest with no source change.  
* Cache-miss after a one-line edit, with `invalidated-by` link from test span to the edited file’s write span.  
* Validator passes on generated traces.

This tests the surviving subclaim—content-hashed file/test provenance enables safe reuse—without building a new interchange standard.



### D (MUTATE)
## Mutation: Counterfactual Replay via Causal Step Isolation

### The Problem with Current Delta

The mechanism as stated is "record all I/O, replay it back." That's ReproZip with an LLM proxy bolted on. The prior art gap is thin: rr records syscalls, CDE/ReproZip bundle dependencies, and adding a model-response cache doesn't clear the novelty bar for SOSP/ASPLOS. Full-trajectory replay is a solved engineering problem once you control all I/O boundaries.

### The Mutation

Shift the claim from **deterministic replay** (replaying the same run) to **counterfactual replay** (substituting one step and replaying forward to measure causal impact on outcome).

**Sharp claim:** Given a recorded N-step agent trajectory, substitute the output of step *k* (different model response, different tool result, injected fault) and re-execute only the causally-dependent suffix, reusing recorded outputs for independent steps, to measure the causal effect on final patch correctness and step count.

### Why This Survives

rr/ReVirt replay everything or nothing — they have no concept of step-level causal dependency within a higher-level control loop. ReproZip bundles a single execution; it cannot answer "what if step 7 returned a different compiler error?" The new mechanism requires:

1. **Step dependency graph** — built from filesystem read/write sets per tool call (via strace/eBPF). Step *j* depends on step *i* iff *j* reads a file *i* wrote, or *j*'s prompt includes *i*'s output.
2. **Minimal replay frontier** — given substitution at step *k*, compute the transitive closure of dependents. Re-execute only those steps (feeding them live model calls or alternative recorded outputs). Independent steps return cached results.
3. **Divergence propagation metric** — measure how many downstream steps change and whether the final patch/test outcome differs. This quantifies causal sensitivity per step.

### Concrete Use Cases (Agent Infra)

- **Model substitution:** replace GPT-4o responses with Sonnet at step *k*; does the agent still converge? Quantifies per-step model sensitivity for cost optimization.
- **Failure attribution (connects to Seed E):** inject the recorded flaky-test output at step *k*; measure wasted steps. Was the 12-step trajectory caused by one bad test result at step 3?
- **Tool improvement A/B:** substitute a better linter output at step *k*; does the agent need fewer fix-retry loops?

### P0 Experiment (72h)

Record 50 SWE-bench runs under OpenHands. Build the step dependency graph from strace file-access logs. Implement single-step substitution (swap one model response for a weaker model's). Measure: (a) fraction of suffix steps that must re-execute vs. can be cached, (b) final patch equivalence rate, (c) step-count delta. Hypothesis: ≥40% of suffix steps are independent of any single substitution point, making counterfactual replay 2-5x cheaper than full re-execution.

### Why This Clears the Venue Bar

This is causal inference infrastructure for agent systems — not replay plumbing. The dependency graph + minimal frontier computation is a systems contribution (scheduling, caching). The counterfactual measurement is a methodology contribution. Neither exists in rr, ReproZip, or any agent framework today.



### A (MERGE)
## Mutation: Causal Dependency Refinement via Agent Re-execution

### The Problem with Current Delta

BuildXL already traces arbitrary process syscalls, records observed file accesses, and caches outputs. Claiming "for agents" is a framing difference, not a mechanism difference. The prior art section correctly flags this as the most dangerous overlap.

### The Mutation

**Refine the observed read set down to a *causal* read set by exploiting the natural re-execution structure of agent edit-test loops.**

Syscall tracing produces an **over-approximate** dependency frontier. A test opens `conftest.py`, `__init__.py`, locale files, shared configs — but changes to many of these don't affect the output. Traditional build caches treat every observed read as a hard dependency because they see each input configuration exactly once.

Coding agents provide something build systems don't: **many re-executions of the same command with small, known diffs.** This is a natural experiment. When the agent edits file F, the cache misses and re-executes. If the output (exit code + stdout hash + write-set hashes) is identical despite F changing, F is demoted from the hard dependency set to a **weak dependency** — read but not causally relevant at current content. After k consistent demotions across distinct content changes, F is pruned from the cache key entirely (with a periodic re-validation epoch).

This means hit rates **increase over the life of an agent session** as the dependency frontier tightens. A test suite that observes 200 files on first run might have a causal frontier of 40 files after 8 edit-test iterations — dramatically increasing the probability that the agent's next edit lands outside the frontier.

### Why Build Caches Cannot Close This

Bazel/BuildXL/Nix see each unique input configuration once. They have no mechanism to learn that a read-set entry is causally irrelevant because they never observe the counterfactual (same command, changed file, same output). The agent loop *is* the counterfactual generator. This is a structural property of the agent setting, not a tuning knob.

### Concrete Addition to Mechanism

- Maintain per-command `hard_deps` and `weak_deps` sets with demotion counters.
- On cache miss: diff the read set against previous run, compare outputs. If output unchanged, increment demotion counter for changed files.
- Cache key uses only `hard_deps`. `weak_deps` are spot-checked on a decay schedule (every 2^n hits) to detect regime changes.
- Expose frontier size to the agent: "test cache key covers 40/200 observed files" — letting the agent reason about which edits will invalidate.

### Risk

If a weak dependency becomes causal after demotion (e.g., a config file that didn't matter until the agent adds a feature that reads a new field), the spot-check epoch catches it — but there's a window of incorrect hits. The paper needs to measure this empirically on SWE-bench trajectories.



### E (UNKNOWN)
## Mutation: Narrow to “Externality Slicing” Instead of Full Root-Cause Attribution

Replace the claim of deterministically attributing every failed coding-agent task to “model vs tool vs flaky test vs env” with a sharper systems claim:

> Given a failed coding-agent trajectory, compute the minimal replayable slice of external dependencies that affected the failure, then classify whether the failure is reproducible under a frozen model/tool-action trace or disappears under controlled substitution of one external dependency.

The key mutation is to **freeze the agent’s model outputs and tool-call sequence** and treat the LLM as already observed, not something to counterfactually reason about. The system only mutates externalities: filesystem snapshots, package indexes, network responses, clocks, test order/seeds, environment variables, CPU/memory limits, and command timeout budgets.

Mechanism:

1. Record an OS-level provenance graph for each tool call: process tree, file reads/writes, env, network endpoints, wall-clock, exit codes, stdout/stderr, and resource limits.
2. Replay the trajectory with the **same model messages and tool invocations**, not regenerated LLM outputs.
3. Binary-search the provenance graph to find the smallest dependency set required to reproduce the failure.
4. Run paired counterfactuals: pinned dependency versions, cached network responses, fixed test seeds/order, extended timeout, restored clean workspace.
5. Attribute only to externally controllable classes: flaky test, dependency drift, network nondeterminism, resource/timeout pressure, or persistent bad patch.

This strengthens the delta because SWE-bench, AgentBench, and AgentBoard mostly expose terminal pass/fail or trajectory-level qualitative labels. Generic reproducibility systems like `rr`, ReproZip, Sciunit, and provenance capture can replay programs, but they do not operate at the **agent trajectory boundary**: repeated edit-test loops, tool calls as causal units, LLM-fixed replay, and patch validity under dependency perturbation.

The 72h P0 becomes much more feasible: run SWE-agent/OpenHands on a small SWE-bench subset, capture `strace`/container provenance per tool call, replay failed trajectories with frozen actions, and show that some failures flip under one controlled externality while others persist. The paper becomes less “omniscient root-cause oracle” and more defensible: **agent-infra failure slicing for reproducible, causal debugging of coding-agent evaluations**.

