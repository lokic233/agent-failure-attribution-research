4 skills discovered
## SEED A
- SEED_ID: A
- VERDICT: YELLOW
- JUSTIFICATION: eBPF/syscall provenance for arbitrary commands is established by BuildFS and ReproZip; agent edit-test loops narrow the problem but still overlap Bazel-style hermetic caching. Strict invalidation for non-declared inputs, network, and env is hard; value hinges on low overhead and precise capture of agent-initiated effects. A 72h P0 can measure cache hit rate and invalidation correctness on real coding-agent traces. Without a crisp invalidation mechanism beyond prior build provenance, ASPLOS/SOSP durability is weak.
- KILL_RISK: BuildFS (OOPSLA 2020), ReproZip (OSDI 2014), Bazel remote cache (2015).
- SUBCLAIM_THAT_SURVIVES: Low-overhead syscall provenance that distinguishes agent-initiated file mutations from background noise for targeted invalidation.

## SEED B
- SEED_ID: B
- VERDICT: RED
- JUSTIFICATION: Provenance-guided tool-result reuse with filesystem replay is sandbox snapshot/rollback in disguise. The killed list explicitly flags “agent FS via internal sandbox snapshot/rollback” and “generic sandbox checkpoint/rollback”. Mechanism reduces to CRIU-style restore plus ReproZip capture; interface is incremental. No durable OS or infra contribution distinct from prior provenance-based replay.
- KILL_RISK: CRIU (2012), ReproZip (OSDI 2014).
- SUBCLAIM_THAT_SURVIVES: Idempotence classification for common dev tools enabling safe result reuse without full state restore.

## SEED C
- SEED_ID: C
- VERDICT: DOWNGRADE
- JUSTIFICATION: Dynamic provenance graphs over files/env/network/tool outputs are well studied (PASS, SPADE). Adding LLM prompts and model outputs as nodes is useful but the core construction is incremental. As a full seed it risks “yet another provenance system”. Narrow to online per-task subgraphs used for attribution or invalidation to make a mechanism paper.
- KILL_RISK: PASS (FAST 2006), SPADE (2012, unverified year).
- SUBCLAIM_THAT_SURVIVES: Online incremental provenance subgraph that links LLM prompts to concrete file/network effects within an agent session.

## SEED D
- SEED_ID: D
- VERDICT: RED
- JUSTIFICATION: Deterministic replay of prompts, model outputs, tool I/O, fs, env, and network recapitulates rr/ReproZip plus LLM nondeterminism. Killed list includes generic sandbox checkpoint/rollback. A durable contribution would require new OS mechanisms for network and model nondeterminism; 72h cannot demonstrate that. Scoped record/replay for debugging is useful but not ASPLOS/SOSP without mechanism novelty.
- KILL_RISK: rr (2013), ReproZip (OSDI 2014), DMTCP (2009).
- SUBCLAIM_THAT_SURVIVES: Record/replay of tool I/O given fixed model outputs for agent debugging.

## SEED E
- SEED_ID: E
- VERDICT: YELLOW
- JUSTIFICATION: Attributing failures to model vs tool vs flaky test vs env/dep/network builds on flaky-test literature and provenance. Agent loops provide clear edit boundaries for blame. Risk is heuristic classification without a crisp mechanism or interface. If grounded in provenance and repeatable test isolation, it can yield a solid systems paper with evaluation on real agent runs.
- KILL_RISK: DeFlaker (ICSE 2014), “Root cause of CI failures” (MSR 2018, unverified).
- SUBCLAIM_THAT_SURVIVES: Provenance-based blame that separates environment/determinism failures from model/tool errors in coding-agent edit-test cycles.

## SEED F
- SEED_ID: F
- VERDICT: GREEN
- JUSTIFICATION: Interface between agent runtime and LLM serving is underexplored. Agent events (tool start/end, plan shift, error) can drive cancellation, priority, routing, batching, and speculative budget without KV pinning. Mechanism is clear: event schema + serving hooks; evaluation on latency, cost, and task success. Prior serving systems (Orca, vLLM) lack agent semantics. Hardware angle: heterogeneous accelerators and multi-model routing benefit from agent hints.
- KILL_RISK: Orca (OSDI 2022), vLLM (SOSP 2023) – neither ingest agent-level events.
- SUBCLAIM_THAT_SURVIVES: Prompt cancellation on tool observation to reduce wasted decode.

