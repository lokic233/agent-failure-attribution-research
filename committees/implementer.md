## SEED A: Agent-Aware CI Cache

**VERDICT: GREEN**

The core mechanism—dynamic syscall/eBPF provenance for arbitrary (non-build-system) command caching—is sound and differentiable. Coding agents run edit-test loops with high repetition over commands that build systems don't model (linters, arbitrary scripts, API calls). The key novelty is that inputs include LLM-generated mutations, making invalidation non-trivial compared to static build graphs. A 72h prototype with `strace`/`ptrace` (not full eBPF) on a SWE-bench agent is feasible and would produce a measurable cache-hit signal.

**KILL_RISK:** BuildFS (USENIX ATC 2023-era, eBPF-based build caching) is the closest threat—need clear differentiation via non-build commands and non-deterministic LLM inputs. Also `fabricate`/`riker` (ptrace-based auto-dependency build tools, 2012-2020).

**SUBCLAIM_THAT_SURVIVES:** Even if the full cache system dies, the empirical characterization of "how much compute do coding agents waste re-executing identical-input commands" survives as a useful measurement artifact.

---

## SEED B: ReplayFS / ToolCacheOS

**VERDICT: YELLOW**

Overlaps heavily with Seed A—both cache tool/command results using provenance. The "tool call" abstraction is thinner than A's "arbitrary command" framing because it assumes a well-defined tool API boundary, whereas real coding agents shell out to arbitrary processes. Would merge into A rather than stand alone. The FUSE-layer framing (filesystem-level interposition) could be a viable implementation strategy for A but isn't a distinct research contribution.

**KILL_RISK:** Direct overlap with Seed A. Also, LangChain/LlamaIndex already have tool-result caching (simple memoization, 2023); the provenance-guided invalidation is the only novel delta.

**SUBCLAIM_THAT_SURVIVES:** The observation that tool-call-level caching (at the agent framework boundary) has different granularity tradeoffs than syscall-level caching—this analysis survives as a design-space contribution within A.

---

## SEED C: Agent Tool Provenance Graph

**VERDICT: RED**

Provenance systems are deeply studied: PASS (2006), SPADE (2012), CamFlow (2017), and the W3C PROV model are all mature. Applying provenance to "agent tool calls" instead of "OS operations" is a thin re-framing. The dynamic dependency graph is the mechanism, but the mechanism itself is not new—only the workload is. A reviewer at SOSP would ask: "What structural property of agent provenance graphs requires a fundamentally new representation or algorithm?" Without a convincing answer, this is CamFlow-with-a-wrapper.

**KILL_RISK:** CamFlow (2017, whole-system provenance), SPADE (2012, provenance middleware). Both already capture file/network/process dependencies with richer semantics.

**SUBCLAIM_THAT_SURVIVES:** If agent provenance graphs have measurably different structural properties (depth, branching factor, cycle patterns) compared to traditional workload provenance, that characterization survives as supporting evidence for Seeds A or E.

---

## SEED D: Deterministic Agent Replay

**VERDICT: YELLOW**

Recording LLM API responses + tool I/O and replaying them is engineering, not research—it's a proxy that logs JSON. The interesting research question is harder: can you replay an agent execution with a *different* model and measure behavioral divergence? Or: can you identify the *minimal replay prefix* that reproduces a failure? The `rr` project (Mozilla, 2017) handles syscall-level deterministic replay; the agent layer sits above this and is simpler. Needs a sharper research question to survive review.

**KILL_RISK:** `rr` (2017, deterministic record-replay at syscall level) makes the OS-layer replay trivial. DSPy (2023) already records/replays LLM call traces for optimization. The combination is straightforward.

**SUBCLAIM_THAT_SURVIVES:** A "minimal replay prefix" algorithm—finding the shortest prefix of an agent trace that deterministically reproduces a failure—is a non-trivial algorithmic question that survives regardless of the replay infrastructure.

---

## SEED E: Failure Attribution for Coding Agents

**VERDICT: GREEN**

This is the most practically useful seed. Agent failures are structurally different from microservice failures: the causal chain is (prompt → LLM output → tool call → observation → next prompt → ...), and failure can originate at any link (model hallucination, flaky test, missing dependency, network timeout, environment drift). The mechanism that makes this publishable is *counterfactual attribution*: "if we replaced the model output at step N with the correct action, would the task have succeeded?" This requires replay (Seed D) as a subsystem but asks a sharper question. 72h P0: run a coding agent on 50 SWE-bench tasks, collect failures, manually label root causes, build a counterfactual replayer that swaps individual steps, measure attribution accuracy.

