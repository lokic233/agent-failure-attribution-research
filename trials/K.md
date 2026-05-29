# Trial K: Agent Observability with Causal Replay

_proponent=metacode hostile=claude time=2026-05-29T08:44:11.932076Z_

4 skills discovered
4 skills discovered
## 1. The Sharp Claim (one sentence)
Agent coding failures can be deterministically reproduced and causally attributed to model decisions, tool behavior, or environment by recording a unified provenance graph of LLM I/O, tool syscalls, and FS/network effects and replaying the trajectory with controlled nondeterminism.

## 2. Mechanism (specific, implementable)
- **Unified capture**: Interpose at three layers: (a) LLM API shim records prompts, completions, temperature/top-p, tool schemas, and tool-call JSON; (b) syscall tracer (eBPF or `strace`/`ptrace`) records file, process, and network events for the agent process tree with path+fd resolution and content hashes; (c) lightweight FS snapshots (overlayfs diff or copy-on-write) at tool boundaries. All events are stamped with a monotonic logical clock and linked by causality edges (prompt→tool-call→syscall→file-write→test-result).
- **Provenance graph**: Build a DAG where nodes are LLM turns, tool invocations, and system resources (files, env vars, sockets). Edges encode data-flow (read/write), control (spawn), and semantic (test outcome depends on file X). Store as JSONL + content-addressed blobs.
- **Deterministic replay**: Re-execute the recorded trajectory in a container with the same base image. LLM calls are mocked by replaying recorded completions in order; if a deviation is requested (counterfactual), allow substituting a new completion while keeping downstream tool replay deterministic. Tool syscalls are replayed by restoring FS state from snapshots and feeding recorded read buffers; network calls are served from recorded responses or explicitly marked as external and sandboxed.
- **Attribution analysis**: On a failing run (e.g., test failure), replay while holding subsets constant: (1) replay with identical LLM outputs but fresh env to detect env flakiness; (2) replay with identical tool I/O but alternative LLM decoding to detect model errors; (3) bisect the provenance graph to find the minimal prefix after which failure becomes inevitable. Emit a structured report: failure class ∈ {model, tool, flaky_test, env_dep, network} with evidence (span IDs, file diffs, syscall diffs).
- **Integration point**: Wrap an existing coding agent (e.g., SWE-agent/OpenHands) via a runner that launches the agent under the tracer and injects the LLM shim. No changes to the agent core.

## 3. Public Prior Art (>=4 entries; cite title, URL or repo, year, exact mechanism overlap, surviving delta)
1. **LangSmith** — Tracing and evaluation for LLM apps.  
   URL: https://github.com/langchain-ai/langsmith-sdk  
   Year: 2023  
   Mechanism overlap: Captures LLM prompts/completions, tool calls, and run trees for agents; provides dashboards and datasets for debugging.  
   Surviving delta: No system-level provenance (syscalls, FS, network), no deterministic replay of tool executions, no causal attribution across model vs environment; focused on LLM spans not OS-level causality.

2. **Langfuse** — Open-source LLM observability.  
   URL: https://github.com/langfuse/langfuse  
   Year: 2023  
   Mechanism overlap: Records traces, prompts, tool observations, scores, and user feedback for agent workflows.  
   Surviving delta: Lacks syscall/FS/network provenance and replay; cannot reproduce file-system effects or attribute failures to env/tool vs model; no replay engine.

3. **Arize Phoenix** — AI observability and tracing.  
   URL: https://github.com/Arize-ai/phoenix  
   Year: 2023  
   Mechanism overlap: OpenTelemetry-compatible tracing for LLM and tool spans; evaluation and drift analysis.  
   Surviving delta: No deterministic replay, no provenance graph linking LLM decisions to concrete FS/network mutations, no controlled counterfactual replay for attribution.