## SEED G
- SEED_ID: G
- VERDICT: YELLOW
- JUSTIFICATION: Test/dep/cache reuse for repeated edit-test loops mirrors Bazel and Ekstazi. Agent awareness may improve invalidation for undeclared dependencies via provenance, but core is incremental over build/test caching literature. Needs a crisp invalidation mechanism and demonstration of significant hit-rate lift on agent traces to be durable.
- KILL_RISK: Bazel (2015), Ekstazi (ICSE 2015).
- SUBCLAIM_THAT_SURVIVES: Provenance-driven test selection tuned to small, frequent agent edits.

## SEED H
- SEED_ID: H
- VERDICT: YELLOW
- JUSTIFICATION: Dynamic least-privilege for shell/browser/file/net tools is useful; mechanisms (seccomp, eBPF, gVisor) exist. Novelty is policy synthesis from agent trajectory and task context. Risk is policy complexity, bypass, and overlap with sandbox literature. Downgrade to capability narrowing for shell tools only with trajectory-conditioned profiles to make mechanism concrete.
- KILL_RISK: gVisor (2018), Systrace (2003).
- SUBCLAIM_THAT_SURVIVES: Trajectory-conditioned seccomp profiles that tighten after tool classification.

## SEED I
- SEED_ID: I
- VERDICT: YELLOW
- JUSTIFICATION: Detecting and merging concurrent agent edits echoes CRDT/OT and Git merge. Provenance plus semantic/test validation adds infra flavor but may be application logic. Hard to show a new mechanism beyond merge drivers. Durability requires a runtime with conflict signals and automated validation; otherwise it's workflow.
- KILL_RISK: CRDT (2011), Git (2005).
- SUBCLAIM_THAT_SURVIVES: Provenance-indexed conflict detection that flags overlapping file/network effects between agents.

## SEED J
- SEED_ID: J
- VERDICT: DOWNGRADE
- JUSTIFICATION: Scheduling many agent tool calls under CPU/FS/mem/net contention is classic cluster scheduling. Agent-specific QoS (interactive edit steps vs batch) is a policy tweak. Without new mechanism, it’s incremental. Narrow to co-scheduling LLM serving and tools on heterogeneous hardware with backpressure to make it infra.
- KILL_RISK: Mesos (NSDI 2011), Borg (2015).
- SUBCLAIM_THAT_SURVIVES: Contention-aware admission for agent tools that prioritizes latency-sensitive edit steps.

## SEED K
- SEED_ID: K
- VERDICT: RED
- JUSTIFICATION: Causal instrumentation + replay/attribution overlaps D and C. Observability alone is dashboard unless a new replay mechanism is introduced. Killed list discourages generic replay; distributed tracing (Dapper, OpenTelemetry) covers causality. Without a crisp mechanism beyond tracing, not durable for ASPLOS/SOSP.
- KILL_RISK: Dapper (SOSP 2010), OpenTelemetry (2019).
- SUBCLAIM_THAT_SURVIVES: Causal links from model token spans to tool syscalls for debugging.

## REPLACEMENT IDEAS
- **Agent-Aware Speculative Execution Controller**
  - Mechanism: Use agent plan uncertainty and tool feedback to allocate and cancel speculative decode budgets across branches and models.
  - 72h P0: Wrap vLLM with an agent event listener; fork two continuations on plan branches, cancel losers on tool observation; measure wasted tokens and latency on coding tasks.
  - Prior-art risk: Speculative decoding (2023) and Orca scheduling (2022); agent-driven budget control is less explored.
  - Candidate artifact: Controller daemon + trace dataset of agent branch/cancel events.

- **Tool Idempotence Oracle via Lightweight Provenance**
  - Mechanism: Infer idempotence and side-effect classes of shell/tool commands from syscall and FS provenance to enable safe retries without full replay.
  - 72h P0: Run coding-agent traces, extract syscall patterns, train/heuristically classify idempotent vs destructive commands; measure safe-retry rate and false positives on replay.
  - Prior-art risk: ReproZip provenance (2014); idempotence inference for arbitrary tools is niche.
  - Candidate artifact: Oracle library + labeled command dataset.

