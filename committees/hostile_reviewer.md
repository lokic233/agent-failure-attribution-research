## SEED A

- **SEED_ID:** A. Agent-Aware CI Cache
- **VERDICT:** RED
- **Justification:** Arbitrary command caching via dynamic syscall/eBPF provenance is dangerously close to build-system dependency tracking with an agent label. Bazel remote caching, Buck/Buck2, Nix, Shake, BuildXL-style file access tracking, and ReproZip already cover most of the mechanism: observe inputs, hash dependencies, invalidate on change. “Coding agent” only changes workload frequency unless you prove agent trajectories create a new invalidation structure.
- **KILL_RISK:** Bazel remote cache / Skyframe, 2015; Nix, Dolstra et al. 2004; ReproZip, Chirigati et al. 2016; Microsoft BuildXL file-access sandboxing, public repo/docs.
- **SUBCLAIM_THAT_SURVIVES:** Agent edit-test loops have unusually repetitive, low-entropy command sequences where syscall-level dynamic provenance can outperform conservative CI cache keys.

## SEED B

- **SEED_ID:** B. ReplayFS / ToolCacheOS
- **VERDICT:** RED
- **Justification:** “Safe tool result reuse” is command memoization plus provenance replay. Unless the tool semantics include LLM-agent-specific uncertainty, external API volatility, or model-conditioned reuse decisions, this is just ReproZip/Nix/Bazel/VCR.py with a shell wrapper. The name sounds novel; the mechanism does not.
- **KILL_RISK:** ReproZip, 2016; CDE, Guo and Engler 2011; VCR.py public repo, 2011; Bazel remote execution/cache, 2015.
- **SUBCLAIM_THAT_SURVIVES:** A narrow cache for deterministic developer tools invoked by coding agents can reduce wall-clock latency if it records file/env/network dependencies precisely enough to avoid false hits.

## SEED C

- **SEED_ID:** C. Agent Tool Provenance Graph
- **VERDICT:** YELLOW
- **Justification:** Provenance graphs are old, but agent tool trajectories may add a real twist: the graph links model decisions, tool observations, file mutations, test outcomes, and retries into one causal object. As a standalone graph, it is weak; as the substrate for replay, failure attribution, least privilege, or scheduling, it becomes plausible.
- **KILL_RISK:** PASS / provenance-aware storage, Muniswamy-Reddy et al. 2006; noWorkflow, Murta et al. 2015; CamFlow, Pasquier et al. 2017.
- **SUBCLAIM_THAT_SURVIVES:** Coding-agent runs need a unified causal graph spanning LLM messages and OS/tool effects, because neither traditional provenance nor LLM traces alone can explain failures.

## SEED D

- **SEED_ID:** D. Deterministic Agent Replay
- **VERDICT:** YELLOW
- **Justification:** Deterministic replay is heavily mined, but agents combine nondeterministic LLM outputs, tool calls, mutable workspaces, package/network drift, and streaming interaction. The publishable delta must be selective replay at the agent boundary, not whole-system record/replay. If it only logs prompts, outputs, and shell I/O, it dies as observability tooling.
- **KILL_RISK:** ReVirt, Dunlap et al. 2002; rr, Mozilla public repo / O’Callahan et al. 2017; ReproZip, 2016; LangSmith / LangGraph tracing, public docs 2023-2024.
- **SUBCLAIM_THAT_SURVIVES:** Agent-level replay can be cheaper than VM/process replay while still reproducing a useful class of coding-agent failures.

## SEED E

- **SEED_ID:** E. Failure Attribution for Coding Agents
- **VERDICT:** GREEN
- **Justification:** This is the best seed if made causal, not dashboard-y. Coding-agent failures are genuinely multi-cause: model chose wrong edit, shell command failed, test was flaky, package drifted, network timed out, or repo state changed. A mechanism using controlled perturbation/replay to assign blame could be a real systems contribution.
- **KILL_RISK:** Delta Debugging, Zeller 1999/2002; DeFlaker, Bell et al. 2018; iDFlakies, Lam et al. 2019; SWE-bench, Jimenez et al. 2024.
- **SUBCLAIM_THAT_SURVIVES:** For coding agents, causal replay plus targeted perturbations can distinguish model error from environment/tool/test failure better than logs or final task success labels.