4. **rr (Mozilla)** — Record and replay debugger.  
   URL: https://github.com/rr-debugger/rr  
   Paper: https://www.usenix.org/conference/atc17/technical-sessions/presentation/ocallahan  
   Year: 2017 (USENIX ATC)  
   Mechanism overlap: Deterministic record-and-replay via syscall interception and scheduling control; enables reproducing failures and reverse execution.  
   Surviving delta: Process-level, language-agnostic replay without agent semantics; does not model LLM nondeterminism, tool schemas, or attribute failures to model vs tool vs env in coding-agent loops; no provenance graph at the agent abstraction.

5. **ReproZip** — Computational reproducibility via provenance capture.  
   URL: https://github.com/VIDA-NYU/reprozip  
   Year: 2016 (SIGMOD)  
   Mechanism overlap: Traces system calls to capture files, env, and command-line for later reproduction; packs dependencies for replay.  
   Surviving delta: Targets batch scientific workflows, not interactive agent loops with LLM decisions; no integration with LLM I/O, no causal attribution across model/tool boundaries, no support for mocking LLM calls during replay.

6. **OpenTelemetry GenAI Semantic Conventions** — Standards for LLM and tool telemetry.  
   URL: https://github.com/open-telemetry/semantic-conventions  
   Year: 2024  
   Mechanism overlap: Defines span attributes for prompts, completions, tool calls, and agent frameworks to enable interoperable observability.  
   Surviving delta: Specification only; no implementation of provenance capture, deterministic replay, or failure attribution; no syscall/FS/network causality.

7. **Coz: Finding Code That Counts with Causal Profiling**  
   URL: https://arxiv.org/abs/1608.03676  
   Year: 2015 (SOSP)  
   Mechanism overlap: Causal analysis via controlled perturbation to attribute performance to code regions.  
   Surviving delta: Performance profiling for native code; not for agent workflows, tool I/O, or correctness attribution across model/tool/env; no replay of LLM-driven executions.

