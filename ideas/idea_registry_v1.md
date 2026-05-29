# Idea Registry v1

_Generated 2026-05-29T07:10:11.927031Z_

## Seeds A-K

- **A. Agent-Aware CI Cache** — Arbitrary command cache for coding agents using dynamic syscall/eBPF provenance + strict invalidation.
- **B. ReplayFS / ToolCacheOS** — Provenance-guided safe tool result reuse for agent tool calls.
- **C. Agent Tool Provenance Graph** — Dynamic dependency graph over files/env/network/tool outputs.
- **D. Deterministic Agent Replay** — Replay prompts, model outputs, tool I/O, fs, env, network.
- **E. Failure Attribution for Coding Agents** — Attribute failure to model / tool / flaky test / env / dep / network.
- **F. Agent Infra x LLM Serving Interface** — Agent events drive cancellation/priority/routing/batching/speculative budget (NOT KV pinning).
- **G. Agent-Aware CI/Test Cache** — Test/dep/cache reuse for repeated edit-test loops.
- **H. Safe Tool Capability Runtime** — Dynamic least-privilege policy for shell/browser/file/net tools based on agent trajectory.
- **I. Multi-Agent Workspace Conflict Runtime** — Detect & merge concurrent agent edits with provenance + semantic/test validation.
- **J. Agent Tool Scheduler under Contention** — Schedule many agent tool calls under CPU/FS/mem/net contention.
- **K. Agent Observability with Causal Replay** — Causal instrumentation + replay/attribution mechanism (not dashboard).

## Replacement ideas harvested from reviewers

### R1 (from founder_strategist)
1. **Agent Trace Interchange Format**
   - Mechanism: Open schema for agent executions with causal edges among prompts, model outputs, tool calls, files, tests, env, network, and user interventions.
   - 72h P0 experiment: Instrument one open coding-agent loop on SWE-bench Lite tasks and export traces that support replay of at least shell/file/model boundaries.
   - Prior-art risk: OpenTelemetry 2019; W3C PROV 2013; LangSmith 2023.
   - Candidate artifact: `agenttrace` spec + Python/TypeScript SDK + trace viewer adapters.

### R2 (from founder_strategist)
2. **Agent Run Delta Minimizer**
   - Mechanism: Given a failed agent trajectory, automatically minimize the transcript/tool/file history to the smallest causal slice that reproduces the failure.
   - 72h P0 experiment: Record 20 failed open-source coding-agent runs, then delta-debug tool events and file snapshots to isolate minimal reproducing traces.
   - Prior-art risk: Delta debugging/Zeller 1999; C-Reduce 2012; rr/Pernosco-style debugging.
   - Candidate artifact: `agent-reduce`, a failure-minimization CLI for agent traces.

### R3 (from founder_strategist)
3. **Tool-Use Contract Tests for Agents**
   - Mechanism: Generate executable contracts for tool calls: allowed files, expected side effects, network domains, idempotence, and cleanup obligations.
   - 72h P0 experiment: Wrap shell/file tools in an open agent runner and detect contract violations on coding tasks from SWE-bench Lite.
   - Prior-art risk: property-based testing QuickCheck 2000; sandbox policy systems; OpenAI/Anthropic tool-use evals.
   - Candidate artifact: contract DSL + enforcement wrapper for agent tools.

### R4 (from founder_strategist)
4. **Agent Partial-Progress Checkpoint Protocol**
   - Mechanism: Standardize resumable agent state at semantic milestones: issue understanding, patch hypothesis, applied diff, test evidence, failure state.
   - 72h P0 experiment: Run interrupted coding-agent tasks and measure whether another model/agent can resume from structured checkpoints better than from raw transcript.
   - Prior-art risk: workflow engines like Temporal 2019; LangGraph checkpointing 2024.
   - Candidate artifact: checkpoint schema + adapters for coding agents.

