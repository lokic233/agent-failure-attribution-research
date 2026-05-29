## SEED A

- SEED_ID: A
- VERDICT: GREEN
- JUSTIFICATION: Durable artifact potential is high if framed as “agent edit-test loop cache for arbitrary shell commands with observed provenance,” not as another build cache. The compounding asset is a reusable tracer + invalidation engine that coding-agent systems can embed across repos and CI.
- KILL_RISK: Bazel remote cache/Skyframe 2015; BuildXL file-access tracking 2018; Nix 2003.
- SUBCLAIM_THAT_SURVIVES: eBPF/syscall-observed provenance can safely reuse a meaningful fraction of repeated agent shell commands that existing declared-dependency build caches miss.

## SEED B

- SEED_ID: B
- VERDICT: YELLOW
- JUSTIFICATION: Strong artifact shape, but it risks collapsing into “generic command memoization with provenance,” which has deep prior art. It survives if scoped to LLM-agent tool calls: partial reuse, unsafe-output detection, and policy around network/file/env dependencies.
- KILL_RISK: ReproZip 2016; CDE 2011; noWorkflow 2017; Bazel/Nix-style reproducibility.
- SUBCLAIM_THAT_SURVIVES: Agent tool-call reuse needs a provenance contract over files, env, network, and prior tool outputs that current agent frameworks do not expose.

## SEED C

- SEED_ID: C
- VERDICT: GREEN
- JUSTIFICATION: This is the best “substrate” seed: a durable open schema/runtime for agent tool provenance can support caching, replay, attribution, scheduling, and permissions. It is less likely to die as a paper because the artifact can become the agent-infra equivalent of traces/spans plus dependency edges.
- KILL_RISK: OpenTelemetry 2019; W3C PROV 2013; ReproZip 2016; LangSmith/LangGraph public tracing 2023-2024.
- SUBCLAIM_THAT_SURVIVES: Agent systems need dynamic dependency graphs that connect LLM decisions, tool calls, files, env, network, and generated artifacts at finer granularity than ordinary observability traces.

## SEED D

- SEED_ID: D
- VERDICT: GREEN
- JUSTIFICATION: Deterministic replay is a durable debugging artifact if it records model outputs, tool I/O, filesystem deltas, env, and network responses without requiring confidential workloads. The paper risk is high, but the library/runtime value is obvious for coding-agent developers.
- KILL_RISK: rr 2017; ReproZip 2016; CDE 2011; LangSmith/OpenTelemetry tracing 2023.
- SUBCLAIM_THAT_SURVIVES: For coding agents, replaying model outputs plus tool-boundary effects is enough to reproduce many failures without full VM-level deterministic execution.

## SEED E

- SEED_ID: E
- VERDICT: YELLOW
- JUSTIFICATION: The need is real, but “failure attribution” can become a taxonomy paper unless backed by replay/provenance instrumentation. It becomes durable if shipped as an attribution engine over standardized traces, not as a benchmark or dashboard.
- KILL_RISK: Sentry/Rollbar-style error grouping; flaky-test detection systems such as DeFlaker 2018; delta debugging/Zeller 1999.
- SUBCLAIM_THAT_SURVIVES: Agent failures can be classified more accurately by replaying adjacent tool/test/env states than by inspecting final logs or model transcripts alone.

## SEED F

- SEED_ID: F
- VERDICT: YELLOW
- JUSTIFICATION: The idea is strategically good, but easy to get swallowed by serving-systems prior art unless the mechanism is explicitly agent-event driven: cancellation, priority, speculative budget, and streaming feedback. Artifact potential exists as an “agent-serving control plane API,” not as another batching scheduler.
- KILL_RISK: Orca 2022; vLLM/PagedAttention 2023; Sarathi-Serve 2024; speculative decoding systems 2023-2024.
- SUBCLAIM_THAT_SURVIVES: Agent runtimes expose future-value signals, cancellation likelihood, and dependency structure that LLM serving stacks currently ignore.

## SEED G

- SEED_ID: G
- VERDICT: DOWNGRADE
- JUSTIFICATION: This is likely a narrower version of A with higher collision against existing CI/test caches. It should be folded into A unless it has a new agent-specific mechanism beyond repeated edit-test loop reuse.
- KILL_RISK: Bazel test caching 2015; Gradle build cache 2017; Buck/Pants remote execution; flaky-test rerun tools.
- SUBCLAIM_THAT_SURVIVES: Agent-driven edit-test loops have repetition patterns that can be exploited even when developers do not run a declared build graph.

## SEED H

- SEED_ID: H
- VERDICT: GREEN
- JUSTIFICATION: This has strong community/artifact potential because every agent framework needs safer tool permissions. The winning artifact would be a dynamic policy runtime that derives least privilege from trajectory/provenance, not a static sandbox wrapper.
- KILL_RISK: seccomp/AppArmor; Capsicum 2010; gVisor 2018; OpenAI/Anthropic tool sandboxing docs 2023-2024.
- SUBCLAIM_THAT_SURVIVES: Agent tool permissions should be narrowed at runtime based on the current task state, observed dependencies, and planned tool call, rather than granted per session.

## SEED I