**KILL_RISK:** Sage (SOSP 2021, ML-based RCA for microservices) is the closest in spirit but targets a completely different domain. Risk: if attribution degenerates into a classifier over error messages, reviewers will dismiss it as applied ML.

**SUBCLAIM_THAT_SURVIVES:** The taxonomy of coding-agent failure modes (model error vs. tool error vs. environment error vs. flaky test) with empirical frequencies is a useful artifact regardless of the attribution mechanism.

---

## SEED F: Agent Infra x LLM Serving Interface

**VERDICT: YELLOW**

Each individual mechanism (cancellation, priority, routing, speculative budget) is well-understood in isolation. The contribution is the *interface design*—defining what signals an agent runtime should send to a serving layer. This is valuable engineering but hard to publish as a standalone systems paper: reviewers want a novel mechanism, not an API spec. Better as a component of another paper (e.g., the cancellation aspect supports a cost-reduction paper; the priority aspect supports a latency paper).

**KILL_RISK:** vLLM (2023) already supports priority-based scheduling and request cancellation. Orca (OSDI 2022) does iteration-level scheduling. The "agent events" framing is an API layer, not a mechanism.

**SUBCLAIM_THAT_SURVIVES:** The measurement of "how much GPU compute is wasted by agent plan abandonment" (requests in flight when agents change direction) survives as a motivation for cancellation work, regardless of the interface design.

---

## SEED G: Agent-Aware CI/Test Cache

**VERDICT: YELLOW**

Very close to Seed A but scoped to tests. Test selection is heavily studied: Ekstazi (2015), STARTS (2017), Microsoft's predictive test selection (2018). The agent-specific insight—agents make many small, localized edits and re-run full test suites—is real but incremental. Merge into Seed A: the provenance-based cache should handle tests as a special case of arbitrary commands, not as a separate system.

**KILL_RISK:** Ekstazi (ISSTA 2015, dependency-based test selection), Google's predictive test selection (ICSE-SEIP 2018). Both are mature and deployed at scale.

**SUBCLAIM_THAT_SURVIVES:** The empirical measurement of "agent test redundancy ratio" (fraction of test executions that are provably redundant given file-level change tracking) survives as motivation for A.

---

## SEED H: Safe Tool Capability Runtime

**VERDICT: GREEN**

Dynamic least-privilege based on agent trajectory is a genuinely novel framing. Traditional capability systems (Capsicum 2010, pledge/unveil in OpenBSD) are *static*: you declare capabilities at program start. The insight here is that agent privileges should *narrow monotonically* as the task clarifies: early exploration needs broad file/network access; late execution (applying a patch) needs write access to specific files only. This "progressive restriction" model hasn't been formalized for LLM agents. 72h P0: build a seccomp-bpf policy engine that reads agent tool-call history, define 3-4 capability profiles (explore/edit/test/submit), switch profiles based on trajectory patterns, measure policy violations on SWE-bench runs.

**KILL_RISK:** Capsicum (USENIX Security 2010, capability mode for UNIX). E2B sandboxes (2023) provide per-agent isolation but without trajectory-based narrowing. Risk: if the dynamic narrowing is just a state machine with hand-coded transitions, reviewers will call it a policy engine, not a research contribution.

**SUBCLAIM_THAT_SURVIVES:** The observation that agent tool-use follows a phase structure (explore → edit → validate → submit) with measurably different capability requirements per phase survives as a security-relevant characterization.

---

## SEED I: Multi-Agent Workspace Conflict Runtime

**VERDICT: YELLOW**

The scenario (multiple coding agents editing the same repo concurrently) is emerging but not yet common enough for strong evaluation. The mechanism—provenance-aware merge with semantic/test validation—is interesting, but git already handles most textual conflicts, and semantic conflicts (two agents both "fix" the same bug differently) are rare in current benchmarks. The paper needs to *create* the multi-agent scenario convincingly, which adds evaluation burden.

**KILL_RISK:** Git merge + operational transform are mature. CSCW literature on collaborative editing (2010s) covers many conflict patterns. The novel delta (LLM-generated edits have different conflict patterns than human edits) is unproven.

**SUBCLAIM_THAT_SURVIVES:** An empirical measurement of multi-agent conflict rates (how often do N agents working on the same repo produce conflicting edits?) survives as a workload characterization, regardless of the resolution mechanism.