### R5 (from founder_strategist)
5. **Causal Flake Triage for Agent Loops**
   - Mechanism: Use repeated replay plus provenance to distinguish model mistake, flaky test, dependency drift, and environment/network failure.
   - 72h P0 experiment: Inject controlled flaky tests/network failures into open repos and evaluate attribution accuracy against log-only baselines.
   - Prior-art risk: DeFlaker 2018; flaky-test detection literature; Sentry-style grouping.
   - Candidate artifact: `agent-flake-triage` library over agent traces.

### R6 (from agent_infra_architect)
- **Agent-Aware Speculative Execution Controller**
  - Mechanism: Use agent plan uncertainty and tool feedback to allocate and cancel speculative decode budgets across branches and models.
  - 72h P0: Wrap vLLM with an agent event listener; fork two continuations on plan branches, cancel losers on tool observation; measure wasted tokens and latency on coding tasks.
  - Prior-art risk: Speculative decoding (2023) and Orca scheduling (2022); agent-driven budget control is less explored.
  - Candidate artifact: Controller daemon + trace dataset of agent branch/cancel events.

### R7 (from agent_infra_architect)
- **Tool Idempotence Oracle via Lightweight Provenance**
  - Mechanism: Infer idempotence and side-effect classes of shell/tool commands from syscall and FS provenance to enable safe retries without full replay.
  - 72h P0: Run coding-agent traces, extract syscall patterns, train/heuristically classify idempotent vs destructive commands; measure safe-retry rate and false positives on replay.
  - Prior-art risk: ReproZip provenance (2014); idempotence inference for arbitrary tools is niche.
  - Candidate artifact: Oracle library + labeled command dataset.

### R8 (from agent_infra_architect)
- **Heterogeneous Accelerator-Aware Tool Placement for Agent Workflows**
  - Mechanism: Co-schedule agent tool subprocesses (compilation, tests, browser) with LLM serving across H100/H200, TPU v6, AMD MI300/MI350, MTIA using predicted benefit and contention signals.
  - 72h P0: Profile tool resource use and LLM latency under colocation; implement simple placer that moves batch tools off critical path; report end-to-end task time and GPU util.
  - Prior-art risk: Cluster schedulers (Mesos 2011, Borg 2015); agent-tool/LLM co-scheduling is underexplored.
  - Candidate artifact: Placer prototype + profiling traces.