- SEED_ID: I
- VERDICT: YELLOW
- JUSTIFICATION: Multi-agent workspace conflict handling is plausible and timely, but semantic merge has a long failure history. It survives if positioned as provenance-guided conflict detection plus test-backed merge arbitration, not automatic general code merging.
- KILL_RISK: Git merge/semantic merge tools; Darcs/Pijul patch theory; IntelliMerge 2019; CRDT collaborative editing systems.
- SUBCLAIM_THAT_SURVIVES: Provenance over agent edits can identify independent file/test regions and reduce unnecessary serialization among concurrent coding agents.

## SEED J

- SEED_ID: J
- VERDICT: YELLOW
- JUSTIFICATION: Scheduling many agent tool calls under contention is real infra, but it risks becoming ordinary cluster scheduling. It needs an agent-specific signal: dependency DAGs, expected value of tool calls, cancellation probability, and partial-result utility.
- KILL_RISK: Borg 2015; Kubernetes 2014; Sparrow 2013; Ray 2018.
- SUBCLAIM_THAT_SURVIVES: Agent tool-call schedulers can outperform FIFO/resource-only schedulers by using trajectory-level dependency and cancellation signals.

## SEED K

- SEED_ID: K
- VERDICT: GREEN
- JUSTIFICATION: This is one of the strongest artifact candidates if it combines causal tracing with replay hooks and attribution. Avoid “observability dashboard”; ship an OpenTelemetry-compatible causal replay format and runtime probes for agent systems.
- KILL_RISK: OpenTelemetry 2019; Dapper 2010; Jaeger 2017; LangSmith 2023.
- SUBCLAIM_THAT_SURVIVES: Agent traces need causal edges across LLM messages, tool calls, file mutations, tests, and external responses, not only chronological spans.

## REPLACEMENT IDEAS

1. **Agent Trace Interchange Format**
   - Mechanism: Open schema for agent executions with causal edges among prompts, model outputs, tool calls, files, tests, env, network, and user interventions.
   - 72h P0 experiment: Instrument one open coding-agent loop on SWE-bench Lite tasks and export traces that support replay of at least shell/file/model boundaries.
   - Prior-art risk: OpenTelemetry 2019; W3C PROV 2013; LangSmith 2023.
   - Candidate artifact: `agenttrace` spec + Python/TypeScript SDK + trace viewer adapters.

2. **Agent Run Delta Minimizer**
   - Mechanism: Given a failed agent trajectory, automatically minimize the transcript/tool/file history to the smallest causal slice that reproduces the failure.
   - 72h P0 experiment: Record 20 failed open-source coding-agent runs, then delta-debug tool events and file snapshots to isolate minimal reproducing traces.
   - Prior-art risk: Delta debugging/Zeller 1999; C-Reduce 2012; rr/Pernosco-style debugging.
   - Candidate artifact: `agent-reduce`, a failure-minimization CLI for agent traces.

3. **Tool-Use Contract Tests for Agents**
   - Mechanism: Generate executable contracts for tool calls: allowed files, expected side effects, network domains, idempotence, and cleanup obligations.
   - 72h P0 experiment: Wrap shell/file tools in an open agent runner and detect contract violations on coding tasks from SWE-bench Lite.
   - Prior-art risk: property-based testing QuickCheck 2000; sandbox policy systems; OpenAI/Anthropic tool-use evals.
   - Candidate artifact: contract DSL + enforcement wrapper for agent tools.

4. **Agent Partial-Progress Checkpoint Protocol**
   - Mechanism: Standardize resumable agent state at semantic milestones: issue understanding, patch hypothesis, applied diff, test evidence, failure state.
   - 72h P0 experiment: Run interrupted coding-agent tasks and measure whether another model/agent can resume from structured checkpoints better than from raw transcript.
   - Prior-art risk: workflow engines like Temporal 2019; LangGraph checkpointing 2024.
   - Candidate artifact: checkpoint schema + adapters for coding agents.

5. **Causal Flake Triage for Agent Loops**
   - Mechanism: Use repeated replay plus provenance to distinguish model mistake, flaky test, dependency drift, and environment/network failure.
   - 72h P0 experiment: Inject controlled flaky tests/network failures into open repos and evaluate attribution accuracy against log-only baselines.
   - Prior-art risk: DeFlaker 2018; flaky-test detection literature; Sentry-style grouping.
   - Candidate artifact: `agent-flake-triage` library over agent traces.

## TOP 2 RECOMMENDATIONS

1. **SEED C + SEED K merged: Agent Causal Provenance Runtime**
   - Push hardest because it is the substrate for replay, caching, permissions, scheduling, and attribution. The durable artifact is an OpenTelemetry-compatible agent trace/provenance SDK, not a one-off system paper.

2. **SEED H: Safe Tool Capability Runtime**
   - Push because tool permissioning is a clear, painful, growing need for public coding-agent ecosystems. The artifact can become a default wrapper around shell/file/browser/network tools, with dynamic least privilege derived from agent trajectory.

## STRONGEST SELF-REJECTION

The best argument against the top recommendation is that OpenTelemetry plus LangSmith/LangGraph may already own the developer mindshare, leaving “agent causal provenance” as an incremental schema extension rather than a new infrastructure artifact. To beat that, the P0 must show a concrete capability existing traces cannot do: deterministic replay, safe reuse, or failure attribution from the same causal trace.