## SEED F

- **SEED_ID:** F. Agent Infra x LLM Serving Interface
- **VERDICT:** YELLOW
- **Justification:** This avoids the killed KV-pinning path if it focuses on cancellation, priority, batching, speculative budget, and admission control driven by agent state. The risk is that it collapses into generic serving QoS or queue scheduling. The mechanism must expose agent-intent signals that serving systems cannot infer from request metadata alone.
- **KILL_RISK:** vLLM / PagedAttention, Kwon et al. 2023; Orca, Yu et al. 2022; Sarathi-Serve, Agrawal et al. 2024; DistServe, Zhong et al. 2024; SGLang / RadixAttention, Zheng et al. 2024.
- **SUBCLAIM_THAT_SURVIVES:** Agent runtimes can safely cancel, demote, or reprioritize LLM calls based on downstream tool progress and branch utility, reducing wasted inference without touching KV residency.

## SEED G

- **SEED_ID:** G. Agent-Aware CI/Test Cache
- **VERDICT:** RED
- **Justification:** This is A narrowed to tests, which makes it more practical but less novel. Test selection, test impact analysis, flaky-test detection, and build caching are mature. “Agent edit-test loop” is a workload unless the mechanism exploits agent trajectory semantics.
- **KILL_RISK:** Ekstazi regression test selection, Gligoric et al. 2015; STARTS, Legunsen et al. 2017; DeFlaker, 2018; Bazel/Buck test caching.
- **SUBCLAIM_THAT_SURVIVES:** Agent-generated patches create repeated micro-edits where dynamic test-dependency tracking may beat static test selection.

## SEED H

- **SEED_ID:** H. Safe Tool Capability Runtime
- **VERDICT:** YELLOW
- **Justification:** Least privilege is old, but agent tools make policy synthesis harder because permissions should evolve with task trajectory and observed intent. This can survive if the mechanism infers temporary, revocable capabilities from causal context and validates them against tool effects. If it is just seccomp/AppArmor profiles for agents, kill it.
- **KILL_RISK:** Capsicum, Watson et al. 2010; seccomp-bpf Linux, 2012; Landlock Linux, 2020; CamFlow provenance security, 2017; ToolEmu, Ruan et al. 2023.
- **SUBCLAIM_THAT_SURVIVES:** Agent trajectories provide enough semantic context to synthesize narrower tool permissions than static sandbox policies while preserving task completion.

## SEED I

- **SEED_ID:** I. Multi-Agent Workspace Conflict Runtime
- **VERDICT:** YELLOW
- **Justification:** Concurrent edit merging is ancient, but multi-agent coding creates conflicts involving generated intent, tests, and provenance rather than just text. The viable paper is not CRDT-for-code; it is conflict detection plus semantic/test validation across independently generated patches. Needs a strong artifact and real workloads.
- **KILL_RISK:** Operational Transformation, Ellis and Gibbs 1989; CRDTs, Shapiro et al. 2011; Git merge / semantic merge tools; RefMerge, Shen et al. 2019.
- **SUBCLAIM_THAT_SURVIVES:** Provenance and test evidence from agent trajectories can predict which concurrent edits are semantically compatible before expensive full CI.

## SEED J

- **SEED_ID:** J. Agent Tool Scheduler under Contention
- **VERDICT:** DOWNGRADE
- **Justification:** Scheduling many tool calls under CPU/FS/mem/net contention is classic systems scheduling. Agent-specific value exists only if tool calls have dependencies, speculative utility, cancellation value, and deadline/cost asymmetry exposed by the agent runtime. As stated, this is a workshop paper or product optimization.
- **KILL_RISK:** Sparrow scheduler, Ousterhout et al. 2013; Firmament, Gog et al. 2016; Borg/Omega cluster scheduling, Verma et al. 2015 / Schwarzkopf et al. 2013.
- **SUBCLAIM_THAT_SURVIVES:** Agent tool calls have cancellable speculative branches, making utility-aware scheduling better than FIFO or fair sharing under contention.

## SEED K

