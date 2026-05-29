# FINAL Premium Research Report
_Generated 2026-05-29T09:49:13.027827Z; elapsed=14782s_

I'll synthesize the full committee output into the final report now.

## 1. Executive Decision

**Run a 72h P0 on idea E (Failure Attribution for Coding Agents).**

Seed E received the strongest cross-reviewer consensus: GREEN from the hostile reviewer (notable — this reviewer killed most seeds), GREEN from the skeptical practitioner, GREEN from the workload auditor (who confirmed thousands of publicly-available failed SWE-bench trajectories with unknown root causes), and YELLOW-to-GREEN from the remaining reviewers. The mechanism delta is concrete: causal counterfactual replay at the agent-environment boundary to mechanically separate model reasoning errors from flaky tests, environment drift, network failures, and tool timeouts. No prior system (DeFlaker, Sentry, SWE-bench evaluation, AgentBoard) performs automated causal blame separation for LLM agent failures — they either detect flaky tests in isolation, group errors by stack trace, or report coarse pass/fail. The 72h P0 is feasible: record 20–50 failed SWE-bench trajectories, inject controlled perturbations (mask network, suppress flaky test, substitute oracle edit), and measure whether the attribution engine correctly identifies the injected fault. The researcher's production agent-systems experience (queues, retries, DLQ analysis) maps directly to the failure-attribution problem.

## 2. Confidence

**M (Medium).**

The mechanism delta is real and the workload signal is grounded in public SWE-bench failure data. However, three risks keep this at Medium rather than High: (1) the counterfactual replay mechanism must actually work on real agent traces within 72h — if environment reproduction is too fragile (Docker image drift, package version shifts), the P0 stalls on infrastructure; (2) the boundary between "causal attribution system" and "taxonomy paper / benchmark" is thin, and the paper must demonstrate a mechanism (not just a classification), which requires the replay engine to function end-to-end; (3) the hostile reviewer's GREEN was conditional on the system being "causal, not dashboard-y," meaning the evaluation must show that replay-based attribution outperforms log-inspection baselines on real failures, not just on injected faults.

## 3. Final Ranked Ideas