## 4. Workload Signal (does the workload exist publicly? if no public traces, say "no public traces")
Public coding-agent workloads exist but lack full causal traces. **SWE-bench** (https://github.com/princeton-nlp/SWE-bench, 2023) provides GitHub issues with test suites and reference patches; **SWE-agent** (https://github.com/SWE-agent/SWE-agent, 2024) and **OpenHands/OpenDevin** publish code and example trajectories but do not release exhaustive syscall/FS/network provenance or reproducible replay bundles. AgentBench and GAIA provide tasks and scores, not system-level traces. There are **no public traces** that include synchronized LLM I/O, tool syscalls, FS snapshots, and network captures for coding agents. Building the corpus is part of the work.

## 5. 72h P0 Experiment (what to build, what to measure, what counts as a positive signal)
**Build (≤72h):**  
- Fork SWE-agent or a minimal coding-agent loop (Python) that uses bash/file-edit tools and runs pytest on SWE-bench Lite (23 instances).  
- Implement LLM shim that logs prompts/completions to JSONL and can replay them.  
- Attach `strace -f -yy -s 4096` (or eBPF `bpftrace` script) to capture open/read/write/rename/unlink/exec/connect with paths and content hashes (store small file deltas).  
- Take FS snapshots before/after each tool call using `rsync`/`tar` of the workspace (or overlayfs diff).  
- Build a replay runner: restore base container, replay LLM outputs from log, restore FS snapshots before each tool, verify syscall sequence and file hashes match; for network, stub with recorded responses or mark as external.  
- Implement minimal attribution: run two replays per failing instance: (A) same LLM log + fresh FS (re-clone repo) to detect env sensitivity; (B) same FS/tool replay but perturb LLM temperature (or substitute a fixed alternate completion) to see if failure persists.  
- Produce a JSON report with failure class hypothesis.

**Measure:**  
- Reproduction rate: % of trajectories where replay reaches the same terminal outcome (test pass/fail) as original.  
- Attribution accuracy: manual audit of 10 failures, compare hypothesis (model/tool/env/flaky) vs human label.  
- Overhead: wall-clock slowdown during capture, storage size per trajectory (MB).  
- Coverage: % of tool calls with complete syscall+FS capture.

**Positive signal:**  
- ≥ 80% reproduction rate on 10 sampled SWE-bench Lite failures with ≤ 3× slowdown and ≤ 500 MB per trajectory.  
- Attribution matches human label on ≥ 7/10 audited cases, with at least one clear separation between model error (failure persists with fresh env but changes with LLM perturbation) and env/tool error (failure disappears with fresh env or identical with LLM perturbation).  
- Demonstration of a counterfactual replay (swap one LLM completion) that flips outcome while keeping tool replay deterministic.

## 6. Strongest Hostile Attack (the most damaging mechanism-overlap or 'not a paper' attack)
This is **tracing + rr + LangSmith** repackaged. Observability for LLM agents is already a crowded product space (LangSmith, Langfuse, Phoenix, W&B Weave, Helicone, AgentOps) and rr/ReproZip already provide deterministic replay and provenance. The “causal graph” adds no new systems mechanism—just join LLM spans with strace logs. No public workload with full provenance exists, so evaluation will be anecdotal on a handful of SWE-bench runs. Reviewers will view it as an engineering report or benchmark paper: it measures nothing fundamental about agent infrastructure, offers no new scheduling, caching, or serving insights, and the “attribution” is post-hoc labeling without formal guarantees. Venues like ASPLOS/SOSP/MLSys expect novel mechanisms or rigorous systems contributions, not dashboards or replay glue. The idea dies as “not a systems paper” and “insufficient novelty vs rr + OpenTelemetry”.

## 7. Proponent Rebuttal (specific, no hand-waving)
- **Agent-specific causality**: Unlike rr, we define causality at the agent abstraction: edges from LLM tool-call intents to concrete file mutations and test outcomes, with schemas for function-calling and multi-step plans. rr cannot attribute a test failure to “the model chose the wrong edit location” vs “the test is flaky” because it lacks LLM semantics.  
- **Controlled nondeterminism**: We treat the LLM as a nondeterministic component with recorded seeds/outputs and support counterfactual replay (swap one completion, keep tool I/O deterministic). rr cannot mock an external API while keeping the rest deterministic; ReproZip cannot handle interactive LLM loops.  
- **System boundary**: We capture the minimal provenance needed for coding agents (file edits, process exec, network to package registries) and integrate with agent runners without kernel mods. This yields a practical artifact: reproducible failure bundles for SWE-bench that the community can share—absent today.  
- **Evaluation rigor**: We will release a public dataset of 50+ trajectories with full syscall/FS/network provenance and replay scripts, filling the “no public traces” gap. Metrics are reproduction rate and attribution precision, not dashboard UX.  
- **Systems insight**: The work exposes where agent infrastructure must interpose (LLM shim + syscall tracer + FS snapshots) and quantifies overheads, informing future agent-aware CI caches and schedulers (seeds A, G, J). It is a measurement + mechanism paper, not a product.

## 8. Risk Register (5+ ways this dies in review)
1. **Novelty collapse**: Reviewers deem it incremental over LangSmith/Langfuse + rr/ReproZip; “causal replay” is just joining existing tools.  
2. **No public workload**: Lack of shared traces means results are not reproducible; the paper is rejected for inadequate evaluation or as a benchmark-only effort.  
3. **Attribution is subjective**: Failure classification (model vs tool vs env) lacks ground truth; manual labels are disputed, making accuracy claims weak.  
4. **Overhead and practicality**: Capture overhead (CPU, storage) or replay brittleness (network, timestamps, non-hermetic tools) undermines claims of practicality for CI or large-scale use.  
5. **Venue mismatch**: ASPLOS/SOSP/MLSys reviewers expect architectural or performance contributions; an observability/replay tool without new scheduling, caching, or serving mechanisms is seen as out of scope.  
6. **LLM nondeterminism**: Even with recorded completions, downstream tools (formatters, test runners) exhibit nondeterminism that breaks deterministic replay, weakening the core claim.  
7. **Ethics/privacy**: Capturing full FS/network traces from real agent runs may include secrets; redaction reduces utility, and reviewers question real-world deployability.

## 9. VERDICT: one of GREEN | YELLOW | RED | MUTATE | MERGE -- with a 2-line justification
**VERDICT: MERGE**  
Merge K with D (Deterministic Agent Replay) and E (Failure Attribution) into a single systems paper: build a reproducible replay substrate for coding agents and use it to rigorously attribute failures, releasing public provenance traces to fill the workload gap. Standalone observability is insufficient; the combined mechanism + dataset + attribution study addresses novelty and evaluation risks.
## 1. The Sharp Claim (one sentence)
Agent coding failures can be deterministically reproduced and causally attributed to model decisions, tool behavior, or environment by recording a unified provenance graph of LLM I/O, tool syscalls, and FS/network effects and replaying the trajectory with controlled nondeterminism.

## 2. Mechanism (specific, implementable)
- **Unified capture**: Interpose at three layers: (a) LLM API shim records prompts, completions, temperature/top-p, tool schemas, and tool-call JSON; (b) syscall tracer (eBPF or `strace`/`ptrace`) records file, process, and network events for the agent process tree with path+fd resolution and content hashes; (c) lightweight FS snapshots (overlayfs diff or copy-on-write) at tool boundaries. All events are stamped with a monotonic logical clock and linked by causality edges (prompt→tool-call→syscall→file-write→test-result).
- **Provenance graph**: Build a DAG where nodes are LLM turns, tool invocations, and system resources (files, env vars, sockets). Edges encode data-flow (read/write), control (spawn), and semantic (test outcome depends on file X). Store as JSONL + content-addressed blobs.
- **Deterministic replay**: Re-execute the recorded trajectory in a container with the same base image. LLM calls are mocked by replaying recorded completions in order; if a deviation is requested (counterfactual), allow substituting a new completion while keeping downstream tool replay deterministic. Tool syscalls are replayed by restoring FS state from snapshots and feeding recorded read buffers; network calls are served from recorded responses or explicitly marked as external and sandboxed.
- **Attribution analysis**: On a failing run (e.g., test failure), replay while holding subsets constant: (1) replay with identical LLM outputs but fresh env to detect env flakiness; (2) replay with identical tool I/O but alternative LLM decoding to detect model errors; (3) bisect the provenance graph to find the minimal prefix after which failure becomes inevitable. Emit a structured report: failure class ∈ {model, tool, flaky_test, env_dep, network} with evidence (span IDs, file diffs, syscall diffs).
- **Integration point**: Wrap an existing coding agent (e.g., SWE-agent/OpenHands) via a runner that launches the agent under the tracer and injects the LLM shim. No changes to the agent core.

## 3. Public Prior Art (>=4 entries; cite title, URL or repo, year, exact mechanism overlap, surviving delta)
1. **LangSmith** — Tracing and evaluation for LLM apps.  
   URL: https://github.com/langchain-ai/langsmith-sdk  
   Year: 2023  
   Mechanism overlap: Captures LLM prompts/completions, tool calls, and run trees for agents; provides dashboards and datasets for debugging.  
   Surviving delta: No system-level provenance (syscalls, FS, network), no deterministic replay of tool executions, no causal attribution across model vs environment; focused on LLM spans not OS-level causality.

2. **Langfuse** — Open-source LLM observability.  
   URL: https://github.com/langfuse/langfuse  
   Year: 2023  
   Mechanism overlap: Records traces, prompts, tool observations, scores, and user feedback for agent workflows.  
   Surviving delta: Lacks syscall/FS/network provenance and replay; cannot reproduce file-system effects or attribute failures to env/tool vs model; no replay engine.

3. **Arize Phoenix** — AI observability and tracing.  
   URL: https://github.com/Arize-ai/phoenix  
   Year: 2023  
   Mechanism overlap: OpenTelemetry-compatible tracing for LLM and tool spans; evaluation and drift analysis.  
   Surviving delta: No deterministic replay, no provenance graph linking LLM decisions to concrete FS/network mutations, no controlled counterfactual replay for attribution.

4. **rr (Mozilla)** — Record and replay debugger.  
   URL: https://github.com/rr-debugger/rr  
   Paper: https://www.usenix.org/conference/atc17/technical-sessions/presentation/ocallahan  
   Year: 2017 (USENIX ATC)  
   Mechanism overlap: Deterministic record-and-replay via syscall interception and scheduling control; enables reproducing failures and reverse execution.  
   Surviving delta: Process-level, language-agnostic replay without agent semantics; does not model LLM nondeterminism, tool schemas, or attribute failures to model vs tool vs env in coding-agent loops; no provenance graph at the agent abstraction.

5. **ReproZip** — Computational reproducibility via provenance capture.  
   URL: https://github.com/VIDA-NYU/reprozip  
   Year: 2016 (SIGMOD)  
   Mechanism overlap: Traces system calls to capture files, env, and command-line for later reproduction; packs dependencies for replay.  
   Surviving delta: Targets batch scientific workflows, not interactive agent loops with LLM decisions; no integration with LLM I/O, no causal attribution across model/tool boundaries, no support for mocking LLM calls during replay.

6. **OpenTelemetry GenAI Semantic Conventions** — Standards for LLM and tool telemetry.  
   URL: https://github.com/open-telemetry/semantic-conventions  
   Year: 2024  
   Mechanism overlap: Defines span attributes for prompts, completions, tool calls, and agent frameworks to enable interoperable observability.  
   Surviving delta: Specification only; no implementation of provenance capture, deterministic replay, or failure attribution; no syscall/FS/network causality.

7. **Coz: Finding Code That Counts with Causal Profiling**  
   URL: https://arxiv.org/abs/1608.03676  
   Year: 2015 (SOSP)  
   Mechanism overlap: Causal analysis via controlled perturbation to attribute performance to code regions.  
   Surviving delta: Performance profiling for native code; not for agent workflows, tool I/O, or correctness attribution across model/tool/env; no replay of LLM-driven executions.

## 4. Workload Signal (does the workload exist publicly? if no public traces, say "no public traces")
Public coding-agent workloads exist but lack full causal traces. **SWE-bench** (https://github.com/princeton-nlp/SWE-bench, 2023) provides GitHub issues with test suites and reference patches; **SWE-agent** (https://github.com/SWE-agent/SWE-agent, 2024) and **OpenHands/OpenDevin** publish code and example trajectories but do not release exhaustive syscall/FS/network provenance or reproducible replay bundles. AgentBench and GAIA provide tasks and scores, not system-level traces. There are **no public traces** that include synchronized LLM I/O, tool syscalls, FS snapshots, and network captures for coding agents. Building the corpus is part of the work.

## 5. 72h P0 Experiment (what to build, what to measure, what counts as a positive signal)
**Build (≤72h):**  
- Fork SWE-agent or a minimal coding-agent loop (Python) that uses bash/file-edit tools and runs pytest on SWE-bench Lite (23 instances).  
- Implement LLM shim that logs prompts/completions to JSONL and can replay them.  
- Attach `strace -f -yy -s 4096` (or eBPF `bpftrace` script) to capture open/read/write/rename/unlink/exec/connect with paths and content hashes (store small file deltas).  
- Take FS snapshots before/after each tool call using `rsync`/`tar` of the workspace (or overlayfs diff).  
- Build a replay runner: restore base container, replay LLM outputs from log, restore FS snapshots before each tool, verify syscall sequence and file hashes match; for network, stub with recorded responses or mark as external.  
- Implement minimal attribution: run two replays per failing instance: (A) same LLM log + fresh FS (re-clone repo) to detect env sensitivity; (B) same FS/tool replay but perturb LLM temperature (or substitute a fixed alternate completion) to see if failure persists.  
- Produce a JSON report with failure class hypothesis.

**Measure:**  
- Reproduction rate: % of trajectories where replay reaches the same terminal outcome (test pass/fail) as original.  
- Attribution accuracy: manual audit of 10 failures, compare hypothesis (model/tool/env/flaky) vs human label.  
- Overhead: wall-clock slowdown during capture, storage size per trajectory (MB).  
- Coverage: % of tool calls with complete syscall+FS capture.

**Positive signal:**  
- ≥ 80% reproduction rate on 10 sampled SWE-bench Lite failures with ≤ 3× slowdown and ≤ 500 MB per trajectory.  
- Attribution matches human label on ≥ 7/10 audited cases, with at least one clear separation between model error (failure persists with fresh env but changes with LLM perturbation) and env/tool error (failure disappears with fresh env or identical with LLM perturbation).  
- Demonstration of a counterfactual replay (swap one LLM completion) that flips outcome while keeping tool replay deterministic.

## 6. Strongest Hostile Attack (the most damaging mechanism-overlap or 'not a paper' attack)
This is **tracing + rr + LangSmith** repackaged. Observability for LLM agents is already a crowded product space (LangSmith, Langfuse, Phoenix, W&B Weave, Helicone, AgentOps) and rr/ReproZip already provide deterministic replay and provenance. The “causal graph” adds no new systems mechanism—just join LLM spans with strace logs. No public workload with full provenance exists, so evaluation will be anecdotal on a handful of SWE-bench runs. Reviewers will view it as an engineering report or benchmark paper: it measures nothing fundamental about agent infrastructure, offers no new scheduling, caching, or serving insights, and the “attribution” is post-hoc labeling without formal guarantees. Venues like ASPLOS/SOSP/MLSys expect novel mechanisms or rigorous systems contributions, not dashboards or replay glue. The idea dies as “not a systems paper” and “insufficient novelty vs rr + OpenTelemetry”.

## 7. Proponent Rebuttal (specific, no hand-waving)
- **Agent-specific causality**: Unlike rr, we define causality at the agent abstraction: edges from LLM tool-call intents to concrete file mutations and test outcomes, with schemas for function-calling and multi-step plans. rr cannot attribute a test failure to “the model chose the wrong edit location” vs “the test is flaky” because it lacks LLM semantics.  
- **Controlled nondeterminism**: We treat the LLM as a nondeterministic component with recorded seeds/outputs and support counterfactual replay (swap one completion, keep tool I/O deterministic). rr cannot mock an external API while keeping the rest deterministic; ReproZip cannot handle interactive LLM loops.  
- **System boundary**: We capture the minimal provenance needed for coding agents (file edits, process exec, network to package registries) and integrate with agent runners without kernel mods. This yields a practical artifact: reproducible failure bundles for SWE-bench that the community can share—absent today.  
- **Evaluation rigor**: We will release a public dataset of 50+ trajectories with full syscall/FS/network provenance and replay scripts, filling the “no public traces” gap. Metrics are reproduction rate and attribution precision, not dashboard UX.  
- **Systems insight**: The work exposes where agent infrastructure must interpose (LLM shim + syscall tracer + FS snapshots) and quantifies overheads, informing future agent-aware CI caches and schedulers (seeds A, G, J). It is a measurement + mechanism paper, not a product.

## 8. Risk Register (5+ ways this dies in review)
1. **Novelty collapse**: Reviewers deem it incremental over LangSmith/Langfuse + rr/ReproZip; “causal replay” is just joining existing tools.  
2. **No public workload**: Lack of shared traces means results are not reproducible; the paper is rejected for inadequate evaluation or as a benchmark-only effort.  
3. **Attribution is subjective**: Failure classification (model vs tool vs env) lacks ground truth; manual labels are disputed, making accuracy claims weak.  
4. **Overhead and practicality**: Capture overhead (CPU, storage) or replay brittleness (network, timestamps, non-hermetic tools) undermines claims of practicality for CI or large-scale use.  
5. **Venue mismatch**: ASPLOS/SOSP/MLSys reviewers expect architectural or performance contributions; an observability/replay tool without new scheduling, caching, or serving mechanisms is seen as out of scope.  
6. **LLM nondeterminism**: Even with recorded completions, downstream tools (formatters, test runners) exhibit nondeterminism that breaks deterministic replay, weakening the core claim.  
7. **Ethics/privacy**: Capturing full FS/network traces from real agent runs may include secrets; redaction reduces utility, and reviewers question real-world deployability.

## 9. VERDICT: one of GREEN | YELLOW | RED | MUTATE | MERGE -- with a 2-line justification
**VERDICT: MERGE**  
Merge K with D (Deterministic Agent Replay) and E (Failure Attribution) into a single systems paper: build a reproducible replay substrate for coding agents and use it to rigorously attribute failures, releasing public provenance traces to fill the workload gap. Standalone observability is insufficient; the combined mechanism + dataset + attribution study addresses novelty and evaluation risks.


---

## Hostile Counter-Attack

The central claim — that you can "deterministically reproduce" agent failures by recording and replaying a provenance graph — collapses under two fatal realities the proposal handwaves past. First, **LLM determinism is a myth even at temperature zero**: GPU floating-point nondeterminism, KV cache quantization, provider-side batching, and routing across heterogeneous hardware mean identical prompts yield different completions across runs. The proposal says "LLM calls are mocked by replaying recorded completions in order," which is just caching, not replay — and the moment you attempt a "counterfactual" substitution (the claimed killer feature), the entire downstream DAG diverges because every tool invocation depends on the *content* of the substituted completion. You cannot "keep downstream tool replay deterministic" after injecting a novel LLM output; the files written, tests invoked, and errors triggered are all content-dependent. This makes the attribution bisection ("find the minimal prefix after which failure becomes inevitable") computationally intractable for any nontrivial agent trajectory — you'd need to re-execute, not replay, at every branch point. Second, the syscall-level capture overhead is a showstopper for interactive coding agents. **CamFlow** (Pasquier et al., USENIX Security 2017, https://github.com/CamFlow/camflow-dev) already demonstrated whole-system provenance capture via Linux Security Module hooks with 5-30% runtime overhead on *batch* workloads — and coding agents are far worse: they spawn compilers, test runners, package managers, and subagents that collectively generate millions of syscalls per session. The proposal casually suggests eBPF or strace without acknowledging that ptrace serializes the traced process, that strace on a `cargo build` inside a coding agent would balloon a 2-minute run to 20 minutes, and that the Heisenberg effect (tracing changes timing, which changes race conditions, which changes the failure mode you're trying to capture) is well-documented in the record-replay literature.

The surviving delta over prior art is thinner than claimed. **SWE-agent** (Yang et al., 2024, https://github.com/princeton-nlp/SWE-agent) already records full agent trajectories — LLM I/O, tool commands, outputs, file diffs — and the SWE-bench community routinely performs manual failure attribution (model hallucination vs. wrong tool use vs. flaky test) on these traces without needing syscall provenance. The gap between "structured trajectory log with diffs" and "full provenance graph with eBPF capture and overlayfs snapshots" is not value — it's complexity. Similarly, **W3C PROV-DM** (2013, https://www.w3.org/TR/prov-dm/) already standardizes the DAG you're proposing (entities, activities, derivations, delegation), and the proposal doesn't explain why a new JSONL schema is needed instead of adopting it. The "attribution analysis" — replaying with subsets held constant — is just A/B testing of trajectory components, which anyone with a trajectory log and a sandbox can do today by re-running the agent from a checkpoint. No provenance graph required.

## Hostile Verdict

**MERGE** — This is three existing, well-understood capabilities (LLM observability à la LangSmith, record-replay à la rr/CamFlow, trajectory logging à la SWE-agent) duct-taped together with a provenance graph that adds engineering cost but no novel mechanism. The counterfactual replay claim — the only piece that would be genuinely new — is physically unrealizable without full re-execution, at which point you're just running the agent again in a sandbox with cached LLM calls, which is what SWE-bench evaluators already do.