### R9 (from prior_art_investigator)
**Mechanism:** Long-running agents accumulate massive context (tool outputs, file contents, error traces). Current compaction (Microsoft Semantic Kernel, Claude Code's built-in summarization) is lossy with no guarantees. Build a system that compacts agent context while providing *provable fidelity bounds*: a compacted trajectory must preserve all information needed to reproduce the same tool-call sequence if replayed. Uses information-theoretic analysis of which context tokens actually influenced model decisions (via attention attribution) to identify safe-to-drop spans.

**72h P0 experiment:** Instrument an open-source coding agent (SWE-agent or Aider). Log full trajectories on SWE-bench tasks. Implement a compactor that drops tool-output spans below an attention-weight threshold. Measure: (a) context reduction ratio, (b) task success rate delta vs. uncompacted, (c) whether the compacted trace replays identically.

### R10 (from prior_art_investigator)
**Prior-art risk:** Medium. Microsoft Semantic Kernel compaction (2025) is heuristic, no fidelity guarantees. LLMLingua (Jiang et al., 2023) compresses prompts but not trajectories. No systems paper formalizes fidelity-bounded trajectory compaction.

### R11 (from prior_art_investigator)
**Candidate artifact:** System + benchmark showing X% compaction with <Y% success rate degradation on SWE-bench, with formal fidelity bounds.

### R12 (from prior_art_investigator)
**Mechanism:** Agents fail silently when their environment drifts between turns (pip install changes a transitive dep, a background process modifies a file, system load changes timing behavior). Build a lightweight runtime that continuously fingerprints the agent's environment (installed packages, file hashes, env vars, listening ports, system load) and raises a structured alert when drift is detected mid-trajectory, *before* the agent wastes tokens on a doomed path. Uses eBPF to intercept environment-mutating syscalls in real-time.

**72h P0 experiment:** Instrument SWE-agent running SWE-bench tasks in Docker. Inject controlled environment drift (mutate a dep version, change an env var, add CPU load) at random trajectory points. Measure: (a) how many turns the agent wastes before failing, (b) whether early drift detection + agent notification reduces wasted turns.

### R13 (from prior_art_investigator)
**Prior-art risk:** Low. Environment fingerprinting exists in CI (Docker content trust, Nix flakes) but no system does *continuous, mid-trajectory* drift detection for agents. Closest is CRIU (checkpoint/restore) but that's for migration, not drift detection.

### R14 (from prior_art_investigator)
**Candidate artifact:** eBPF-based drift detector + SWE-bench evaluation showing X% reduction in wasted agent turns.

### R15 (from prior_art_investigator)
**Mechanism:** Agents spend most wall-clock time waiting: waiting for model inference, waiting for tool execution, waiting for test results. Build a system that analyzes agent trajectory patterns to *prefetch* likely-needed tool results during model inference time. Unlike Speculative Actions (Liargkovas et al., 2025) which speculatively executes tool calls, this system prefetches *read-only* tool results (file contents, grep results, test outputs for unchanged code) into a local cache, and the agent's tool runtime serves them from cache when the prediction hits. Correctness is guaranteed because only read-only operations are prefetched, and cache entries are invalidated on any write.

**72h P0 experiment:** Analyze 1000 SWE-bench trajectories to build a tool-call prediction model (simple n-gram over action sequences). Implement a prefetch daemon that issues predicted read-only tool calls during model inference. Measure: (a) prediction accuracy, (b) cache hit rate, (c) wall-clock speedup.

### R16 (from prior_art_investigator)
**Prior-art risk:** Medium-High. Speculative Actions (2025) is close but executes *all* tool calls speculatively, including writes, requiring rollback. This is narrower (read-only prefetch, no rollback needed) which is both less novel and more practical. Differentiation: prefetch is safe by construction, no correctness risk.

### R17 (from prior_art_investigator)
### R4: Agent Failure Flywheel — Continuous Learning from Production Agent Failures

### R18 (from prior_art_investigator)
**Mechanism:** Build an infrastructure that captures every production agent failure, attributes it (Seed E), extracts a minimal reproduction case, and feeds it back as a regression test for the agent system. Over time, the agent's test suite grows organically from real failures, creating a flywheel where failures make the system more robust. The system must handle the unique challenge that "reproduction" for an LLM agent requires model snapshot + prompt + tool state, not just a unit test.

**72h P0 experiment:** Deploy a coding agent on 200 real GitHub issues. Capture all failures. Build a pipeline that extracts minimal reproduction cases (smallest prompt + initial state that triggers the same failure class). Measure: (a) how many failure classes are captured, (b) whether re-running the agent with fixes on the extracted repro suite catches regressions.

### R19 (from prior_art_investigator)
**Prior-art risk:** Low. Fuzzing and regression test generation (AFL, Csmith) exist for traditional software. No system does this for LLM agent failures. SWE-bench is a static benchmark, not a continuous flywheel.

### R20 (from prior_art_investigator)
**Candidate artifact:** Failure capture + repro extraction pipeline + evidence that the flywheel improves agent reliability over N iterations.

---

### R21 (from skeptical_practitioner)
- **Mechanism:** Current LLM serving layers evict KV cache based on LRU. Agents frequently block on long-running tools (e.g., 20-second compile). By passing an `IO_WAIT(est_duration)` signal from the agent runtime to the serving layer, vLLM can *proactively* page that agent's KV cache to CPU/NVMe, instantly freeing GPU memory for other requests, and schedule the swap-back right before the tool completes.

### R22 (from skeptical_practitioner)
- **72h P0 Experiment:** Hack the vLLM scheduler. Intercept a `sleep(15)` tool call from a mock agent. Assert that vLLM explicitly pages out the KV cache to CPU instantly upon intercept (rather than waiting for LRU eviction), proving freed GPU capacity.

### R23 (from skeptical_practitioner)
- **Prior-Art Risk:** vLLM chunked prefill / automatic swapping; OS-level page swapping.

### R24 (from skeptical_practitioner)
- **Candidate Artifact:** A patch to vLLM that exposes an HTTP endpoint `/agent_wait` allowing client runtimes to signal precise KV offload/reload scheduling.

**2. Semantic Backpressure Controller**

### R25 (from skeptical_practitioner)
- **Mechanism:** In traditional systems, overloaded infrastructure returns HTTP 429s, and clients do exponential backoff. Agents ignore this, hallucinate, and retry blindly, burning massive token budgets. This system acts as a middleware proxy that catches infrastructure backpressure (rate limits, high CPU) and dynamically injects it as semantic context into the prompt ("System overloaded, wait 10s or try a different approach"), pacing the agent without breaking its loop.

### R26 (from skeptical_practitioner)
- **72h P0 Experiment:** Spin up 5 mock agents hitting a rate-limited mock API. Compare the token burn and success rate of standard programmatic backoff versus dynamically injecting "The API is returning 429, wait 5s" directly into the agent's observation window.

### R27 (from skeptical_practitioner)
- **Prior-Art Risk:** Exponential backoff (standard networking); standard prompt engineering.

### R28 (from skeptical_practitioner)
- **Candidate Artifact:** A transparent reverse-proxy for agent tool-calls that translates HTTP/OS errors into semantic prompt observations.

**3. AsyncAgent: Interrupt-Driven LLM Generation**

### R29 (from skeptical_practitioner)
- **Mechanism:** Agents currently block LLM generation while a tool runs. This wastes compute if the agent could be writing a summary, planning the next independent step, or fetching context. This framework allows the LLM to yield an async tool call, continue generation, and receive an interrupt (via prompt injection mid-stream) when the tool completes, maximizing agent throughput.

### R30 (from skeptical_practitioner)
- **72h P0 Experiment:** Modify a standard SWE-agent loop to emit a tool call, immediately continue generating a scratchpad plan, and asynchronously append the tool result to the active context window. Measure end-to-end task completion time vs synchronous execution.

### R31 (from skeptical_practitioner)
- **Prior-Art Risk:** Asynchronous programming (futures/promises); human-in-the-loop interrupts.

### R32 (from skeptical_practitioner)
- **Candidate Artifact:** A Python agent execution loop that supports `yield async_tool` and handles asynchronous context-window updates during active token generation.

***

### R33 (from paper_strategist)
**Mechanism:** While the LLM streams output tokens, a lightweight classifier predicts the likely next tool call from the partial token stream and dispatches it speculatively. If the prediction matches the final tool call, the result is ready with zero additional latency; if not, the speculative execution is aborted. Analogous to branch prediction in CPUs, but at the agent tool-call granularity.

**72h P0 experiment:** Collect 500+ agent execution traces from SWE-bench or open-source coding agents (SWE-agent, Aider, OpenHands). For each tool call, extract the LLM output token prefix at 25/50/75% generation completion. Train a simple classifier (tool type + argument prediction) on these prefixes. Measure: (a) prediction accuracy at each prefix fraction, (b) simulated latency savings assuming speculative execution starts at first confident prediction, (c) wasted compute from mispredictions. Target: >60% accuracy at 50% prefix → meaningful paper signal.

### R34 (from paper_strategist)
**Prior-art risk:** Speculative execution in CPUs and databases is a deep field, but speculative tool dispatch from *partial LLM output streams* is novel. Closest: SGLang's fork/join for speculative LLM *generation* (not tool execution). Risk: LOW.

### R35 (from paper_strategist)
**Candidate artifact:** SpecTool runtime (prefix classifier + speculative dispatcher + commit/abort protocol) integrated into an open-source agent framework, evaluated on SWE-bench.

### R36 (from paper_strategist)
**Mechanism:** Agent tasks exhibit distinct resource phases (reasoning: GPU-bound → code generation: GPU-bound → build: CPU/IO-bound → test: CPU-bound → iterate). A phase detector identifies transitions from tool call patterns in real time and reshapes resource allocation (memory limits, CPU shares, I/O priority, GPU memory reservation) at phase boundaries, improving utilization in multi-tenant agent infrastructure.

**72h P0 experiment:** Instrument 200+ SWE-bench agent runs with fine-grained resource utilization profiling (CPU, memory, GPU utilization, I/O bandwidth per 1-second windows). Correlate with tool call types to identify phase boundaries. Measure: (a) resource utilization variance across phases (target: >2x variance = headroom for shaping), (b) phase transition predictability from recent tool calls, (c) simulated utilization improvement from oracle phase-aware allocation vs. static allocation.

### R37 (from paper_strategist)
**Prior-art risk:** Phase-aware scheduling exists in HPC and data centers (Heracles, ISCA 2015; Paragon, ASPLOS 2013). But those detect phases from hardware counters; agent phases are defined by *semantic* tool call types (edit vs. build vs. test), making detection and policy different. Risk: MEDIUM.

### R38 (from paper_strategist)
**Candidate artifact:** Phase detector + resource shaper daemon, evaluated on multi-agent cluster simulation with real resource traces.

### R39 (from paper_strategist)
**Mechanism:** Systematically inject environmental faults (file permission errors, network timeouts, dependency version mismatches, disk-full, flaky test non-determinism) at tool call boundaries during agent execution, guided by the agent's tool call dependency graph to maximize disruption. Unlike generic chaos engineering, the fuzzer uses causal analysis to identify *maximally disruptive* injection points — the tool calls whose failure cascades farthest through the agent's plan.

**72h P0 experiment:** Instrument SWE-bench agent runs with fault injection hooks at tool call boundaries. Define 8-10 fault types. For each, inject at random tool calls and at graph-critical tool calls (identified by fan-out in the dependency graph). Measure: (a) agent task success rate under each fault type, (b) recovery behavior taxonomy (retry/abandon/workaround), (c) difference in disruption between random and graph-guided injection. Target: graph-guided injection causes >30% more task failures than random injection → the guidance mechanism adds value.

### R40 (from paper_strategist)
**Prior-art risk:** Chaos engineering (Netflix Chaos Monkey, LFI, FATE/DESTINI from OSDI'14). The distinction is agent-execution-graph-guided targeting, not random or exhaustive injection. ToolEmu (2023) simulates tools for safety evaluation but does not adversarially fuzz real environments. Must be clearly *not* "generic fuzzing" (which is on the killed list) — the graph guidance and agent-specific fault taxonomy are the differentiators. Risk: MEDIUM.

### R41 (from paper_strategist)
**Candidate artifact:** AgentFuzz framework + robustness benchmark + fault injection library, evaluated across multiple open-source agent frameworks (SWE-agent, OpenHands, Aider).

---

### R42 (from workload_auditor)
**1. Speculative Tool Execution (Agent Branch Prediction)**
*   **Mechanism:** Agents usually generate a Chain-of-Thought (`<think>`) before emitting a tool call. A streaming infra proxy parses this thought stream to speculatively pre-fetch files, pull Docker images, or start compiling *before* the LLM actually outputs the formal tool invocation.
*   **72h P0 Experiment:** Parse public DeepSeek-Coder or OpenHands SWE-bench traces. Measure the token length (and wall-clock time at 50 tok/sec) between the moment an intention is stated in CoT and the exact tool command. Calculate the potential latency hidden.
*   **Prior-Art Risk:** Speculative execution in CPUs; Speculative decoding in LLMs (though this maps it to I/O).
*   **Candidate Artifact:** A streaming proxy that hooks into vLLM's output stream and triggers background bash/docker jobs speculatively.

**2. Context-Window Garbage Collection (Streaming State Pruning)**
*   **Mechanism:** SWE-agents often spam `cat` or `grep` on huge files, filling up the KV cache context window, leading to high cost, OOMs, and attention degradation. An infra proxy intercepts tool outputs, runs a cheap local cross-encoder against the original goal, and truncates useless tool stdout *before* it is appended to the prompt history.
*   **72h P0 Experiment:** Run a semantic similarity script over the tool outputs in public SWE-bench trajectories. Measure how many tokens can be safely dropped without dropping the lines actually utilized in the fina

### R43 (from implementer)
**Mechanism:** While the LLM generates its next response, speculatively execute the most likely next tool call(s) based on learned transition probabilities from the agent's trajectory history. If the speculation hits, the tool result is ready instantly; if it misses, discard.

**72h P0:** Collect 500+ tool-call traces from a coding agent on SWE-bench. Fit a Markov model (or simple n-gram) over tool-call sequences. Measure speculative hit rate. Estimate wall-clock savings assuming tool calls take 2-30s. No serving changes needed—pure trace analysis + simulation.

### R44 (from implementer)
**Prior-art risk:** CPU speculative execution is ancient, but *agent-level* speculation over tool calls is new. Predictive prefetching in storage (AMP, 2020s) is the closest analogy. Risk: if hit rates are below 30%, the savings don't justify the wasted compute.

### R45 (from implementer)
**Candidate artifact:** Hit-rate curves (speculation accuracy vs. history length) + simulated latency reduction on SWE-bench agent runs.

### R46 (from implementer)
**Mechanism:** Quantify and reduce the "waste" when coding agents abandon a plan mid-execution (e.g., realize an approach won't work after 5 edits and a test run). Instrument the agent runtime to detect plan shifts, measure sunk compute (tokens, tool calls, wall time), and build a system that detects likely-to-fail plans earlier using trajectory features.

**72h P0:** Run a coding agent on 100 SWE-bench tasks with full instrumentation. Identify plan-abandonment events (agent reverts edits, tries a different approach). Measure: what fraction of total compute is "wasted" on abandoned plans? Train a simple early-stopping classifier on trajectory features (error patterns, repeated tool calls, lack of progress). Measure: can we cut waste by 20%+ without hurting success rate?

### R47 (from implementer)
**Prior-art risk:** Early stopping in hyperparameter search (Hyperband, 2018) is analogous. Agent evaluation benchmarks (SWE-bench, 2024) measure success but not waste. Risk: if agents rarely abandon plans, the waste measurement is small and uninteresting.

### R48 (from implementer)
**Candidate artifact:** Waste-ratio measurements + early-stopping classifier with precision/recall curves.

### R49 (from implementer)
**Mechanism:** Many agent tool calls are non-idempotent (appending to a file twice, running a migration twice, installing a package that's already installed). Build a lightweight runtime that detects non-idempotent tool calls before execution by comparing the call's expected preconditions against current state. Prevent repeat-execution bugs that waste agent cycles.

**72h P0:** Collect tool-call traces from a coding agent. Manually label 200 tool calls as idempotent/non-idempotent. Build a precondition checker for the top 5 tool types (file write, shell command, package install, git operation, API call). Measure: how many redundant non-idempotent calls does the checker catch? What fraction of agent "stuck loops" (repeating the same failing action) does it break?

### R50 (from implementer)
**Prior-art risk:** Idempotency in distributed systems (exactly-once semantics) is well-studied, but application to agent tool calls with filesystem state checking is new. Ansible/Chef convergence testing is the closest analogy. Risk: if the checker is just "did this file already change?", it's too simple for a paper.

### R51 (from implementer)
**Candidate artifact:** Taxonomy of agent tool-call idempotency classes + stuck-loop detection rates.

### R52 (from implementer)
**Mechanism:** As agents execute long task sequences, their context window fills with verbose tool outputs (compiler errors, test logs, file contents). Build a compaction layer that replaces raw tool outputs with structured execution summaries while preserving information needed for future decisions. The key insight: what information from step N is actually *used* at step N+k? Track information flow to build minimal summaries.

**72h P0:** Instrument a coding agent on 50 SWE-bench tasks. Log every context window state. For each tool output in context, check if any token from it appears in the agent's subsequent prompts/decisions (proxy for "was this information used?"). Measure: what fraction of context tokens are "dead" (never referenced again)? Build a simple summarizer that replaces dead context with one-line summaries. Re-run agent with compacted context, measure success-rate preservation.

### R53 (from implementer)
**Prior-art risk:** Context window management for LLMs is active (MemGPT 2023, compressive memory). The agent-specific angle (execution trace compaction, not conversational memory) is differentiated. Risk: if the summarizer loses critical information, success rate drops and the paper fails.

### R54 (from implementer)
**Candidate artifact:** Dead-context-ratio measurements + success-rate curves under varying compaction aggressiveness.

---

### R55 (from hostile_reviewer)
1. **Causal Failure Microscope for Coding Agents**
   - **Mechanism:** Record agent trajectory plus tool/file/env/network effects, then run targeted counterfactual replays to classify failure cause.
   - **72h P0 experiment:** Run SWE-agent or OpenHands on 20 SWE-bench Lite tasks; inject flaky tests, network failures, package drift, and model-output perturbations; measure attribution accuracy.
   - **Prior-art risk:** Delta Debugging, 1999/2002; DeFlaker, 2018; SWE-bench, 2024.
   - **Candidate artifact:** Replay/perturbation harness plus labeled failure corpus.

### R56 (from hostile_reviewer)
2. **Trajectory-Derived Tool Capabilities**
   - **Mechanism:** Dynamically synthesize least-privilege file/net/shell capabilities from task state and prior causal graph, then enforce and revise them online.
   - **72h P0 experiment:** Wrap a coding agent’s shell/file tools; compare static allowlist vs trajectory-derived policy on task success and blocked dangerous actions.
   - **Prior-art risk:** Capsicum, 2010; Landlock, 2020; ToolEmu, 2023.
   - **Candidate artifact:** Policy inference/enforcement runtime for agent tools.

### R57 (from hostile_reviewer)
3. **Speculative Branch Budgeting for Agent LLM Calls**
   - **Mechanism:** Agent runtime exposes branch utility, cancellation likelihood, and downstream tool readiness to the LLM serving layer for admission, priority, and cancellation.
   - **72h P0 experiment:** Simulate multi-branch coding agents with vLLM/SGLang backend; compare FIFO vs utility-aware cancellation under fixed GPU budget.
   - **Prior-art risk:** Orca, 2022; vLLM, 2023; Sarathi-Serve, 2024; DistServe, 2024.
   - **Candidate artifact:** Agent-serving control-plane shim and workload generator.

### R58 (from hostile_reviewer)
4. **Semantic Conflict Triage for Parallel Coding Agents**
   - **Mechanism:** Use provenance, touched symbols, tests, and patch intent to triage whether independently generated edits can merge without full CI.
   - **72h P0 experiment:** Generate parallel patches on SWE-bench tasks; compare text merge, static touched-file heuristics, and provenance/test-aware triage.
   - **Prior-art risk:** CRDTs, 2011; Git merge; semantic merge/refactoring-aware merge work.
   - **Candidate artifact:** Conflict classifier plus patch-pair benchmark.

### R59 (from hostile_reviewer)
5. **Agent Dependency Drift Sentinel**
   - **Mechanism:** Detect when agent failure is caused by dependency/environment drift rather than bad reasoning, then propose minimal repair or replay capsule.
   - **72h P0 experiment:** Replay coding-agent trajectories under mutated package versions, env vars, clocks, and network responses; classify drift-induced failures.
   - **Prior-art risk:** Nix, 2004; ReproZip, 2016; CDE, 2011.
   - **Candidate artifact:** Drift injector and attribution dataset.