| Rank | ID | Name | Verdict | Mechanism delta vs prior art | Workload signal | 72h P0 viable | Notes |
|------|----|------|---------|------------------------------|-----------------|---------------|-------|
| 1 | E | Failure Attribution for Coding Agents | GREEN | Counterfactual replay at agent-env boundary for causal blame; no prior system separates model vs env vs tool faults for LLM agents | Thousands of failed SWE-bench trajectories with unknown root causes (public) | Yes — record+perturb+attribute on 20–50 failed runs | Strongest consensus across all reviewers |
| 2 | F | Agent Infra x LLM Serving Interface | YELLOW-GREEN | Agent lifecycle events (cancel, priority, branch death) as serving control plane; no serving system consumes agent state | Plausible but unquantified — need to measure wasted tokens from abandoned branches | Yes — instrument SWE-agent + vLLM, measure cancellable/wasted tokens | Researcher's vLLM expertise is a strong fit |
| 3 | A | Agent-Aware CI Cache | YELLOW | Syscall-traced provenance for arbitrary non-build commands in agent loops; build caches require declared deps | SWE-agent logs confirm repeated test execution after minor edits | Yes — strace wrapper on SWE-agent, measure hit rate vs ccache/pytest-testmon | BuildFS (FAST'23) and fabricate (2009) are close; delta must be carefully articulated |
| 4 | D | Deterministic Agent Replay | YELLOW | Agent-boundary replay cheaper than VM replay; LLM API is dominant nondeterminism source | Real DLQ/debugging pain (practitioner GREEN) but academic prior art is deep (rr, ReproZip) | Yes — HTTP cassette + ptrace shim on SWE-agent traces | Useful artifact but publishability at SOSP/ASPLOS uncertain |
| 5 | R2 | Agent Run Delta Minimizer | YELLOW | Delta-debug agent trajectories to minimal reproducing slice; no prior system minimizes agent transcripts | Companion to E — uses same failure traces | Possibly — depends on E's replay harness | Best as a follow-on to E, not standalone |
| 6 | G | Agent-Aware CI/Test Cache | YELLOW | Overlaps A but scoped to test/dep reuse | Same as A | Yes but redundant with A | Merge into A |
| 7 | B | ReplayFS / ToolCacheOS | WEAK YELLOW | Tool-call-level caching vs syscall-level (A); purity classification is novel | Bottleneck is LLM TTFT, not tool latency (practitioner RED) | Yes but low expected impact | Collapses into A or generic memoization |
| 8 | C | Agent Tool Provenance Graph | RED | Mechanism (provenance graph) deeply studied; agent workload is thin re-framing | No workload-backed need for standalone graph | N/A | Substrate for E/A, not standalone paper |
| 9 | H | Safe Tool Capability Runtime | YELLOW | Trajectory-based least-privilege is novel but enforcement model unclear | Limited public data on agent privilege violations | Unclear | Needs more scoping |
| 10 | K | Agent Observability with Causal Replay | YELLOW | Overlaps E+D | Same as E | Subsumed by E | Merge into E |
| 11 | I | Multi-Agent Workspace Conflict Runtime | RED | No public workload evidence of multi-agent conflicts at scale | SWE-bench is single-agent; multi-agent traces not public | No | Fabricated workload problem |
| 12 | J | Agent Tool Scheduler under Contention | RED | Generic resource scheduling; Kubernetes/cgroups cover this | No public contention traces for agent tool calls | No | No agent-specific mechanism |

## 4. Top 3 Deep Dives

### 4.1 Seed E: Failure Attribution for Coding Agents

**Sharp claim:** A causal tracing system that deterministically attributes coding-agent task failures to specific root causes — model hallucination, flaky test, environment drift, tool timeout, or dependency breakage — using counterfactual replay at the agent-environment boundary.

**Mechanism:** Instrument the agent sandbox (Docker container) with eBPF/ptrace to record all tool invocations, file I/O, network calls, and process spawns. Record LLM API request/response pairs via a proxy. On task failure, automatically replay the trajectory with controlled perturbations: (1) mask network failures to test network-caused blame, (2) re-run flaky tests 5x to detect nondeterminism, (3) substitute the failed model action with an oracle edit (gold patch) to test model-caused blame, (4) pin dependency versions to test dep-drift blame. If perturbation P causes the failure to disappear, attribute to P's category. Report a causal blame vector: `{model: 0.7, flaky_test: 0.2, env: 0.1}`.

**Strongest verified prior-art delta:** DeFlaker (ICSE 2018) detects flaky tests by comparing test outcomes across commits but operates only on test nondeterminism, not on multi-cause agent failures spanning model reasoning, tool execution, and environment state. SWE-bench evaluates pass/fail but provides zero runtime instrumentation or fault isolation. AgentBoard (2024) categorizes model-side reasoning errors from LLM logs but does not instrument the OS layer. No prior system combines OS-level causal tracing with agent-level counterfactual replay for automated blame separation.

**Strongest unresolved kill risk:** The system may degenerate into a taxonomy/benchmark paper if the counterfactual replay mechanism cannot reliably reproduce failures in practice. Environment reproduction fidelity (Docker image versions, network state, package index availability) may be too fragile for deterministic replay, causing the attribution engine to report "unreproducible" on most failures, which yields no publishable mechanism result.

**72h P0 plan:**
- Hours 0–8: Select 50 failed SWE-bench Verified trajectories from publicly available SWE-agent/OpenHands logs. Set up Docker-based replay environment with recorded LLM cassettes.
- Hours 8–24: Build minimal instrumentation: ptrace/strace wrapper for tool calls, LLM proxy recorder, filesystem diff logger. Record full trajectories for 20 tasks.
- Hours 24–48: Implement three perturbation operators: (a) flaky-test detector (re-run test 5x), (b) network-mask (block external calls), (c) oracle-edit substitution (apply gold patch at failure step). Run perturbations on recorded trajectories.
- Hours 48–64: Measure attribution accuracy: for each failure, does the perturbation that removes the failure match the known root cause? Compute precision/recall against hand-labeled ground truth (label 50 failures manually).
- Hours 64–72: Write up: fraction of failures attributable by mechanism, false-attribution rate, replay fidelity (fraction of trajectories that reproduce), wall-clock overhead.

**Risk register:**
1. Replay fidelity may be low — if Docker images or package versions shifted between original run and replay, failures may not reproduce, yielding no attribution signal.
2. Oracle-edit substitution requires gold patches (available in SWE-bench) — extending to non-SWE-bench workloads requires a different oracle.
3. Flaky-test detection via re-runs is slow (5x multiplier per test); may dominate P0 wall-clock.
4. Attribution may be ambiguous (multiple perturbations each partially fix the failure), requiring a more sophisticated causal model than binary perturbation.
5. Paper risks being perceived as "benchmark + taxonomy" rather than "systems mechanism" if the replay engine is too thin.

---

### 4.2 Seed F: Agent Infra x LLM Serving Interface

**Sharp claim:** Coding-agent runtimes waste LLM compute by not communicating agent-lifecycle events (branch abandonment, tool-unblock priority, hypothesis death) to the serving layer; an agent-serving control plane API can reduce wasted tokens and tail latency by enabling cancellation, priority reordering, and speculative-budget control.

**Mechanism:** Define an `AgentServingIntent` sidecar protocol between agent runtime and LLM serving. On each LLM request, the agent attaches metadata: trajectory ID, branch ID, phase (plan/edit/test/review), priority class, cancellability flag, supersession list, and branch survival probability. The serving layer implements: (a) `CancelGroup` — abort in-flight generation when a branch is abandoned (test failed, user cancelled); (b) priority queue separation — tool-unblock turns (agent waiting on LLM after test result) get priority over background speculative generations; (c) dynamic model routing — low-survival speculative branches route to cheaper models; (d) speculative-budget controller — allocate parallel generations only when downstream tool/CI slots are idle. Metrics: tokens generated post-cancellation (wasted), queue delay for unblock-critical turns, cost per resolved task.

**Strongest verified prior-art delta:** Orca (OSDI 2022) and vLLM (2023) optimize serving throughput and memory but do not consume any agent-state signal — they treat all requests as independent. SGLang (2024) structures LLM programs but does not model agent-lifecycle events like branch death or tool-unblock priority. No serving system today has an API for "this request is obsolete because the agent abandoned this hypothesis."

**Strongest unresolved kill risk:** The magnitude of wasted compute may be small. If coding agents rarely generate speculative branches or if cancellation latency is already low (most requests complete in <2s), the measurable benefit may be marginal, making the paper uncompelling at ASPLOS/SOSP.

**72h P0 plan:**
- Hours 0–12: Instrument SWE-agent or OpenHands to log every LLM request with timestamps, and tag which requests were "wasted" (generated tokens never used because the agent abandoned the branch or restarted after a test failure).
- Hours 12–24: Run 50 SWE-bench tasks, collect traces. Measure: fraction of total tokens that were wasted, average delay between tool completion and next LLM request start (queue delay proxy).
- Hours 24–48: Implement a mock `CancelGroup` in a vLLM fork — on receiving a cancel signal, abort the in-flight request and measure tokens saved.
- Hours 48–72: Compare baseline (no cancellation) vs cancel-aware serving on the 50-task trace. Report: tokens saved, latency reduction, cost reduction.

**Risk register:**
1. Wasted-token fraction may be <5%, making the paper's motivation weak.
2. vLLM already supports request cancellation via its API — delta must be in agent-aware timing/priority, not basic cancellation.
3. Branch survival probability estimation is speculative — if estimates are inaccurate, routing and budget decisions are worse than uniform.
4. Multi-model routing adds latency from model switching; net benefit may be negative for short agent turns.
5. Evaluation on SWE-bench (single-agent, sequential) may not exhibit the speculative branching patterns needed to demonstrate the mechanism.

---

### 4.3 Seed A: Agent-Aware CI Cache

**Sharp claim:** A syscall-traced, content-addressed command cache can safely skip repeated shell/test/lint commands in coding-agent edit-test loops by learning file/env/network provenance on first execution and invalidating strictly on the observed dependency frontier, without requiring build-system integration or declared dependency manifests.

**Mechanism:** Wrap every agent-issued shell command in `agent-cache run -- <cmd>`. On cold execution, trace via strace (P0) or eBPF (later): record all files read (with content hashes), env vars accessed, executables invoked, network connections, cwd, and argv. Construct a cache key: `SHA256(cmd + args + sorted(file_content_hashes) + env_hash + tool_version)`. Store: `key → {stdout, stderr, exit_code, files_written}`. On subsequent invocations, recompute key from current filesystem state. On hit, replay stored outputs. Network access marks result non-cacheable by default. Agent-specific: scope cache to trajectory/session; bias toward commands agents repeat (pytest, mypy, ruff, npm test).

**Strongest verified prior-art delta:** fabricate (2009) pioneered ptrace-based auto-dependency command caching but targets build commands with stable grammars; agent-issued commands are dynamically generated, may include hallucinated flags, and mutate files mid-trajectory in non-build patterns (partial writes, reverts, tool-generated artifacts feeding back as LLM context). BuildFS (FAST 2023) uses eBPF for build provenance but assumes a build-system structure. The delta is: arbitrary non-build commands + agent-trajectory-scoped invalidation + no declared dependency graph.

**Strongest unresolved kill risk:** Standard tools (pytest-testmon, ccache, Bazel) may achieve equivalent hit rates on the subset of commands that agents actually repeat. If agents mostly run `pytest` and `make`, and pytest-testmon already skips unchanged tests, the marginal value of a general-purpose syscall-traced cache may be small. The P0 must quantify the gap.

**72h P0 plan:**
- Hours 0–8: Set up SWE-agent on 30 SWE-bench tasks. Instrument the tool runner to log every shell command with argv, cwd, wall-clock time.
- Hours 8–24: Build strace wrapper: on each command, record file reads/writes with content hashes. Implement cache lookup logic (key construction, hit/miss decision).
- Hours 24–48: Run the 30 tasks with caching enabled. Measure: cache hit rate, commands skipped, wall-clock savings, any false hits (cached result differs from fresh execution).
- Hours 48–60: Compare against baselines: (a) no caching, (b) pytest-testmon (test-level), (c) ccache (compilation-level).
- Hours 60–72: Analyze: which command categories benefit most? What fraction of agent wall-clock is test execution vs LLM wait? Is the cache hit rate high enough to justify the tracing overhead?

**Risk register:**
1. strace overhead (20–50% on syscall-heavy workloads) may negate caching benefits for short commands.
2. Cache hit rate may be low if agents modify files that are in the read set of most commands (e.g., modifying source files invalidates all test runs).
3. False hits from insufficient provenance capture (missed env var, unmocked time dependency) could cause silent correctness bugs.
4. The wall-clock bottleneck in agent loops may be LLM TTFT (seconds), not tool execution (milliseconds for linters, seconds for tests), making cache savings marginal in end-to-end terms.
5. BuildFS (FAST 2023) is close enough that reviewers may view this as "BuildFS for agents" without sufficient delta.

## 5. Killed Seeds + Replacements

| ID | Name | Reason Killed/Downgraded | Replacement Direction |
|----|------|--------------------------|----------------------|
| B | ReplayFS / ToolCacheOS | Collapses into Seed A (syscall-traced caching) or generic memoization (VCR.py, Nix). Tool execution latency is not the bottleneck (LLM TTFT dominates). | Merge tool-purity classification analysis into Seed A as a design-space subsection. |
| C | Agent Tool Provenance Graph | Provenance graphs deeply studied (CamFlow, SPADE, PASS, 20+ years). "Agent tool calls" is a thin re-framing. No standalone workload need. | Use provenance as substrate within Seed E (failure attribution) and Seed A (cache invalidation), not as independent contribution. |
| G | Agent-Aware CI/Test Cache | Direct overlap with Seed A — same mechanism (syscall-traced caching), same workload (edit-test loops), narrower scope (tests only vs arbitrary commands). | Merge into Seed A. |
| I | Multi-Agent Workspace Conflict Runtime | No public workload evidence. SWE-bench is single-agent. Multi-agent conflict traces do not exist in public data. Fabricated problem. | Defer until public multi-agent coding traces exist. |
| J | Agent Tool Scheduler under Contention | Generic resource scheduling (Kubernetes, cgroups). No agent-specific mechanism. No public contention traces. | Not replaced — problem is not agent-specific. |
| K | Agent Observability with Causal Replay | Overlaps E (causal attribution) + D (replay). No independent mechanism. | Subsumed by Seed E. |

## 6. Replacement Ideas + Verdicts

| ID | Name | Source | Verdict | Notes |
|----|------|--------|---------|-------|
| R1 | Agent Trace Interchange Format | founder_strategist | YELLOW | Schema/format papers are hard to publish at systems venues without a compelling systems mechanism. Risk of being an "OpenTelemetry-for-agents" spec paper. Useful as artifact, weak as ASPLOS paper. |
| R2 | Agent Run Delta Minimizer | founder_strategist | YELLOW | Delta debugging (Zeller 1999) + C-Reduce (2012) applied to agent trajectories. Interesting companion to E but depends on E's replay harness. Standalone publishability uncertain. |
| R3 | Tool-Use Contract Tests for Agents | founder_strategist | YELLOW | Property-based testing (QuickCheck) + sandbox policies applied to agent tools. More SE than systems. Better fit for ICSE/FSE than ASPLOS/SOSP. |
| R4 | Agent Partial-Progress Checkpoint Protocol | founder_strategist | RED | Temporal (2019), LangGraph checkpointing (2024) cover this space. Incremental over workflow engines. |
| R5 | Causal Flake Triage for Agent Loops | founder_strategist | YELLOW | Overlaps directly with Seed E. Merge into E rather than pursue independently. |

## 7. Mutations

- **A absorbed G and B's purity-classification analysis.** Seeds G and B were merged into A as design-space subsections rather than independent contributions.
- **E absorbed K and R5.** Causal replay/attribution and flake triage were merged into E's mechanism.
- **C downgraded to substrate role.** Provenance graph construction is used as a building block within E and A, not as a standalone contribution.
- **D narrowed to "agent-boundary replay."** Full deterministic replay (rr-class) was abandoned; the surviving claim is that agent-level replay (LLM cassettes + tool I/O recording) is sufficient for a useful class of debugging tasks, positioned as a supporting mechanism for E rather than independent.
- **F sharpened to exclude KV pinning/prefix caching.** The mechanism was explicitly scoped to agent lifecycle events (cancellation, priority, branch death) rather than cache management, avoiding overlap with vLLM/SGLang prefix caching work.

## 8. Top 20 Source Matrix Summary

| # | Title | Year | Source Type | Mechanism Overlap | Surviving Delta |
|---|-------|------|-------------|-------------------|-----------------|
| 1 | Bazel Remote Caching | 2015+ | Build system (Google) | Content-addressed action cache with declared inputs | Requires declared build rules; agents issue arbitrary commands with no manifest |
| 2 | BuildFS | 2023 | Conference paper (FAST) | eBPF-based file provenance for build caching | Targets build systems; does not handle non-build agent commands or trajectory-scoped invalidation |
| 3 | fabricate | 2009 | Open-source tool | ptrace-based auto-dependency detection for arbitrary commands | Targets static build workflows; no support for dynamic, LLM-generated command sequences |
| 4 | ReproZip | 2013/2016 | Conference paper (TaPP/USENIX) | ptrace-based provenance capture for reproducibility | Packages one computation for replay; does not do online caching or strict invalidation |
| 5 | CamFlow | 2017 | Conference paper (SoCC) | Whole-system provenance via LSM hooks | Captures file/network/process dependencies; does not model LLM decisions or agent trajectories |
| 6 | rr (Mozilla) | 2017 | Open-source tool | User-space deterministic record/replay | Instruction-level replay; far heavier than agent-boundary replay; does not model LLM nondeterminism |
| 7 | DeFlaker | 2018 | Conference paper (ICSE) | Flaky test detection via coverage diff across commits | Detects test flakiness only; does not attribute agent failures to model/env/tool causes |
| 8 | Orca | 2022 | Conference paper (OSDI) | Iteration-level scheduling for LLM serving | Optimizes generic serving throughput; does not consume agent lifecycle events |
| 9 | vLLM / PagedAttention | 2023 | Conference paper + open source | Continuous batching, memory management for LLM serving | No agent-state API; treats all requests as independent |
| 10 | SGLang | 2024 | Conference paper + open source | Structured LLM programs, RadixAttention prefix reuse | Structures programs but does not model agent branch death or tool-unblock priority |
| 11 | SWE-bench | 2023 | Benchmark (arXiv) | Evaluates agent trajectory pass/fail on GitHub issues | Coarse pass/fail evaluation; no runtime instrumentation or fault isolation |
| 12 | PASS (Provenance-Aware Storage) | 2006 | Conference paper (USENIX ATC) | File-system-level provenance tracking with lineage queries | Provenance for storage, not for agent-specific caching or attribution |
| 13 | SPADE | 2012 | Workshop paper (TaPP) | Cross-layer provenance graphs with pluggable collectors | Mature provenance middleware; agent workload is thin re-framing |
| 14 | Delta Debugging (Zeller) | 1999 | Conference paper (ESEC/FSE) | Automated failure minimization via input reduction | Minimizes inputs; does not minimize agent trajectories with LLM+tool interleaving |
| 15 | pytest-testmon | 2015+ | Open-source tool | Test selection based on coverage-mapped file changes | Skips unchanged tests; does not capture non-test commands or env/network dependencies |
| 16 | NixOS / Nix | 2004 | Conference paper + system | Content-addressed, provenance-tracked deterministic builds | Requires functional package model; agents do not operate in Nix's purity model |
| 17 | AgentBoard | 2024 | arXiv paper | Logs agent trajectories, categorizes failure modes visually | Categorizes from LLM logs; no OS-level instrumentation or causal replay |
| 18 | BuildXL (Microsoft) | 2019 (OSS) | Open-source build system | Process sandboxing, file-access monitoring, content fingerprints | Build engine with declared pip graph; no support for arbitrary agent-issued commands |
| 19 | OpenTelemetry | 2019 | Open standard + implementations | Distributed tracing with spans, metrics, logs | Observability traces; no causal dependencies, no counterfactual replay, no agent-specific semantics |
| 20 | CDE | 2011 | Conference paper (USENIX) | Syscall interposition to capture execution dependencies | Captures for portability/packaging; no online caching or agent-trajectory-scoped invalidation |

## 9. Workload Reality Summary

The workload auditor confirmed: Public SWE-agent logs show agents repeatedly executing `make` or `pytest` after minor edits, causing massive wall-clock overhead in edit-test loops. Thousands of publicly-available failed SWE-bench trajectories exist with unknown root causes — the failure-attribution problem is empirically grounded. However, the auditor flagged that tool execution latency (milliseconds for file reads, seconds for tests) is often dwarfed by LLM TTFT/TPOT (seconds to tens of seconds), meaning cache-based savings (Seeds A, B, G) may be marginal in end-to-end terms. Multi-agent contention (Seeds I, J) has no public workload evidence — SWE-bench is single-agent. The auditor's verdict: Seed E has the strongest workload grounding because the failed trajectories are public, abundant, and currently unattributed; Seed A has real signal but the magnitude of savings relative to LLM latency is unquantified.

## 10. Best Next 72h P0

**Seed E: Failure Attribution for Coding Agents.**

- **Hours 0–8:** Collect 50 failed SWE-bench Verified trajectories from public SWE-agent/OpenHands logs. Set up Docker replay environment pinned to the same base images. Verify that at least 30/50 failures reproduce when replayed with recorded LLM cassettes.
- **Hours 8–24:** Build minimal instrumentation: strace wrapper for tool calls (record file reads/writes, network, process spawns), LLM proxy that records/replays API responses, per-step filesystem diff logger. Integrate into SWE-agent's tool runner.
- **Hours 24–40:** Implement three perturbation operators: (a) flaky-test detector — re-run the failing test 5x with no code changes, flag nondeterministic outcomes; (b) network-mask — block all external network access, re-run from failure step; (c) oracle-edit substitution — at the step where the agent made its final edit, substitute the gold patch from SWE-bench, re-run tests.
- **Hours 40–56:** Run perturbation battery on 30 reproducible failures. For each failure, record which perturbation(s) change the outcome. Hand-label ground truth for 30 failures (model error / flaky test / env issue / dep drift / tool timeout).
- **Hours 56–68:** Compute attribution accuracy: precision and recall of each perturbation operator against hand-labeled ground truth. Measure replay fidelity (fraction of trajectories that reproduce). Measure wall-clock overhead of perturbation battery.
- **Hours 68–72:** Write up results. Key metrics: (1) replay fidelity rate, (2) attribution precision/recall, (3) distribution of root causes across the 30 failures, (4) comparison against naive baseline (attribute all failures to "model error").

**Go/no-go at hour 24:** If fewer than 15/50 trajectories reproduce under replay, the replay mechanism is too fragile and the P0 should pivot to measuring attribution from recorded traces without live replay (weaker but still publishable as a characterization study).

## 11. What Not To Do

1. **Do not build a standalone provenance graph system.** Provenance graphs are deeply studied (CamFlow, SPADE, PASS). "Agent provenance" as a standalone contribution will be dismissed as incremental re-framing. Use provenance as a building block within E or A, never as the paper's main contribution.

2. **Do not build a generic agent runtime or framework.** The killed list already flags this. LangGraph, CrewAI, AutoGen, and dozens of agent frameworks exist. A "better agent runtime" paper has no defensible mechanism delta at ASPLOS/SOSP.

3. **Do not pursue multi-agent workspace conflicts without public workload data.** No public traces of concurrent coding agents editing the same repository exist. Building infrastructure for a fabricated workload is not publishable.

4. **Do not write a benchmark-only or taxonomy-only paper.** The killed list flags "benchmark-only papers." Seed E's risk is degenerating into a failure-taxonomy paper (categorize agent failures into N buckets). The paper must demonstrate a *mechanism* — the counterfactual replay engine — not just a classification.

5. **Do not build KV-cache-level or serving-internal mechanisms.** The killed list explicitly flags KV transport, KV pinning, generic prefix cache/TTL, and GPU-KV-aware rollback. Seed F survives only because it operates at the agent-serving *interface* (lifecycle events), not inside the serving engine's cache layer.

6. **Do not pursue deterministic replay as a standalone paper.** rr (Mozilla), ReVirt, CRIU, and ReproZip cover the mechanism space. Agent-boundary replay (LLM cassettes + tool I/O) is useful engineering but not publishable at SOSP without a novel mechanism. Use replay as a substrate for Seed E, not as an independent contribution.

7. **Do not chase AMD/TPU kernel tuning or heterogeneous-accelerator papers as the main narrative.** The killed list flags this. Hardware expertise should support agent-infra stories (e.g., Seed F's model routing across GPU tiers), not dominate.

## 12. Integrity Check Answers

- **Did any reviewer use confidential/internal sources?** No. All cited prior art (Bazel, BuildFS, rr, ReproZip, CamFlow, SPADE, DeFlaker, Orca, vLLM, SGLang, SWE-bench, NixOS, fabricate, BuildXL, OpenTelemetry, CDE, PASS, AgentBoard, Delta Debugging, pytest-testmon) is publicly available via arXiv, conference proceedings, open-source repositories, or official documentation. No internal metrics, internal system names, or proprietary data were referenced.

- **Did the committee fabricate workload numbers?** No. The workload auditor referenced "public SWE-agent logs" and "thousands of publicly-available failed SWE-bench trajectories" without citing specific numbers. No reviewer fabricated throughput, latency, hit-rate, or cost figures. All quantitative claims (e.g., "40–80% waste" in Trial A) were framed as hypotheses to be validated in the P0, not as established facts.

- **Did any idea pass with only product-existence "prior art" rather than mechanism overlap?** No. Every prior-art citation includes specific mechanism overlap (e.g., "Bazel: content-addressed action cache with declared inputs" vs. "agents issue arbitrary commands without declared manifests"). Product-existence citations (e.g., "LangSmith exists") were flagged by the hostile reviewer and not accepted as sufficient kill evidence.

- **Are all primary kill citations verifiable in public databases?** Yes. All primary citations are verifiable: Bazel (open-source, bazel.build), BuildFS (FAST 2023 proceedings), fabricate (GitHub), ReproZip (USENIX TaPP 2013), CamFlow (SoCC 2017), rr (GitHub + 2017 paper), DeFlaker (ICSE 2018), Orca (OSDI 2022), vLLM (arXiv 2309.06180), SWE-bench (arXiv 2310.06770). Some reviewer year citations had minor discrepancies (e.g., DeFlaker cited as both 2014 and 2018) — the correct year is 2018 (ICSE).

- **Final verdict consistent with mechanism + workload + prior-art rule?** Yes. Seed E passed all three filters: (1) mechanism delta — counterfactual replay for causal blame separation is not covered by DeFlaker, SWE-bench, AgentBoard, or any prior system; (2) workload signal — thousands of failed SWE-bench trajectories with unknown root causes exist publicly; (3) prior-art delta — no prior system combines OS-level causal tracing with agent-level counterfactual replay. Seeds that failed any filter (C: no workload; I/J: no workload + no mechanism; B: no mechanism delta vs A) were killed or downgraded.



---

# ADDENDUM: Phase 9 Backtest Consensus

# Phase 9 — Backtest Consensus Matrix

_Started: 2026-05-29T09:49:38.533226+00:00_  _Finished: 2026-05-29T11:37:06.059214+00:00_

| Idea | Final | n_rounds | Round-by-round | Notes |
|---|---|---|---|---|
| A_agent_aware_ci_cache | **RED** | 5 | codex:RED → claude:YELLOW → gemini:GREEN → metacode:RED → claude-4-7:RED | verified_kills_total=17; recent_papers_total=73 |
| G | **RED** | 2 | codex:RED → claude:RED | verified_kills_total=7; recent_papers_total=0 |
| I | **YELLOW** | 2 | codex:YELLOW → claude:YELLOW | verified_kills_total=0; recent_papers_total=16 |

## Phase 9 final decision
**CONDITIONAL** — only YELLOW survivors; recommend source/trace audit before 72h P0.

---

# ADDENDUM: Phase 10 Fresh-Direction Backtest

# Phase 10 -- Fresh-Direction Backtest Consensus

_Started: 2026-05-29T11:37:06.246002+00:00_  _Finished: 2026-05-29T14:11:43.591142+00:00_

Total fresh ideas backtested: 12

| Idea | Title | Final | n_rounds | Verdict trajectory | verif/recent |
|---|---|---|---|---|---|
| IDEA_DET_8 | Determinism Bisect — Root-Cause Localization in Trace Diverg | **GREEN** | 2 | codex:GREEN -> claude:GREEN | verif=3 recent=50 |
| IDEA_HW_10 | Serving-Layer Feedback Loops for Agent Runtime Adaptation  ⭐ | **YELLOW** | 2 | codex:YELLOW -> claude:YELLOW | verif=1 recent=38 |
| IDEA_MA_4 | AgentMQ — Serving-Aware Message Queue, Cache-Affinity Routin | **RED** | 2 | codex:RED -> claude:RED | verif=6 recent=54 |
| IDEA_DET_1 | Bisimulation Replay — Equivalence Classes for Agent Traces | **YELLOW** | 2 | codex:YELLOW -> claude:YELLOW | verif=4 recent=50 |
| IDEA_DET_2 | Prompt-Git — Semantic Cache Invalidation Across Prompt Edits | **YELLOW** | 2 | codex:YELLOW -> claude:YELLOW | verif=6 recent=74 |
| IDEA_DET_3 | CAP-for-Agents — Consistency Model Across LLM ↔ Tool ↔ Files | **YELLOW** | 2 | codex:YELLOW -> claude:YELLOW | verif=6 recent=77 |
| IDEA_DET_4 | Agent JIT — Trace-Specialized Plan Compilation | **YELLOW** | 2 | codex:YELLOW -> claude:YELLOW | verif=6 recent=91 |
| IDEA_DET_5 | Provenance for Reasoning, Not Just I/O | **YELLOW** | 2 | codex:YELLOW -> claude:YELLOW | verif=8 recent=71 |
| IDEA_DET_6 | Long-Horizon Memory as Storage System (LSM-for-Agents) | **GREEN** | 3 | codex:YELLOW -> claude:GREEN -> gemini:GREEN | verif=5 recent=105 |
| IDEA_DET_7 | Speculative Agent State Machines — Dependency-Aware Speculat | **YELLOW** | 3 | codex:RED -> claude:YELLOW -> gemini:YELLOW | verif=0 recent=22 |
| IDEA_HW_1 | Heterogeneous Fleet Placement for Agent Reasoning Steps | **YELLOW** | 2 | codex:YELLOW -> claude:YELLOW | verif=0 recent=0 |
| IDEA_HW_2 | Online Runtime Learning for Agent Routing/Batching | **YELLOW** | 2 | codex:YELLOW -> claude:YELLOW | verif=0 recent=45 |

## Phase 10 final decision
- GREEN survivors: ['IDEA_DET_8', 'IDEA_DET_6']
- YELLOW survivors: ['IDEA_HW_10', 'IDEA_DET_1', 'IDEA_DET_2', 'IDEA_DET_3', 'IDEA_DET_4', 'IDEA_DET_5', 'IDEA_DET_7', 'IDEA_HW_1', 'IDEA_HW_2']

**FRESH GREEN IDEAS FOUND** — at least one fresh direction survives stable consensus. Combine with Phase 9 survivors for final ranking.

---

# ADDENDUM: Phase 11 Fresh-Direction Backtest

# Phase 11 -- Fresh-Direction Backtest Consensus

_Started: 2026-05-29T16:21:05.714460+00:00_  _Finished: 2026-05-29T17:13:21.709539+00:00_

Total fresh ideas backtested: 5

| Idea | Title | Final | n_rounds | Verdict trajectory | verif/recent |
|---|---|---|---|---|---|
| IDEA_RF_1 | Decoder Telemetry Sidechannel — A Wire-Format + Two Provably | **YELLOW** | 2 | codex:YELLOW -> claude:YELLOW | verif=1 recent=6 |
| IDEA_RF_2 | OpinionShift — Empirical Measurement of Cross-Boundary Incon | **YELLOW** | 2 | codex:YELLOW -> claude:YELLOW | verif=3 recent=2 |
| IDEA_RF_3 | PromptDelta — Provably-Sound Static Taint Analysis for LLM P | **YELLOW** | 2 | codex:YELLOW -> claude:YELLOW | verif=7 recent=25 |
| IDEA_RF_4 | AgentTraceStore — A Trace-Specialized Storage Format with Co | **GREEN** | 2 | codex:GREEN -> claude:GREEN | verif=2 recent=91 |
| IDEA_RF_5 | Trajectory Specialization with Provable Deopt — A Tracing JI | **YELLOW** | 2 | codex:YELLOW -> claude:YELLOW | verif=4 recent=82 |

## Phase 11 final decision
- GREEN survivors: ['IDEA_RF_4']
- YELLOW survivors: ['IDEA_RF_1', 'IDEA_RF_2', 'IDEA_RF_3', 'IDEA_RF_5']

**FRESH GREEN IDEAS FOUND** — at least one fresh direction survives stable consensus. Combine with Phase 9 survivors for final ranking.