- **Heterogeneous Accelerator-Aware Tool Placement for Agent Workflows**
  - Mechanism: Co-schedule agent tool subprocesses (compilation, tests, browser) with LLM serving across H100/H200, TPU v6, AMD MI300/MI350, MTIA using predicted benefit and contention signals.
  - 72h P0: Profile tool resource use and LLM latency under colocation; implement simple placer that moves batch tools off critical path; report end-to-end task time and GPU util.
  - Prior-art risk: Cluster schedulers (Mesos 2011, Borg 2015); agent-tool/LLM co-scheduling is underexplored.
  - Candidate artifact: Placer prototype + profiling traces.

## TOP 2 RECOMMENDATIONS
- **SEED F: Agent Infra x LLM Serving Interface** – Clean mechanism (event schema + serving hooks), clear interface, measurable evaluation (latency, cost, success). Avoids killed KV topics, leverages researcher’s serving and accelerator experience, and generalizes across agents and models. 72h can demonstrate cancellation and priority on real coding tasks.
- **REPLACEMENT: Agent-Aware Speculative Execution Controller** – Builds on F but focuses on speculative budget as a first-class resource. Mechanism ties agent uncertainty to serving decisions; hardware heterogeneity matters for cost/latency tradeoffs. 72h can show token savings and latency wins with minimal infra.

## STRONGEST SELF-REJECTION
The best argument against **Agent Infra x LLM Serving Interface** is that tight coupling between agent runtime and serving creates fragility and limited generality: agent signals are noisy, task-specific, and may degrade overall throughput when applied naïvely across diverse workloads. Modern serving systems already handle cancellation, priority, and preemption via timeouts and QoS classes; agent hints risk adding complexity without consistent gains and may introduce security/composability hazards (e.g., agents influencing scheduling of other tenants). Evaluation may show marginal improvements over simple heuristics, and the interface could ossify around today’s agent frameworks, reducing durability. If the mechanism cannot prove robust, cross-workload wins under contention, it collapses to a policy paper with weak infra novelty.
## SEED A
- SEED_ID: A
- VERDICT: YELLOW
- JUSTIFICATION: eBPF/syscall provenance for arbitrary commands is established by BuildFS and ReproZip; agent edit-test loops narrow the problem but still overlap Bazel-style hermetic caching. Strict invalidation for non-declared inputs, network, and env is hard; value hinges on low overhead and precise capture of agent-initiated effects. A 72h P0 can measure cache hit rate and invalidation correctness on real coding-agent traces. Without a crisp invalidation mechanism beyond prior build provenance, ASPLOS/SOSP durability is weak.
- KILL_RISK: BuildFS (OOPSLA 2020), ReproZip (OSDI 2014), Bazel remote cache (2015).
- SUBCLAIM_THAT_SURVIVES: Low-overhead syscall provenance that distinguishes agent-initiated file mutations from background noise for targeted invalidation.

## SEED B
- SEED_ID: B
- VERDICT: RED
- JUSTIFICATION: Provenance-guided tool-result reuse with filesystem replay is sandbox snapshot/rollback in disguise. The killed list explicitly flags “agent FS via internal sandbox snapshot/rollback” and “generic sandbox checkpoint/rollback”. Mechanism reduces to CRIU-style restore plus ReproZip capture; interface is incremental. No durable OS or infra contribution distinct from prior provenance-based replay.
- KILL_RISK: CRIU (2012), ReproZip (OSDI 2014).
- SUBCLAIM_THAT_SURVIVES: Idempotence classification for common dev tools enabling safe result reuse without full state restore.

## SEED C
- SEED_ID: C
- VERDICT: DOWNGRADE
- JUSTIFICATION: Dynamic provenance graphs over files/env/network/tool outputs are well studied (PASS, SPADE). Adding LLM prompts and model outputs as nodes is useful but the core construction is incremental. As a full seed it risks “yet another provenance system”. Narrow to online per-task subgraphs used for attribution or invalidation to make a mechanism paper.
- KILL_RISK: PASS (FAST 2006), SPADE (2012, unverified year).
- SUBCLAIM_THAT_SURVIVES: Online incremental provenance subgraph that links LLM prompts to concrete file/network effects within an agent session.