- **SEED_ID:** K. Agent Observability with Causal Replay
- **VERDICT:** GREEN
- **Justification:** This is strong if merged with E and kept mechanism-first. Observability alone is dead; causal replay plus attribution is not. The paper should show that lightweight causal instrumentation can reproduce and explain failures that ordinary traces cannot.
- **KILL_RISK:** Dapper tracing, Sigelman et al. 2010; OpenTelemetry, public project 2019; Pivot Tracing, Mace et al. 2015; LangSmith tracing, public docs 2023.
- **SUBCLAIM_THAT_SURVIVES:** Agent traces need replayable causal structure, not just spans, because model decisions and tool side effects interact across time.

## REPLACEMENT IDEAS

1. **Causal Failure Microscope for Coding Agents**
   - **Mechanism:** Record agent trajectory plus tool/file/env/network effects, then run targeted counterfactual replays to classify failure cause.
   - **72h P0 experiment:** Run SWE-agent or OpenHands on 20 SWE-bench Lite tasks; inject flaky tests, network failures, package drift, and model-output perturbations; measure attribution accuracy.
   - **Prior-art risk:** Delta Debugging, 1999/2002; DeFlaker, 2018; SWE-bench, 2024.
   - **Candidate artifact:** Replay/perturbation harness plus labeled failure corpus.

2. **Trajectory-Derived Tool Capabilities**
   - **Mechanism:** Dynamically synthesize least-privilege file/net/shell capabilities from task state and prior causal graph, then enforce and revise them online.
   - **72h P0 experiment:** Wrap a coding agent’s shell/file tools; compare static allowlist vs trajectory-derived policy on task success and blocked dangerous actions.
   - **Prior-art risk:** Capsicum, 2010; Landlock, 2020; ToolEmu, 2023.
   - **Candidate artifact:** Policy inference/enforcement runtime for agent tools.

3. **Speculative Branch Budgeting for Agent LLM Calls**
   - **Mechanism:** Agent runtime exposes branch utility, cancellation likelihood, and downstream tool readiness to the LLM serving layer for admission, priority, and cancellation.
   - **72h P0 experiment:** Simulate multi-branch coding agents with vLLM/SGLang backend; compare FIFO vs utility-aware cancellation under fixed GPU budget.
   - **Prior-art risk:** Orca, 2022; vLLM, 2023; Sarathi-Serve, 2024; DistServe, 2024.
   - **Candidate artifact:** Agent-serving control-plane shim and workload generator.

4. **Semantic Conflict Triage for Parallel Coding Agents**
   - **Mechanism:** Use provenance, touched symbols, tests, and patch intent to triage whether independently generated edits can merge without full CI.
   - **72h P0 experiment:** Generate parallel patches on SWE-bench tasks; compare text merge, static touched-file heuristics, and provenance/test-aware triage.
   - **Prior-art risk:** CRDTs, 2011; Git merge; semantic merge/refactoring-aware merge work.
   - **Candidate artifact:** Conflict classifier plus patch-pair benchmark.

5. **Agent Dependency Drift Sentinel**
   - **Mechanism:** Detect when agent failure is caused by dependency/environment drift rather than bad reasoning, then propose minimal repair or replay capsule.
   - **72h P0 experiment:** Replay coding-agent trajectories under mutated package versions, env vars, clocks, and network responses; classify drift-induced failures.
   - **Prior-art risk:** Nix, 2004; ReproZip, 2016; CDE, 2011.
   - **Candidate artifact:** Drift injector and attribution dataset.

## TOP 2 RECOMMENDATIONS

1. **E/K combined: Causal Failure Microscope for Coding Agents.** Push this hardest. It has a real systems mechanism, uses the researcher’s production agent-infra background, avoids KV-cache commodity traps, and can produce a credible 72h P0 with open agents plus SWE-bench Lite.

2. **H: Trajectory-Derived Tool Capabilities.** This is the second-best bet because safety policy for tool-using agents is real infrastructure, not benchmark decoration. The key is dynamic capability inference from trajectory and causal effects, not another sandbox profile.

## STRONGEST SELF-REJECTION

The best argument against the top recommendation is that “causal replay and attribution for agents” may collapse into ordinary tracing plus fault injection: useful engineering, weak research. To survive ASPLOS/SOSP/MLSys review, it must prove a new causal abstraction specific to agent/tool/model interaction and show failures that Dapper/OpenTelemetry-style traces, SWE-bench logs, and naive reruns cannot explain.
