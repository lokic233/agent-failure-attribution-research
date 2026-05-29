## SEED A: Agent-Aware CI Cache

**VERDICT: YELLOW**

The mechanism — eBPF syscall tracing to derive content-addressed cache keys for arbitrary agent-issued commands — is concrete and measurable. However, BuildFS (FAST'23) already uses eBPF to capture file-level provenance for reproducible builds, and the gap between "build commands" and "arbitrary agent commands" needs careful articulation. The paper lives or dies on proving that dynamically-generated commands (unknown grammar, partial-state dependencies) have structural properties existing build-cache systems cannot handle.

**KILL_RISK:**
1. BuildFS (FAST 2023) — eBPF-based file provenance for build caching; mechanism overlap is high
2. Bazel/Buck2 remote execution — hermetic content-addressed caching; "arbitrary command" angle must clearly exceed what these handle

**SUBCLAIM_THAT_SURVIVES:** eBPF-derived provenance fingerprints for dynamically-generated shell commands enable sound invalidation even when the command grammar is unknown at cache-design time.

---

## SEED B: ReplayFS / ToolCacheOS

**VERDICT: YELLOW**

Provenance-guided safe reuse of tool call results (APIs, web fetches, shell commands) is practically useful, but the mechanism is insufficiently differentiated from Seed A. The "safe reuse" framing needs a formal model specifying *when* a cached tool result is semantically equivalent under evolved agent context. Without that formalism, this collapses into HTTP conditional caching (ETags, RFC 7234) plus standard memoization.

**KILL_RISK:**
1. HTTP conditional caching (RFC 7234) + ETag-based invalidation — already handles stateless API memoization
2. Overlap with Seed A — if both use syscall/IO provenance for caching, reviewers will ask why this is a separate contribution

**SUBCLAIM_THAT_SURVIVES:** A formal reuse-safety predicate over `(tool_call, observed_state)` pairs that guarantees behavioral equivalence under agent context evolution.

---

## SEED C: Agent Tool Provenance Graph

**VERDICT: RED**

Data provenance systems are deeply studied (PASS, CamFlow, SPADE, and 20+ years of provenance workshop papers). The agent-specific novelty — that dependencies span files, environment, network, and LLM outputs — does not clearly exceed what CamFlow already captures at the OS level. Without a concrete downstream use (attribution? caching? safety?), this is a building block looking for a paper, not a paper.

**KILL_RISK:**
1. CamFlow (SoCC 2017) — whole-system provenance capture via LSM hooks; already covers files/network/processes
2. SPADE (TaPP 2012) — cross-layer provenance graphs with pluggable collectors

**SUBCLAIM_THAT_SURVIVES:** LLM reasoning steps introduce a novel provenance node type (non-deterministic transformation with opaque semantics) that existing provenance algebras cannot represent without extension.

---

## SEED D: Deterministic Agent Replay

**VERDICT: YELLOW**

Record/replay is extensively studied (rr, CRIU, ReVirt, R2). The agent-specific contribution is that LLM API calls are the dominant non-determinism source, and they are coarse-grained (kilobytes per call, not instructions). This simplifies recording but introduces a new challenge: replay fidelity breaks when the model version changes between record and replay. The paper needs to prove agent replay has unique challenges that rr-style systems don't address.

**KILL_RISK:**
1. rr (Mozilla) — user-space record/replay with syscall interception; adding LLM API recording is arguably incremental
2. R2 (OSDI 2008) — deterministic replay for multiprocessors; the conceptual framework subsumes agent replay

**SUBCLAIM_THAT_SURVIVES:** Model-version-aware replay — detecting when a recorded LLM response would diverge under a newer model and bounding the semantic impact of that divergence on downstream agent actions.

---

## SEED E: Failure Attribution for Coding Agents

**VERDICT: GREEN**

Agent failures have a unique taxonomy (model hallucination, tool crash, flaky test, environment drift, dependency conflict, network timeout) that existing fault localization doesn't address. The mechanism — instrumented execution traces plus divergence analysis between successful and failed runs across the taxonomy — is concrete. The evaluation is clean: inject known faults across categories, measure attribution accuracy against baselines (random, majority-class, generic RCA). This has the structure of a real paper: sharp claim, well-defined mechanism, natural evaluation.

**KILL_RISK:**
1. Spectrum-based fault localization (Tarantula 2005, Ochiai) — works on test-level signals but doesn't handle the model/tool/env taxonomy
2. SWE-bench failure analysis papers (2024) — characterize agent failure modes but don't attribute them mechanistically

**SUBCLAIM_THAT_SURVIVES:** A classifier that distinguishes model errors from infrastructure errors using execution trace features alone, without access to model internals, with measurable accuracy on a labeled failure corpus.

---

## SEED F: Agent Infra x LLM Serving Interface

**VERDICT: GREEN**

Current serving systems (vLLM, SGLang, Orca) treat all requests as independent. Agent requests have exploitable structure: sequential dependencies, speculative branches the agent may abandon, priority inversions (user-blocking vs. background exploration). Exposing agent-level signals (cancel, priority, expected-length, speculative-flag) to the serving scheduler is a clean systems interface contribution. SGLang (ICLR 2024) optimizes program-level token patterns but does not incorporate agent orchestration signals. The 72h P0 is focused: modify vLLM to accept cancellation hints from an agent harness, measure wasted-compute reduction on real traces.

**KILL_RISK:**
1. SGLang (ICLR 2024) — program-level serving optimization; if they extend to agent-level signals, this is scooped
2. Mooncake / DistServe (OSDI 2024) — disaggregated serving architectures; agent-awareness may be a natural extension of their prefill/decode separation

**SUBCLAIM_THAT_SURVIVES:** Agent-initiated early cancellation of abandoned inference requests reduces GPU compute waste by a measurable fraction without increasing end-to-end task completion latency.

---

## SEED G: Agent-Aware CI/Test Cache

**VERDICT: DOWNGRADE** (collapses into Seed A)

This is Seed A restricted to test/build commands. The restriction removes novelty rather than adding it. Predictive Test Selection (Google TAP, Machalica et al. ISSTA 2018, Launchable) already covers the test-reuse claim. The agent edit-test loop observation is interesting but is a workload characterization, not a mechanism. Merge into Seed A or kill.

**KILL_RISK:**
1. Predictive Test Selection (Machalica et al., ISSTA 2018) — selects tests based on code changes; directly addresses test-reuse
2. Seed A — strictly more general; any result here also applies to arbitrary command caching

**SUBCLAIM_THAT_SURVIVES:** Agent edit-test loops have measurably higher cache-hit potential than human developer edit-test loops due to smaller, more localized edit deltas.

---

## SEED H: Safe Tool Capability Runtime

**VERDICT: YELLOW**

Dynamic least-privilege for agent tool calls based on execution trajectory is timely. The mechanism — infer a capability policy from the agent's task description + tool call history, enforce via syscall filtering — is concrete. However, the evaluation is challenging: you must show the policy doesn't break legitimate tool use *and* prevents realistic attacks, which requires an attack model that doesn't yet exist for coding agents. Capsicum and seccomp-bpf provide the enforcement layer; the novelty must live entirely in the policy derivation.

**KILL_RISK:**
1. Capsicum (USENIX Security 2010) — capability-based sandboxing; the enforcement mechanism is subsumed
2. ToolEmu (NeurIPS 2023 workshop) — simulates tool execution for safety evaluation; if extended to enforcement, overlap grows

**SUBCLAIM_THAT_SURVIVES:** A trajectory-conditioned policy generator that reduces the granted capability set by a measurable fraction compared to static policies without increasing legitimate task failure rate.

---

## SEED I: Multi-Agent Workspace Conflict Runtime

**VERDICT: YELLOW**

The problem is real — multiple agents editing the same codebase concurrently — but conflict resolution is extremely well-studied (OT, CRDTs, Git merge). The novelty must come from *semantic* validation: using test results and program analysis to verify merged state correctness. This is interesting, but the evaluation requires a benchmark of realistic concurrent agent edits that doesn't exist, and building that benchmark may be more work than the mechanism itself.

**KILL_RISK:**
1. Operational Transformation / CRDTs — 30+ years of conflict resolution theory and practice
2. Git merge + rerere — practical conflict resolution handling most syntactic cases

**SUBCLAIM_THAT_SURVIVES:** Test-validated semantic merge catches merge correctness failures that syntactic merge misses, with quantifiable precision/recall on concurrent agent-generated edits.

---

## SEED J: Agent Tool Scheduler under Contention

**VERDICT: RED**

Scheduling under contention is one of the most studied problems in systems. The agent-specific workload characteristics (many short-lived tool calls with dependencies, bursty resource usage) must be shown to be *fundamentally* different from existing workloads — web serving, batch processing, HPC task graphs — to justify a new scheduler. Without that evidence, this is "yet another scheduler," which is a death sentence at ASPLOS/SOSP. The 72h P0 must first establish that CFS + cgroups performs measurably poorly on agent workloads, which is unproven.

**KILL_RISK:**
1. Dominant Resource Fairness (Ghodsi et al., NSDI 2011) — general multi-resource fair scheduling; agent tool calls are a special case
2. Linux CFS + io_uring + cgroups — practical resource management that may be "good enough"

**SUBCLAIM_THAT_SURVIVES:** Agent tool call dependency DAGs have measurably different structural properties (depth, fan-out, resource heterogeneity) from existing workload DAGs, enabling scheduling improvements beyond generic DRF.

---

## SEED K: Agent Observability with Causal Replay

**VERDICT: YELLOW**

Causal profiling (Coz, SOSP'15) identifies bottlenecks by virtually speeding up components. Applied to agent execution, this could reveal whether tool call latency or LLM inference latency dominates, and which specific tool calls are on the critical path. The mechanism is concrete but overlaps with Seed D (replay infrastructure) and Seed E (attribution). To survive, it must position as "causal *optimization*" (what to speed up) rather than "causal *debugging*" (what went wrong), which D and E already cover.

**KILL_RISK:**
1. Coz (Curtsinger & Berger, SOSP 2015) — causal profiling framework; applying it to agent execution may be seen as a straightforward application, not a contribution
2. Seeds D + E — replay + attribution already cover the debugging angle; K needs a distinct optimization story

**SUBCLAIM_THAT_SURVIVES:** Causal profiling of agent execution reveals that tool call latency (not LLM inference latency) dominates end-to-end time for a measurable fraction of agent tasks, redirecting optimization effort away from the serving stack.

---

## REPLACEMENT IDEAS

### 1. SpecTool: Speculative Tool Pre-execution

**Mechanism:** While the LLM streams output tokens, a lightweight classifier predicts the likely next tool call from the partial token stream and dispatches it speculatively. If the prediction matches the final tool call, the result is ready with zero additional latency; if not, the speculative execution is aborted. Analogous to branch prediction in CPUs, but at the agent tool-call granularity.

**72h P0 experiment:** Collect 500+ agent execution traces from SWE-bench or open-source coding agents (SWE-agent, Aider, OpenHands). For each tool call, extract the LLM output token prefix at 25/50/75% generation completion. Train a simple classifier (tool type + argument prediction) on these prefixes. Measure: (a) prediction accuracy at each prefix fraction, (b) simulated latency savings assuming speculative execution starts at first confident prediction, (c) wasted compute from mispredictions. Target: >60% accuracy at 50% prefix → meaningful paper signal.

**Prior-art risk:** Speculative execution in CPUs and databases is a deep field, but speculative tool dispatch from *partial LLM output streams* is novel. Closest: SGLang's fork/join for speculative LLM *generation* (not tool execution). Risk: LOW.

**Candidate artifact:** SpecTool runtime (prefix classifier + speculative dispatcher + commit/abort protocol) integrated into an open-source agent framework, evaluated on SWE-bench.

### 2. Agent Phase-Aware Resource Shaping

**Mechanism:** Agent tasks exhibit distinct resource phases (reasoning: GPU-bound → code generation: GPU-bound → build: CPU/IO-bound → test: CPU-bound → iterate). A phase detector identifies transitions from tool call patterns in real time and reshapes resource allocation (memory limits, CPU shares, I/O priority, GPU memory reservation) at phase boundaries, improving utilization in multi-tenant agent infrastructure.

**72h P0 experiment:** Instrument 200+ SWE-bench agent runs with fine-grained resource utilization profiling (CPU, memory, GPU utilization, I/O bandwidth per 1-second windows). Correlate with tool call types to identify phase boundaries. Measure: (a) resource utilization variance across phases (target: >2x variance = headroom for shaping), (b) phase transition predictability from recent tool calls, (c) simulated utilization improvement from oracle phase-aware allocation vs. static allocation.

**Prior-art risk:** Phase-aware scheduling exists in HPC and data centers (Heracles, ISCA 2015; Paragon, ASPLOS 2013). But those detect phases from hardware counters; agent phases are defined by *semantic* tool call types (edit vs. build vs. test), making detection and policy different. Risk: MEDIUM.

**Candidate artifact:** Phase detector + resource shaper daemon, evaluated on multi-agent cluster simulation with real resource traces.

### 3. AgentFuzz: Execution-Graph-Guided Environmental Fault Injection

**Mechanism:** Systematically inject environmental faults (file permission errors, network timeouts, dependency version mismatches, disk-full, flaky test non-determinism) at tool call boundaries during agent execution, guided by the agent's tool call dependency graph to maximize disruption. Unlike generic chaos engineering, the fuzzer uses causal analysis to identify *maximally disruptive* injection points — the tool calls whose failure cascades farthest through the agent's plan.

**72h P0 experiment:** Instrument SWE-bench agent runs with fault injection hooks at tool call boundaries. Define 8-10 fault types. For each, inject at random tool calls and at graph-critical tool calls (identified by fan-out in the dependency graph). Measure: (a) agent task success rate under each fault type, (b) recovery behavior taxonomy (retry/abandon/workaround), (c) difference in disruption between random and graph-guided injection. Target: graph-guided injection causes >30% more task failures than random injection → the guidance mechanism adds value.

**Prior-art risk:** Chaos engineering (Netflix Chaos Monkey, LFI, FATE/DESTINI from OSDI'14). The distinction is agent-execution-graph-guided targeting, not random or exhaustive injection. ToolEmu (2023) simulates tools for safety evaluation but does not adversarially fuzz real environments. Must be clearly *not* "generic fuzzing" (which is on the killed list) — the graph guidance and agent-specific fault taxonomy are the differentiators. Risk: MEDIUM.

**Candidate artifact:** AgentFuzz framework + robustness benchmark + fault injection library, evaluated across multiple open-source agent frameworks (SWE-agent, OpenHands, Aider).

---

## TOP 2 RECOMMENDATIONS

### 1. Seed E: Failure Attribution for Coding Agents

This is the cleanest first paper in the portfolio. The claim is sharp ("automatically attribute agent task failures to a specific component in a defined taxonomy"), the mechanism is concrete (instrumented execution traces + divergence analysis against known-good runs), the evaluation is well-defined (inject faults, measure attribution accuracy), and the 72h P0 is achievable without heroic infrastructure work. It anchors the long-term agent-infra thesis: failure attribution is the foundation for reliability, and reliability is what separates demo agents from production agents. Every subsequent seed (A for caching, F for serving, H for safety) benefits from attribution as a diagnostic backbone. Natural home at ASPLOS or SOSP as a systems contribution with immediate practical value.

### 2. Seed F: Agent Infra x LLM Serving Interface

This is the highest-ceiling idea. The serving layer is the most expensive component in agent infrastructure, and current serving systems are completely blind to agent-level structure — they don't know that a request is speculative, that the agent just cancelled its plan, or that a request is blocking a user vs. running in background exploration. The interface contribution (agent events → serving decisions) is the kind of clean systems abstraction boundary that ASPLOS reviewers reward. The risk is higher than E (the serving landscape evolves monthly; SGLang could extend to agent signals), but the reward is a paper that *defines* a new interface standard. The 72h P0 is focused: implement agent-initiated cancellation in vLLM, measure wasted-compute reduction on SWE-bench agent traces where agents abandon in-flight inference.

---

## STRONGEST SELF-REJECTION

**Against Seed E (Failure Attribution):** The attribution mechanism risks reducing to a supervised classifier over a small, fixed failure taxonomy — an ML engineering contribution, not a systems one. ASPLOS/SOSP reviewers may argue that: (a) the instrumentation is straightforward eBPF/ptrace that doesn't advance systems state-of-the-art, (b) the taxonomy is ad hoc and will require constant updating as agent architectures evolve (tool-use patterns in 2025 will look nothing like 2027), and (c) the real contribution is the *labeled failure dataset*, not the mechanism — making this a benchmark paper wearing a systems paper's clothes, which the killed list explicitly prohibits. To survive, the paper must demonstrate that the attribution mechanism generalizes across agent frameworks and novel failure modes *without retraining the classifier*, and the 72h P0 as currently scoped may not be sufficient to show that.