## SEED D
- SEED_ID: D
- VERDICT: RED
- JUSTIFICATION: Deterministic replay of prompts, model outputs, tool I/O, fs, env, and network recapitulates rr/ReproZip plus LLM nondeterminism. Killed list includes generic sandbox checkpoint/rollback. A durable contribution would require new OS mechanisms for network and model nondeterminism; 72h cannot demonstrate that. Scoped record/replay for debugging is useful but not ASPLOS/SOSP without mechanism novelty.
- KILL_RISK: rr (2013), ReproZip (OSDI 2014), DMTCP (2009).
- SUBCLAIM_THAT_SURVIVES: Record/replay of tool I/O given fixed model outputs for agent debugging.

## SEED E
- SEED_ID: E
- VERDICT: YELLOW
- JUSTIFICATION: Attributing failures to model vs tool vs flaky test vs env/dep/network builds on flaky-test literature and provenance. Agent loops provide clear edit boundaries for blame. Risk is heuristic classification without a crisp mechanism or interface. If grounded in provenance and repeatable test isolation, it can yield a solid systems paper with evaluation on real agent runs.
- KILL_RISK: DeFlaker (ICSE 2014), “Root cause of CI failures” (MSR 2018, unverified).
- SUBCLAIM_THAT_SURVIVES: Provenance-based blame that separates environment/determinism failures from model/tool errors in coding-agent edit-test cycles.

## SEED F
- SEED_ID: F
- VERDICT: GREEN
- JUSTIFICATION: Interface between agent runtime and LLM serving is underexplored. Agent events (tool start/end, plan shift, error) can drive cancellation, priority, routing, batching, and speculative budget without KV pinning. Mechanism is clear: event schema + serving hooks; evaluation on latency, cost, and task success. Prior serving systems (Orca, vLLM) lack agent semantics. Hardware angle: heterogeneous accelerators and multi-model routing benefit from agent hints.
- KILL_RISK: Orca (OSDI 2022), vLLM (SOSP 2023) – neither ingest agent-level events.
- SUBCLAIM_THAT_SURVIVES: Prompt cancellation on tool observation to reduce wasted decode.

## SEED G
- SEED_ID: G
- VERDICT: YELLOW
- JUSTIFICATION: Test/dep/cache reuse for repeated edit-test loops mirrors Bazel and Ekstazi. Agent awareness may improve invalidation for undeclared dependencies via provenance, but core is incremental over build/test caching literature. Needs a crisp invalidation mechanism and demonstration of significant hit-rate lift on agent traces to be durable.
- KILL_RISK: Bazel (2015), Ekstazi (ICSE 2015).
- SUBCLAIM_THAT_SURVIVES: Provenance-driven test selection tuned to small, frequent agent edits.

## SEED H
- SEED_ID: H
- VERDICT: YELLOW
- JUSTIFICATION: Dynamic least-privilege for shell/browser/file/net tools is useful; mechanisms (seccomp, eBPF, gVisor) exist. Novelty is policy synthesis from agent trajectory and task context. Risk is policy complexity, bypass, and overlap with sandbox literature. Downgrade to capability narrowing for shell tools only with trajectory-conditioned profiles to make mechanism concrete.
- KILL_RISK: gVisor (2018), Systrace (2003).
- SUBCLAIM_THAT_SURVIVES: Trajectory-conditioned seccomp profiles that tighten after tool classification.

## SEED I
- SEED_ID: I
- VERDICT: YELLOW
- JUSTIFICATION: Detecting and merging concurrent agent edits echoes CRDT/OT and Git merge. Provenance plus semantic/test validation adds infra flavor but may be application logic. Hard to show a new mechanism beyond merge drivers. Durability requires a runtime with conflict signals and automated validation; otherwise it's workflow.
- KILL_RISK: CRDT (2011), Git (2005).
- SUBCLAIM_THAT_SURVIVES: Provenance-indexed conflict detection that flags overlapping file/network effects between agents.