---

## SEED J: Agent Tool Scheduler under Contention

**VERDICT: YELLOW**

Scheduling under resource contention is deeply studied in OS and distributed systems. To differentiate, you need an agent-specific scheduling insight—e.g., agent tool calls have *dependency chains* that can be extracted from the LLM's plan, enabling look-ahead scheduling; or tool calls have *predictable resource profiles* (compile = CPU-heavy, test = IO-heavy) enabling heterogeneous packing. Without such an insight, this is "Kubernetes for agent tool calls."

**KILL_RISK:** Borg (EuroSys 2015), Kubernetes resource management, and fair-share schedulers are all mature. The agent workload characterization is the only novel component.

**SUBCLAIM_THAT_SURVIVES:** The workload characterization of agent tool calls under contention (resource profiles, dependency structure, arrival patterns) survives as a useful dataset/analysis regardless of the scheduler design.

---

## SEED K: Agent Observability with Causal Replay

**VERDICT: DOWNGRADE → merge into Seed E**

This overlaps with both D (replay) and E (attribution). "Causal instrumentation" for agents is exactly what E needs as its mechanism (counterfactual attribution requires causal reasoning about the agent's decision chain). Coz (SOSP 2015, causal profiling) is the methodological inspiration, but the application to agent failures is better framed as E's mechanism than as a standalone seed. As a standalone, a reviewer would ask: "Is this a dashboard? A replay tool? A profiler?" The answer is "all three," which usually means "none well."

**KILL_RISK:** Direct overlap with Seeds D and E. Coz (SOSP 2015) for the causal profiling methodology. LangSmith/Braintrust (2023-2024) for agent observability platforms.

**SUBCLAIM_THAT_SURVIVES:** The causal model of agent execution (formalizing happens-before, could-have-caused, and would-have-prevented relations over agent traces) survives as a theoretical contribution that strengthens E.

---

## REPLACEMENT IDEAS

### R1: Speculative Tool Execution for Agents

**Mechanism:** While the LLM generates its next response, speculatively execute the most likely next tool call(s) based on learned transition probabilities from the agent's trajectory history. If the speculation hits, the tool result is ready instantly; if it misses, discard.

**72h P0:** Collect 500+ tool-call traces from a coding agent on SWE-bench. Fit a Markov model (or simple n-gram) over tool-call sequences. Measure speculative hit rate. Estimate wall-clock savings assuming tool calls take 2-30s. No serving changes needed—pure trace analysis + simulation.

**Prior-art risk:** CPU speculative execution is ancient, but *agent-level* speculation over tool calls is new. Predictive prefetching in storage (AMP, 2020s) is the closest analogy. Risk: if hit rates are below 30%, the savings don't justify the wasted compute.

**Candidate artifact:** Hit-rate curves (speculation accuracy vs. history length) + simulated latency reduction on SWE-bench agent runs.

### R2: Agent Plan Abandonment Cost Analyzer

**Mechanism:** Quantify and reduce the "waste" when coding agents abandon a plan mid-execution (e.g., realize an approach won't work after 5 edits and a test run). Instrument the agent runtime to detect plan shifts, measure sunk compute (tokens, tool calls, wall time), and build a system that detects likely-to-fail plans earlier using trajectory features.

**72h P0:** Run a coding agent on 100 SWE-bench tasks with full instrumentation. Identify plan-abandonment events (agent reverts edits, tries a different approach). Measure: what fraction of total compute is "wasted" on abandoned plans? Train a simple early-stopping classifier on trajectory features (error patterns, repeated tool calls, lack of progress). Measure: can we cut waste by 20%+ without hurting success rate?

**Prior-art risk:** Early stopping in hyperparameter search (Hyperband, 2018) is analogous. Agent evaluation benchmarks (SWE-bench, 2024) measure success but not waste. Risk: if agents rarely abandon plans, the waste measurement is small and uninteresting.

**Candidate artifact:** Waste-ratio measurements + early-stopping classifier with precision/recall curves.

### R3: Agent Tool Call Idempotency Checker

**Mechanism:** Many agent tool calls are non-idempotent (appending to a file twice, running a migration twice, installing a package that's already installed). Build a lightweight runtime that detects non-idempotent tool calls before execution by comparing the call's expected preconditions against current state. Prevent repeat-execution bugs that waste agent cycles.

**72h P0:** Collect tool-call traces from a coding agent. Manually label 200 tool calls as idempotent/non-idempotent. Build a precondition checker for the top 5 tool types (file write, shell command, package install, git operation, API call). Measure: how many redundant non-idempotent calls does the checker catch? What fraction of agent "stuck loops" (repeating the same failing action) does it break?

**Prior-art risk:** Idempotency in distributed systems (exactly-once semantics) is well-studied, but application to agent tool calls with filesystem state checking is new. Ansible/Chef convergence testing is the closest analogy. Risk: if the checker is just "did this file already change?", it's too simple for a paper.

**Candidate artifact:** Taxonomy of agent tool-call idempotency classes + stuck-loop detection rates.

### R4: Agent Context Compaction via Execution Summaries

**Mechanism:** As agents execute long task sequences, their context window fills with verbose tool outputs (compiler errors, test logs, file contents). Build a compaction layer that replaces raw tool outputs with structured execution summaries while preserving information needed for future decisions. The key insight: what information from step N is actually *used* at step N+k? Track information flow to build minimal summaries.

**72h P0:** Instrument a coding agent on 50 SWE-bench tasks. Log every context window state. For each tool output in context, check if any token from it appears in the agent's subsequent prompts/decisions (proxy for "was this information used?"). Measure: what fraction of context tokens are "dead" (never referenced again)? Build a simple summarizer that replaces dead context with one-line summaries. Re-run agent with compacted context, measure success-rate preservation.

**Prior-art risk:** Context window management for LLMs is active (MemGPT 2023, compressive memory). The agent-specific angle (execution trace compaction, not conversational memory) is differentiated. Risk: if the summarizer loses critical information, success rate drops and the paper fails.

**Candidate artifact:** Dead-context-ratio measurements + success-rate curves under varying compaction aggressiveness.

---

## TOP 2 RECOMMENDATIONS

### 1. Seed E — Failure Attribution for Coding Agents

**Why push hardest:** This has the clearest path to a strong paper. The research question is crisp ("given a failed agent run, which step caused the failure?"), the evaluation methodology is concrete (run on SWE-bench, compare attributed root causes against human labels), and the mechanism (counterfactual replay—swap individual steps and re-execute) is novel in the agent context. It directly leverages the researcher's production agent experience (queues, retries, DLQ all exist because failures happen and you need to route them). The failure taxonomy itself is a contribution even if the attribution algorithm is imperfect. Target: **SOSP or OSDI** (systems framing: the agent runtime as a fault-tolerant system) or **MLSys** (ML systems framing: debugging ML-driven automation).

72h P0 is tight but achievable: run agent → collect 30+ failures → manual-label root causes → build counterfactual replayer for one failure type (model vs. tool) → measure precision.

### 2. Seed A — Agent-Aware CI Cache with Dynamic Provenance

**Why push hardest:** This has the strongest *systems mechanism*. eBPF/ptrace-based provenance capture for arbitrary commands is well-understood infrastructure, but applying it to the agent edit-test loop with LLM-generated inputs creates a new invalidation challenge: the cache key must include a representation of the LLM's mutation, not just file hashes. The 72h prototype is the most concrete of any seed: wrap `strace` around agent tool calls, build a dependency graph, implement a simple cache, measure hit rate on SWE-bench. The expected result (agents re-execute 40-70% redundant commands) would be a strong headline number. Target: **ASPLOS** (microarchitecture of agent execution) or **USENIX ATC** (practical systems).

The synergy with E is strong: provenance from A feeds into attribution in E. Together they could form a two-paper arc.

---

## STRONGEST SELF-REJECTION

**Against Seed E (Failure Attribution):**

The most damaging critique: *counterfactual replay is intractable for the interesting cases.* When you swap a model output at step N and re-execute from there, the new trajectory diverges immediately because the LLM is stochastic—you're no longer testing "what if step N were correct?" but "what happens with a different random trajectory from step N?" To make counterfactuals meaningful, you need *the same model with a corrected input* or *a gold-standard action sequence*, neither of which exists for novel tasks. This collapses the counterfactual mechanism into simple heuristics ("the step before the first error is probably the cause"), which a reviewer at SOSP would dismiss as insufficiently rigorous. The paper would need to address the stochasticity problem head-on—possibly via multiple-sample counterfactuals with statistical attribution—which significantly complicates the 72h prototype and may push the work toward a 6-month timeline.