## SEED J
- SEED_ID: J
- VERDICT: DOWNGRADE
- JUSTIFICATION: Scheduling many agent tool calls under CPU/FS/mem/net contention is classic cluster scheduling. Agent-specific QoS (interactive edit steps vs batch) is a policy tweak. Without new mechanism, it’s incremental. Narrow to co-scheduling LLM serving and tools on heterogeneous hardware with backpressure to make it infra.
- KILL_RISK: Mesos (NSDI 2011), Borg (2015).
- SUBCLAIM_THAT_SURVIVES: Contention-aware admission for agent tools that prioritizes latency-sensitive edit steps.

## SEED K
- SEED_ID: K
- VERDICT: RED
- JUSTIFICATION: Causal instrumentation + replay/attribution overlaps D and C. Observability alone is dashboard unless a new replay mechanism is introduced. Killed list discourages generic replay; distributed tracing (Dapper, OpenTelemetry) covers causality. Without a crisp mechanism beyond tracing, not durable for ASPLOS/SOSP.
- KILL_RISK: Dapper (SOSP 2010), OpenTelemetry (2019).
- SUBCLAIM_THAT_SURVIVES: Causal links from model token spans to tool syscalls for debugging.

## REPLACEMENT IDEAS
- **Agent-Aware Speculative Execution Controller**
  - Mechanism: Use agent plan uncertainty and tool feedback to allocate and cancel speculative decode budgets across branches and models.
  - 72h P0: Wrap vLLM with an agent event listener; fork two continuations on plan branches, cancel losers on tool observation; measure wasted tokens and latency on coding tasks.
  - Prior-art risk: Speculative decoding (2023) and Orca scheduling (2022); agent-driven budget control is less explored.
  - Candidate artifact: Controller daemon + trace dataset of agent branch/cancel events.

- **Tool Idempotence Oracle via Lightweight Provenance**
  - Mechanism: Infer idempotence and side-effect classes of shell/tool commands from syscall and FS provenance to enable safe retries without full replay.
  - 72h P0: Run coding-agent traces, extract syscall patterns, train/heuristically classify idempotent vs destructive commands; measure safe-retry rate and false positives on replay.
  - Prior-art risk: ReproZip provenance (2014); idempotence inference for arbitrary tools is niche.
  - Candidate artifact: Oracle library + labeled command dataset.

- **Heterogeneous Accelerator-Aware Tool Placement for Agent Workflows**
  - Mechanism: Co-schedule agent tool subprocesses (compilation, tests, browser) with LLM serving across H100/H200, TPU v6, AMD MI300/MI350, MTIA using predicted benefit and contention signals.
  - 72h P0: Profile tool resource use and LLM latency under colocation; implement simple placer that moves batch tools off critical path; report end-to-end task time and GPU util.
  - Prior-art risk: Cluster schedulers (Mesos 2011, Borg 2015); agent-tool/LLM co-scheduling is underexplored.
  - Candidate artifact: Placer prototype + profiling traces.

## TOP 2 RECOMMENDATIONS
- **SEED F: Agent Infra x LLM Serving Interface** – Clean mechanism (event schema + serving hooks), clear interface, measurable evaluation (latency, cost, success). Avoids killed KV topics, leverages researcher’s serving and accelerator experience, and generalizes across agents and models. 72h can demonstrate cancellation and priority on real coding tasks.
- **REPLACEMENT: Agent-Aware Speculative Execution Controller** – Builds on F but focuses on speculative budget as a first-class resource. Mechanism ties agent uncertainty to serving decisions; hardware heterogeneity matters for cost/latency tradeoffs. 72h can show token savings and latency wins with minimal infra.

## STRONGEST SELF-REJECTION
The best argument against **Agent Infra x LLM Serving Interface** is that tight coupling between agent runtime and serving creates fragility and limited generality: agent signals are noisy, task-specific, and may degrade overall throughput when applied naïvely across diverse workloads. Modern serving systems already handle cancellation, priority, and preemption via timeouts and QoS classes; agent hints risk adding complexity without consistent gains and may introduce security/composability hazards (e.g., agents influencing scheduling of other tenants). Evaluation may show marginal improvements over simple heuristics, and the interface could ossify around today’s agent frameworks, reducing durability. If the mechanism cannot prove robust, cross-workload wins under contention, it collapses to a policy paper with weak infra novelty.
