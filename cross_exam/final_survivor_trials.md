# Final Survivor Trials
_Generated 2026-05-29T09:27:48.057244Z_

Candidates: R4_agent_partial_progress_checkpoint_protocol, A_agent_aware_ci_cache, R2, D, A


## R4_agent_partial_progress_checkpoint_protocol


#### Panelist: Mechanism Reviewer
4 skills discovered
4 skills discovered
### Mechanism Reviewer

**Top concern (specific, public-source-anchored):**  
The core idea—a typed checkpoint for coding-agent milestones (issue summary, diff, test results, failure diagnosis) used for cross-model resumption—is substantially anticipated by Anthropic’s 2025 “effective harnesses for long-running agents” pattern. That public engineering note describes an initializer agent that writes a `claude-progress.txt` file and a JSON feature list with pass/fail status, plus descriptive git commits. Later sessions read the progress file and git history to resume work incrementally. This covers: (1) persistent progress files, (2) structured test evidence (JSON pass/fail), (3) git diffs/commits as code state, and (4) multi-session resumption across context windows. The “surviving delta” claimed—formal schema vs ad-hoc files—is a packaging/label difference, not a mechanism difference. LangGraph (2024) provides automatic checkpointing with pluggable storage, time-travel, and fault tolerance at graph supersteps, and CrewAI (2024–2025) provides event-driven checkpointing on >100 event types with full runtime state and forking. The proposal’s stage transitions (issue understood, diff applied, tests run, failure diagnosed) are observable signals already used in those systems (task_completed events, graph supersteps, file writes). The mechanism of “discarding irrelevant trajectory noise” by feeding only distilled state is exactly Anthropic’s documented practice of avoiding raw transcript replay and using progress files instead. Without a novel protocol element (e.g., verifiable attestation of milestone correctness, or a cross-agent negotiation/validation step beyond static schema), this reads as schema standardization over existing harnesses.

**Verdict:** **RED** with 2-line justification  
Anthropic’s published 2025 harness already implements semantically-typed progress tracking (JSON feature list, git commits, progress files) for multi-session resumption, and LangGraph/CrewAI provide generic checkpoint/resume infrastructure. The proposal is a file format/engineering pattern, not a distinct mechanism; the surviving delta is labeling (“structured checkpoint”) rather than a new technical capability.

**One concrete experiment that would change your verdict:**  
Implement the checkpoint writer/consumer for two heterogeneous agents (e.g., SWE-agent and OpenHands) on SWE-bench Lite, and measure: (1) success rate when resuming from (A) raw transcript vs (B) structured checkpoint vs (C) git-diff-only, and (2) **cross-model resumption gain**: resume a task started by GPT-4 with Claude 3.5 Sonnet using only the checkpoint (no transcript). If (B) significantly outperforms (A) and (C) **specifically on cross-model handoff** (not same-model resume), and if ablating any checkpoint field (e.g., removing `prior_attempts` or `failure_state`) degrades performance >15%, that would demonstrate the schema carries non-obvious, mechanistic value beyond Anthropic’s ad-hoc files and generic checkpointing. A 72h P0 could run 50 tasks with 3 conditions each on Lite; if cross-model resume success improves >20% absolute over git-diff-only, verdict moves to YELLOW/GREEN.
### Mechanism Reviewer

**Top concern (specific, public-source-anchored):**  
The core idea—a typed checkpoint for coding-agent milestones (issue summary, diff, test results, failure diagnosis) used for cross-model resumption—is substantially anticipated by Anthropic’s 2025 “effective harnesses for long-running agents” pattern. That public engineering note describes an initializer agent that writes a `claude-progress.txt` file and a JSON feature list with pass/fail status, plus descriptive git commits. Later sessions read the progress file and git history to resume work incrementally. This covers: (1) persistent progress files, (2) structured test evidence (JSON pass/fail), (3) git diffs/commits as code state, and (4) multi-session resumption across context windows. The “surviving delta” claimed—formal schema vs ad-hoc files—is a packaging/label difference, not a mechanism difference. LangGraph (2024) provides automatic checkpointing with pluggable storage, time-travel, and fault tolerance at graph supersteps, and CrewAI (2024–2025) provides event-driven checkpointing on >100 event types with full runtime state and forking. The proposal’s stage transitions (issue understood, diff applied, tests run, failure diagnosed) are observable signals already used in those systems (task_completed events, graph supersteps, file writes). The mechanism of “discarding irrelevant trajectory noise” by feeding only distilled state is exactly Anthropic’s documented practice of avoiding raw transcript replay and using progress files instead. Without a novel protocol element (e.g., verifiable attestation of milestone correctness, or a cross-agent negotiation/validation step beyond static schema), this reads as schema standardization over existing harnesses.

**Verdict:** **RED** with 2-line justification  
Anthropic’s published 2025 harness already implements semantically-typed progress tracking (JSON feature list, git commits, progress files) for multi-session resumption, and LangGraph/CrewAI provide generic checkpoint/resume infrastructure. The proposal is a file format/engineering pattern, not a distinct mechanism; the surviving delta is labeling (“structured checkpoint”) rather than a new technical capability.

**One concrete experiment that would change your verdict:**  
Implement the checkpoint writer/consumer for two heterogeneous agents (e.g., SWE-agent and OpenHands) on SWE-bench Lite, and measure: (1) success rate when resuming from (A) raw transcript vs (B) structured checkpoint vs (C) git-diff-only, and (2) **cross-model resumption gain**: resume a task started by GPT-4 with Claude 3.5 Sonnet using only the checkpoint (no transcript). If (B) significantly outperforms (A) and (C) **specifically on cross-model handoff** (not same-model resume), and if ablating any checkpoint field (e.g., removing `prior_attempts` or `failure_state`) degrades performance >15%, that would demonstrate the schema carries non-obvious, mechanistic value beyond Anthropic’s ad-hoc files and generic checkpointing. A 72h P0 could run 50 tasks with 3 conditions each on Lite; if cross-model resume success improves >20% absolute over git-diff-only, verdict moves to YELLOW/GREEN.



#### Panelist: Workload Auditor
### Workload Auditor

**Top concern (specific, public-source-anchored)**
There is no standardized public workload for "mid-flight agent resumption," and evaluating a state-summarization format (schema vs. raw transcript) is fundamentally an NLP/prompt-engineering evaluation, not a systems problem. Existing public benchmarks (SWE-bench, WebArena) evaluate end-to-end trajectory success. Without a workload that stresses *infrastructure* (e.g., cluster throughput, memory swapping, or preemption overhead), this is just an ad-hoc context-compression strategy (as Anthropic's blog post demonstrates) rather than an ASPLOS/MLSys systems contribution. 

**Verdict: RED**
The workload does not exist, and the proposed mechanism evaluates prompt effectiveness (JSON vs. transcript) rather than system resource constraints. It lacks the infrastructure narrative required for your target venues.

**One concrete experiment that would change your verdict**
Pivot to a resource-scheduling workload: build a trace of 1,000 concurrent SWE-bench tasks and demonstrate a scheduler that uses this compact checkpoint protocol to preempt, suspend, and migrate agents across heterogeneous LLM serving tiers (e.g., cheap local models vs. expensive API calls) to optimize cluster throughput and reduce context-reprocessing (KV-cache) costs by X%, proving the checkpoint's value as a *systems* primitive rather than just a prompt format.



#### Panelist: Fact Checker
### Fact Checker

**Cited source verification:**

| # | Source | Status |
|---|--------|--------|
| 3.1 | LangGraph Checkpointing — repo URL, superstep checkpointing, pluggable backends (SQLite/Postgres), time-travel, pending-writes fault tolerance | **Verified.** Consistent with public docs and repo. |
| 3.2 | CrewAI Event-Driven Checkpointing — repo URL exists, basic checkpointing exists | **Partially verified.** The repo and general checkpointing capability are real. However, **"over 100 configurable trigger event types"** and **"forking for parallel exploration"** are **unverified, cannot kill** — I cannot confirm these specific claims from public sources. They read like feature-list inflation; CrewAI's checkpointing as of my knowledge is considerably simpler than described. The `from_checkpoint=` resume API exists in some form, but the sophistication level claimed here may conflate roadmap with shipped. |
| 3.3 | Anthropic Long-Running Agent Harness (2025) — URL, `claude-progress.txt`, JSON feature-list, initializer agent pattern | **Verified.** Real engineering blog post, description is accurate. |

**Top concern:** The surviving delta against Anthropic's harness (3.3) is paper-thin. The document itself admits this ("Narrow.") and then the text cuts off mid-sentence. Anthropic's pattern already does semantically-meaningful file-based checkpointing with typed progress (pass/fail per feature), git-commit-as-milestone, and multi-session resumption. The proposed "formalization" delta — wrapping this in a typed schema — is engineering polish, not a research contribution. A reviewer at SOSP/ASPLOS will read the Anthropic blog post, see the same core mechanism, and reject on novelty grounds. The schema itself (stage enum, diff, test evidence, failure state) is exactly what any competent engineer would design given the Anthropic pattern as a starting point.

**Secondary concern:** The proposed experiment (raw transcript vs. structured checkpoint vs. diff-only) tests a near-obvious hypothesis. Structured summaries outperforming raw transcripts is expected — the interesting research question would be *what minimal checkpoint representation suffices* or *whether checkpoints transfer across architecturally different models*, neither of which is foregrounded.

---

**Verdict: RED**

The most relevant prior art (Anthropic's harness) already implements the core mechanism in production. The surviving delta reduces to "typed schema vs. ad-hoc files" — a formalization gap, not a research gap. The CrewAI claims are partially inflated, which weakens the prior-art contrast that the idea depends on.

---

**One concrete experiment that would change my verdict:** Demonstrate that structured checkpoints enable *cross-model-family* resumption (e.g., Claude checkpoint resumed by a Llama-based agent, or vice versa) with measurably higher task-completion rates than within-family resumption via raw transcripts. If the schema acts as a *model-independent transfer protocol* — not just a cleaner state format — that's a genuine contribution no existing system claims. Run on SWE-bench Verified, 50+ instances, with at least 3 model families, and show the checkpoint schema closes >15% of the gap between "start fresh" and "same-model resume."



#### Panelist: Artifact Strategist
### Artifact Strategist
- **Top concern:** This is mostly a **schema/protocol artifact**, and public systems already cover the durable parts: LangGraph has persistent checkpoints/time travel, CrewAI has event-driven checkpoint/resume/forking, and Anthropic’s long-running-agent harness already recommends progress files + git history for cross-session coding-agent continuation. The remaining delta is “semantic coding milestone schema,” which is useful but may be too thin unless packaged as an interop runtime plus evidence that it beats transcripts across agents/models.

- **Verdict: YELLOW**
  Durable artifact potential exists if it becomes a **checkpoint interchange layer** for SWE-agent/OpenHands/aider/Codex-style agents: schema, adapters, replay/resume harness, and public trajectory corpus.
  Community pickup is uncertain because standards only spread when they remove real integration pain; a standalone checkpoint JSON format will likely be ignored.

- **One concrete experiment that would change my verdict:**  
  In 72h, implement checkpoint emit/consume adapters for **two public coding-agent frameworks** and run forced-resume trials on ~20 SWE-bench Lite/Verified tasks: raw transcript vs structured checkpoint vs diff-only, ideally with cross-model resume. If structured checkpoints improve solve rate by >10 percentage points or cut resume tokens/time by >30% without hurting correctness, I’d move this toward **GREEN** as a real agent-infra runtime artifact.



#### Panelist: Hostile Reviewer
### Hostile Reviewer — Seed R4: Agent Partial-Progress Checkpoint Protocol

**Top concern: This is a serialization format looking for a systems problem.**

The entire contribution reduces to: (1) a JSON schema with six typed stages, (2) a shim that emits checkpoints at heuristic trigger points, and (3) an A/B/C evaluation showing structured-context > raw-transcript > diff-only for resumption. Every piece of that is predictable engineering, not research. The proponent's own prior-art section admits the Anthropic overlap is "the most dangerous" and then the surviving delta boils down to "ours is formalized, theirs is ad-hoc." Formalization of an already-published, already-converged-upon industry practice is not a contribution at ASPLOS or SOSP — it's a blog post.

The deeper problem: the proposal assumes checkpoints are trustworthy by construction, which is false. A checkpoint that says `HYPOTHESIS_FORMED: "use async pattern"` after a model hallucinated a nonexistent API freezes a *wrong* reasoning path and forces the resuming agent onto it. The proponent never addresses checkpoint *validity* — when does encoded progress become encoded poison? That's where a real systems problem lives (verification, lightweight re-execution, provenance-based staleness detection), and it's entirely absent. Without it, the expected experimental result is tautological: of course distilled-and-correct context beats noisy context beats no context. The interesting regime — where checkpoints are *misleading* — is unexamined.

Additionally, "cross-model resumption" is undersold as a feature and underspecified as a mechanism. Different models have different tool-use grammars, different reasoning traces, different failure modes. A checkpoint that compresses Model A's trajectory into a structured summary and feeds it to Model B is implicitly assuming that Model B would have taken a compatible approach. When it wouldn't (different fix strategy, different file traversal order, different test selection), the checkpoint actively constrains the successor into a worse path than a fresh start. This interaction is where the real systems research lives, and the proposal doesn't touch it.

Finally, this trips the KILLED filter: "generic agent runtime." A checkpoint protocol for agent state management *is* agent runtime plumbing. The coding-agent specificity (stages named after SWE-bench phases) is cosmetic — swap the enum values and you have a generic agent state schema.

---

**Verdict: RED**

The core claim — structured checkpoints beat raw replay — is already practiced (Anthropic's published harness), expected (signal > noise is not a finding), and lacks a systems contribution suitable for ASPLOS/SOSP. This is one-off plumbing that every agent team independently converges on, formalized into a spec.

---

**One concrete experiment that would change my verdict:**

Demonstrate that **naive checkpointing actively hurts resumption** in a measurable fraction of cases (>15% of SWE-bench tasks) — specifically, cases where the checkpoint encodes a *wrong* hypothesis or misleading partial progress that traps the successor model. Then build a **checkpoint verification runtime** that detects stale/poisoned checkpoints via lightweight re-execution of the test evidence and provenance validation of the diff against current repo state, and show it recovers the benefit. That turns the contribution from "a JSON format" into "a system that knows when its own state is trustworthy" — which is a real systems primitive with teeth, connects to Seed E (failure attribution), and gives ASPLOS reviewers something to engage with beyond "yes, structured data is better than unstructured data."



#### Panelist: Prior-Art Killer
### Prior-Art Killer

- **Top concern:** **Anthropic Autonomous Coding Agent Demo / “Effective harnesses for long-running agents” (Anthropic, 2025).** Public quickstart: `anthropics/claude-quickstarts/autonomous-coding`, introduced Nov 2025.  
  This is not merely “Claude exists.” The overlap is mechanism-level: a fresh coding-agent session resumes from persistent semantic artifacts: `feature_list.json` as structured test/task state, `claude-progress.txt` as progress notes, git commits/logs as recoverable checkpoints, `init.sh` as environment setup, and a continuation prompt that mandates reading those artifacts, verifying previously passing tests, implementing one feature, updating pass/fail state only after browser evidence, then committing and writing progress notes.

- **Why it kills:** R4’s claimed novelty is “discard transcript noise, preserve actionable milestones, resume across context/model sessions.” Anthropic’s public pattern already does that with coding-specific semantic state: requirements, current task status, verified test evidence, git-diff/checkpoint history, prior issues, and next-work guidance. The proposed formal schema is cleaner, but formalization alone is not enough for ASPLOS/MLSys/SOSP novelty unless it produces a clearly stronger protocol or evaluation result.

- **Product vs mechanism distinction:** LangGraph/CrewAI are product-level checkpoint overlaps unless they encode coding-task semantics. Anthropic is the dangerous one because the public mechanism itself is a semantic coding-agent checkpoint protocol, even if implemented as files + git rather than a named schema.

**Verdict: RED**

The core R4 claim is already substantially anticipated by Anthropic 2025’s public long-running coding-agent harness.  
Survival requires reframing from “semantic checkpoints enable resumption” to “this specific schema/protocol measurably beats Anthropic-style file+git semantic state under controlled interruptions and cross-model transfer.”

**Experiment that could change verdict**

Run a forced-interruption benchmark on SWE-bench Lite or real GitHub issues comparing: raw transcript, git-diff-only, Anthropic-style baseline (`progress.txt` + `tests.json/feature_list.json` + git log + setup script), and R4 typed checkpoint. Verdict improves only if R4 significantly beats the Anthropic baseline on resume success, time-to-fix, regression rate, and token/tool cost, especially under cross-model resume.



## A_agent_aware_ci_cache


#### Panelist: Mechanism Reviewer
4 skills discovered
4 skills discovered
### Mechanism Reviewer

#### Top concern (specific, public-source-anchored)

**Mechanism is not distinct from prior art at the syscall-provenance level.**  
The core of Idea A — “intercept every command, trace file/env/network syscalls, build a content-addressed provenance key from files read, and invalidate/replay based on that provenance” — is precisely the mechanism described in:

* **Riker** (Curtsinger & Barowy, USENIX ATC 2022). Uses **ptrace** to intercept file-system syscalls during builds, automatically discovers true dependencies, and performs correct incremental rebuilds without declared manifests.  
  *Citation:* https://www.usenix.org/conference/atc22/presentation/curtsinger  
  *Overlap:* Riker’s provenance records are built from traced `open/read/write` sets and used for invalidation. Paper explicitly targets “simple specifications” (i.e., arbitrary commands) and demonstrates wrapping Make, but the tracing/invalidation mechanism is general to any command invocation.

* **BuildXL** (Microsoft Research). Uses Detours / sandboxing to monitor file accesses, records observed inputs/outputs per tool invocation, and caches results content-addressably for reuse.  
  *Citation:* “BuildXL: A Build Accelerator” https://www.microsoft.com/en-us/research/publication/buildxl-a-build-accelerator/ and open-source repo https://github.com/microsoft/BuildXL  
  *Overlap:* BuildXL’s “fingerprint” is `hash(tool + args + content_hash(inputs))` with dynamic discovery via syscall interception — the same provenance-key construction as Idea A. It caches arbitrary tools (compilers, tests, scripts) and replays outputs on cache hit.

* **ReproZip** (Chirigati et al., OSDI 2016). Uses **ptrace** to capture the complete provenance of arbitrary command executions (files read/written, env vars, command line) for reproducibility packing.  
  *Citation:* https://www.usenix.org/system/files/conference/osdi16/osdi16-chirigati.pdf and https://doi.org/10.1145/2931088.2931089  
  *Overlap:* ReproZip constructs a provenance graph from traced syscalls for *any* command line (not just builds). It demonstrates replay of executions from captured inputs — mechanism identical to “trace → provenance key → replay”.

* **Parrot** (Thain & Livny, CCGrid 2003) and **Tup** (Shalnor). Parrot interposes on syscalls via ptrace to record dependencies and enable reproducible execution; Tup uses a FUSE monitor or LD_PRELOAD to observe file accesses and incrementally rebuild.  
  *Citations:* Parrot: https://ccl.cse.nd.edu/research/papers/parrot-ccgrid2003.pdf ; Tup: https://gittup.org/tup/  
  *Overlap:* Both establish that syscall-interposition for dependency discovery and incremental/replay execution is well-trodden.

**Engineering delta vs mechanism delta:**  
Idea A’s stated novelties are: (1) target “coding-agent commands” rather than Make, (2) eBPF instead of ptrace for <5% overhead, (3) content-addressed replay of stdout/stderr/files.  
- (1) Riker, ReproZip, BuildXL, and Parrot already handle arbitrary commands; BuildXL explicitly caches tests and scripts in CI. “Agent” is a label, not a mechanism.  
- (2) eBPF vs ptrace is an implementation choice for lower overhead, not a new mechanism for provenance-based caching. BuildXL already achieves low overhead via Detours; Riker acknowledges ptrace overhead and discusses alternatives.  
- (3) ReproZip packs outputs for replay; BuildXL stores and replays cached outputs. Content-addressed storage is standard (Nix, CAS).

**Additional correctness/measurement concerns from public sources:**  
- **Network & non-determinism:** ReproZip’s paper (§4.3) notes that network accesses, timestamps, PIDs, and `/dev/urandom` break deterministic replay; their solution is to mark such runs “non-reproducible.” Idea A’s “conservative non-cacheable” default for network will classify many agent tool calls (package installs, API fetches, git operations) as uncacheable, sharply limiting hit rate in real edit-test loops.  
- **Directory scans:** Riker (§3.2) details the complexity of correctly invalidating on `readdir` and glob patterns. Idea A mentions this but inherits the same unsolved edge cases.  
- **Overhead reality:** Riker reports 20–50% ptrace overhead on syscall-heavy workloads. eBPF reduces overhead but still requires per-syscall processing and hashing of file contents on every run to construct the key — hashing alone can dominate for large test data. BuildXL mitigates this with in-kernel filters and incremental hashing; Idea A proposes no such optimization.  
- **Cache hit rate in agent loops:** Agent edit-test cycles typically touch source files that tests read. Strict content-hash invalidation means any edit to a source file invalidates all tests that transitively read it — which is often the entire test suite. Prior CI-cache studies (e.g., Bazel remote cache analyses, sccache reports) show hit rates collapse when working sets change frequently. No public data shows 40–80% waste is recoverable via syscall caching alone for interactive agent loops.

**Implementable?**  
Yes. A 72-hour P0 can build a ptrace or eBPF tracer for `openat/read/write/execve`, hash accessed files, store outputs in a CAS, and replay. Tools exist: `bpftrace` scripts, `libbpf`, or `strace -f -e trace=file`. Integration as a wrapper around the agent’s shell executor is straightforward.

**Measurable?**  
Yes. Metrics: cache hit rate, wall-clock time saved per edit-test iteration, tracer overhead (% slowdown on cold runs), false invalidation rate, and correctness (replay outputs identical to live run). Can be measured on SWE-bench or similar public agent benchmarks.

**Distinct from prior art at mechanism level?**  
No. The mechanism — dynamic syscall-traced provenance → content-hash key → cache/replay with strict invalidation — is the core contribution of Riker and BuildXL, with earlier provenance capture in ReproZip and Parrot. Changing the workload label to “coding agents” and the tracer from ptrace to eBPF does not create a distinct mechanism.

#### Verdict: **RED** with 2-line justification

Mechanism is implementable and measurable, but it is not distinct from prior art: Riker (ATC’22), BuildXL, and ReproZip already define syscall-interposition provenance, content-addressed keys, and output replay for arbitrary commands. eBPF and “agent commands” are engineering/label deltas, not a new mechanism.

#### One concrete experiment that would change your verdict

**72-hour P0:** Implement an eBPF-based tracer + CAS replay wrapper and run it on **10 public SWE-bench Lite tasks** using a publicly available coding agent (e.g., SWE-agent or OpenHands) with its default edit-test loop. Measure: (a) end-to-end time saved vs uncached baseline, (b) cache hit rate per command type (tests, linters, type-checkers), (c) tracer overhead on cold runs, (d) correctness by diffing replayed vs live outputs. **Simultaneously run Riker** on the same tasks (wrapping the agent’s shell with `rkr`).  

**Verdict-changing outcome:** If your prototype achieves **>30% wall-clock reduction** on the full agent loop with **<5% cold-run overhead** and **Riker either (i) cannot handle the workload without Makefiles, or (ii) achieves <10% reduction due to ptrace overhead or inability to cache non-build commands**, that would demonstrate a mechanism-level advantage (eBPF + arbitrary-command replay) beyond prior art and move the verdict to **YELLOW**. If hit rates are <15% because strict invalidation and network/time non-determinism dominate, or Riker matches performance, the RED stands.
### Mechanism Reviewer

#### Top concern (specific, public-source-anchored)

**Mechanism is not distinct from prior art at the syscall-provenance level.**  
The core of Idea A — “intercept every command, trace file/env/network syscalls, build a content-addressed provenance key from files read, and invalidate/replay based on that provenance” — is precisely the mechanism described in:

* **Riker** (Curtsinger & Barowy, USENIX ATC 2022). Uses **ptrace** to intercept file-system syscalls during builds, automatically discovers true dependencies, and performs correct incremental rebuilds without declared manifests.  
  *Citation:* https://www.usenix.org/conference/atc22/presentation/curtsinger  
  *Overlap:* Riker’s provenance records are built from traced `open/read/write` sets and used for invalidation. Paper explicitly targets “simple specifications” (i.e., arbitrary commands) and demonstrates wrapping Make, but the tracing/invalidation mechanism is general to any command invocation.

* **BuildXL** (Microsoft Research). Uses Detours / sandboxing to monitor file accesses, records observed inputs/outputs per tool invocation, and caches results content-addressably for reuse.  
  *Citation:* “BuildXL: A Build Accelerator” https://www.microsoft.com/en-us/research/publication/buildxl-a-build-accelerator/ and open-source repo https://github.com/microsoft/BuildXL  
  *Overlap:* BuildXL’s “fingerprint” is `hash(tool + args + content_hash(inputs))` with dynamic discovery via syscall interception — the same provenance-key construction as Idea A. It caches arbitrary tools (compilers, tests, scripts) and replays outputs on cache hit.

* **ReproZip** (Chirigati et al., OSDI 2016). Uses **ptrace** to capture the complete provenance of arbitrary command executions (files read/written, env vars, command line) for reproducibility packing.  
  *Citation:* https://www.usenix.org/system/files/conference/osdi16/osdi16-chirigati.pdf and https://doi.org/10.1145/2931088.2931089  
  *Overlap:* ReproZip constructs a provenance graph from traced syscalls for *any* command line (not just builds). It demonstrates replay of executions from captured inputs — mechanism identical to “trace → provenance key → replay”.

* **Parrot** (Thain & Livny, CCGrid 2003) and **Tup** (Shalnor). Parrot interposes on syscalls via ptrace to record dependencies and enable reproducible execution; Tup uses a FUSE monitor or LD_PRELOAD to observe file accesses and incrementally rebuild.  
  *Citations:* Parrot: https://ccl.cse.nd.edu/research/papers/parrot-ccgrid2003.pdf ; Tup: https://gittup.org/tup/  
  *Overlap:* Both establish that syscall-interposition for dependency discovery and incremental/replay execution is well-trodden.

**Engineering delta vs mechanism delta:**  
Idea A’s stated novelties are: (1) target “coding-agent commands” rather than Make, (2) eBPF instead of ptrace for <5% overhead, (3) content-addressed replay of stdout/stderr/files.  
- (1) Riker, ReproZip, BuildXL, and Parrot already handle arbitrary commands; BuildXL explicitly caches tests and scripts in CI. “Agent” is a label, not a mechanism.  
- (2) eBPF vs ptrace is an implementation choice for lower overhead, not a new mechanism for provenance-based caching. BuildXL already achieves low overhead via Detours; Riker acknowledges ptrace overhead and discusses alternatives.  
- (3) ReproZip packs outputs for replay; BuildXL stores and replays cached outputs. Content-addressed storage is standard (Nix, CAS).

**Additional correctness/measurement concerns from public sources:**  
- **Network & non-determinism:** ReproZip’s paper (§4.3) notes that network accesses, timestamps, PIDs, and `/dev/urandom` break deterministic replay; their solution is to mark such runs “non-reproducible.” Idea A’s “conservative non-cacheable” default for network will classify many agent tool calls (package installs, API fetches, git operations) as uncacheable, sharply limiting hit rate in real edit-test loops.  
- **Directory scans:** Riker (§3.2) details the complexity of correctly invalidating on `readdir` and glob patterns. Idea A mentions this but inherits the same unsolved edge cases.  
- **Overhead reality:** Riker reports 20–50% ptrace overhead on syscall-heavy workloads. eBPF reduces overhead but still requires per-syscall processing and hashing of file contents on every run to construct the key — hashing alone can dominate for large test data. BuildXL mitigates this with in-kernel filters and incremental hashing; Idea A proposes no such optimization.  
- **Cache hit rate in agent loops:** Agent edit-test cycles typically touch source files that tests read. Strict content-hash invalidation means any edit to a source file invalidates all tests that transitively read it — which is often the entire test suite. Prior CI-cache studies (e.g., Bazel remote cache analyses, sccache reports) show hit rates collapse when working sets change frequently. No public data shows 40–80% waste is recoverable via syscall caching alone for interactive agent loops.

**Implementable?**  
Yes. A 72-hour P0 can build a ptrace or eBPF tracer for `openat/read/write/execve`, hash accessed files, store outputs in a CAS, and replay. Tools exist: `bpftrace` scripts, `libbpf`, or `strace -f -e trace=file`. Integration as a wrapper around the agent’s shell executor is straightforward.

**Measurable?**  
Yes. Metrics: cache hit rate, wall-clock time saved per edit-test iteration, tracer overhead (% slowdown on cold runs), false invalidation rate, and correctness (replay outputs identical to live run). Can be measured on SWE-bench or similar public agent benchmarks.

**Distinct from prior art at mechanism level?**  
No. The mechanism — dynamic syscall-traced provenance → content-hash key → cache/replay with strict invalidation — is the core contribution of Riker and BuildXL, with earlier provenance capture in ReproZip and Parrot. Changing the workload label to “coding agents” and the tracer from ptrace to eBPF does not create a distinct mechanism.

#### Verdict: **RED** with 2-line justification

Mechanism is implementable and measurable, but it is not distinct from prior art: Riker (ATC’22), BuildXL, and ReproZip already define syscall-interposition provenance, content-addressed keys, and output replay for arbitrary commands. eBPF and “agent commands” are engineering/label deltas, not a new mechanism.

#### One concrete experiment that would change your verdict

**72-hour P0:** Implement an eBPF-based tracer + CAS replay wrapper and run it on **10 public SWE-bench Lite tasks** using a publicly available coding agent (e.g., SWE-agent or OpenHands) with its default edit-test loop. Measure: (a) end-to-end time saved vs uncached baseline, (b) cache hit rate per command type (tests, linters, type-checkers), (c) tracer overhead on cold runs, (d) correctness by diffing replayed vs live outputs. **Simultaneously run Riker** on the same tasks (wrapping the agent’s shell with `rkr`).  

**Verdict-changing outcome:** If your prototype achieves **>30% wall-clock reduction** on the full agent loop with **<5% cold-run overhead** and **Riker either (i) cannot handle the workload without Makefiles, or (ii) achieves <10% reduction due to ptrace overhead or inability to cache non-build commands**, that would demonstrate a mechanism-level advantage (eBPF + arbitrary-command replay) beyond prior art and move the verdict to **YELLOW**. If hit rates are <15% because strict invalidation and network/time non-determinism dominate, or Riker matches performance, the RED stands.



#### Panelist: Fact Checker
### Fact Checker

**Top concern:** The sharp claim — "40–80% of edit-test loop time is wasted re-running commands whose inputs have not changed" — is **unverified, cannot kill**. No published study measures tool-call redundancy rates for coding agents (SWE-Agent, OpenHands, Devin, etc.). SWE-bench papers report task completion rates, not execution-time breakdowns. This number is the entire value proposition; if actual redundancy is 10–15% (plausible if most wall-clock is LLM inference, not tool execution), the cache yields marginal benefit for significant complexity.

**Cited prior art check:**
- **Riker — Curtsinger & Barowy, USENIX ATC 2022:** **Verified.** Correct authors, correct venue, correct year. Mechanism description (ptrace-based syscall interception for automatic dependency discovery in Make builds) is accurate. Note: the document is truncated after entry 3.1; entries 3.2–3.4+ are missing, so I cannot verify the remaining >=3 prior art claims.
- **eBPF overhead "<5%" vs ptrace "20–50%":** Directionally correct (eBPF tracing is cheaper than ptrace), but the specific numbers are approximations without a single authoritative source for this exact use case. Ptrace overhead is highly workload-dependent; 20–50% for syscall-heavy workloads is on the high but defensible end.
- **Linux ≥5.8 for eBPF:** Reasonable — `bpf_ringbuf` (needed for efficient event streaming) landed in 5.8. Core eBPF is older.

**Uncited but critical prior art I can verify exists:**
- **BuildXL (Microsoft, open-sourced 2019):** Sandboxed process execution with file-access monitoring (Detours on Windows, interposition on Linux) for content-addressed caching of arbitrary build commands. Very close mechanism overlap.
- **fabricate (older than Riker):** Python build tool using strace for auto-dependency discovery — same core idea, predates Riker by years.
- **tup:** FUSE-based dependency tracking for builds.

These strengthen the "well-trodden mechanism" concern but also confirm the technical feasibility.

**Verdict: YELLOW**
The one verifiable citation (Riker) checks out, and the mechanism is technically sound. But the core value proposition depends on an unmeasured quantity (agent tool-call redundancy rate), and the prior art section is incomplete — I cannot assess whether the full set of >=4 entries is accurate or whether the surviving deltas hold up against BuildXL-class systems that already cache arbitrary sandboxed commands.

**One concrete experiment that would change my verdict:**
Instrument an unmodified SWE-Agent or OpenHands agent on 50 SWE-bench tasks: log every shell command with wall-clock time, and retroactively compute what fraction of (command, input-hash) pairs are exact repeats of earlier invocations in the same task. If redundant execution is >30% of total tool-call wall-clock time (not just count), verdict moves to GREEN. If <15%, or if LLM inference dominates total time by 5x+, verdict moves to RED — the cache solves a non-bottleneck.



#### Panelist: Workload Auditor
### Workload Auditor: Idea A (Agent-Aware CI Cache)

#### Top Concern: The "Agent" Novelty vs. Incremental Build Prior Art
The core mechanism—intercepting syscalls (via `ptrace` or `eBPF`) to dynamically discover dependencies for caching—is the central contribution of **Riker (USENIX ATC '22)** and **DeX (SOSP '17)**. To be viable for ASPLOS/SOSP, you must prove that coding agents exhibit a **repetitive exploratory footprint** that is qualitatively different from human incremental builds. If an agent simply behaves like a fast human running `pytest`, this is a "Riker for Agents" paper, which may be seen as incremental.

#### Verdict: YELLOW
**Justification:** The technology (syscall-to-provenance) is mature; the workload (agent redundancy) is suspected but not empirically "famous." You are betting that agentic workflows are uniquely redundant in ways that justify a specialized, low-overhead eBPF runtime over existing build-system caches.

#### Falsifiable Workload Signal
A "falsifiable workload signal" would be a quantitative measure of **Transitive Input Redundancy (TIR)**.
*   **Signal:** Compute the SHA256 of the *entire* set of files read by a command (the "observed input") for every command in a public agent trajectory (e.g., SWE-bench logs from OpenHands or SWE-agent).
*   **Falsification:** If the TIR is low—meaning agents rarely run the same command on the same input state twice—then the cache is useless.

#### Concrete 72h "P0" Experiment
**"The Redundancy Audit":** 
1.  Download 100 successful and 100 failed trajectory logs from the [OpenHands/SWE-bench leaderboard](https://github.com/All-Hands-AI/OpenHands).
2.  For each command executed (e.g., `python -m pytest...`), simulate a provenance-based cache hit by checking if the project state (files/env) for that specific command's *discovered* dependencies was identical to any previous turn in that trajectory.
3.  **The Goal:** Calculate the % of total wall-clock time spent on "Redundant Compute." If this number is **>30%**, you have a "GREEN" workload. If it is **<10%**, the idea is KILLED as the agent's edit-loop is too linear to benefit from caching.



#### Panelist: Hostile Reviewer
### Hostile Reviewer — Idea A: Agent-Aware CI Cache

**Top concern: This is Microsoft BuildXL (open-sourced 2019) with "agent" in the title.**

BuildXL uses Detours (Windows) / ptrace+eBPF (Linux) to sandbox arbitrary process execution, tracks all file reads/writes/env accesses via syscall interception, constructs content-addressed fingerprints from `hash(tool + args + input_file_hashes + env_vars)`, and replays cached outputs on hit — including stdout, stderr, exit code, and written files. It handles arbitrary processes, not just builds. This is *the same system you described*, component by component. Riker (ATC '22) is the academic version of the same idea. Bazel's action cache is the declared-dependency variant. Your proposal acknowledges Riker's mechanism is "nearly identical" and then claims the delta is "arbitrary commands + eBPF" — but BuildXL already does arbitrary commands, and eBPF-over-ptrace is an engineering optimization, not a research contribution.

The fatal problem: your proposal explicitly states **"No agent code changes required."** This means the agent is not a participant in the caching protocol. It doesn't inform the cache, reason about cache state, or exploit trajectory structure. The system is agent-agnostic by design. Rename "agent" to "developer" or "CI runner" and nothing changes. An ASPLOS reviewer will see a BuildXL reimplementation deployed under a new workload and ask where the novelty is.

The 40–80% waste claim is uncited. On what agent, what repo, what task distribution? Without this, the motivation is a guess.

---

**Verdict: RED**

The core mechanism (syscall-traced, content-addressed command cache with provenance-based invalidation) has near-identical public prior art in BuildXL, Riker, and Bazel's action cache. The "agent-aware" qualifier is unsupported — the design is explicitly agent-agnostic. This is deployment of known systems techniques, not a research contribution at ASPLOS/SOSP.

---

**One concrete experiment that would change my verdict:**

Instrument SWE-bench Verified runs (public benchmark, 500 tasks) under two coding agents (e.g., SWE-agent + Moatless Tools). Log every command invocation with its wall-clock time and actual file dependencies (use `strace` — you already need it). Compute the *oracle cache hit rate* (what a perfect BuildXL-style cache would achieve) versus an *agent-trajectory-aware cache* that exploits the LLM's edit predictions to speculatively pre-hash likely-changed files and pre-invalidate/pre-warm entries *before* the command is issued. If the trajectory-aware design achieves measurably higher effective throughput (not just hit rate — actual wall-clock savings including cache-check overhead) than the trajectory-unaware BuildXL baseline, you have evidence that agent structure creates a *new* caching problem. If oracle-BuildXL already captures 95%+ of the savings, this idea is dead — you're reimplementing solved infrastructure.



#### Panelist: Artifact Strategist
### Artifact Strategist
- Top concern: The artifact risks being perceived as “Riker/ReproZip for agent shells” rather than a new durable runtime. Riker already shows syscall-derived dependencies for correct incremental execution in builds, and ReproZip already captures command provenance across files/env/system interactions for reproducibility. Meanwhile, durable adoption in this space tends to concentrate around ecosystem-native caches like Bazel remote caching, Nix, ccache/sccache, Gradle, etc. The missing artifact wedge is not “can we trace commands,” but “can this become the default reusable execution layer for coding-agent edit-test loops despite eBPF privileges, language/runtime nondeterminism, and existing build caches.”

- Verdict: **YELLOW**
  
  There is a plausible durable artifact if it ships as an agent-runtime component: a transparent shell executor with provenance records, replay, invalidation, and a public trace corpus from SWE-bench/OpenHands/SWE-agent style workflows. But the current form is too close to prior provenance/caching systems unless the artifact proves agent-specific reuse patterns that existing CI/build caches do not capture.

- One concrete experiment that would change my verdict:
  
  In 72h, build a minimal wrapper and run it on public coding-agent trajectories across 10-20 real repos, covering `pytest`, `npm test`, `tsc`, `mypy`, `ruff`, `go test`, etc. Report: cache hit rate after agent edits, wall-clock savings versus baseline and versus native caches where available, false-hit rate verified by periodic full reruns, and install friction. If it shows >30% median edit-test loop speedup with zero stale replays and no repo-specific config, I would move this to **GREEN** as a durable agent-infra runtime artifact.



#### Panelist: Prior-Art Killer
### Prior-Art Killer
- **Top concern:** The core mechanism is already public: **Fabricate, 2009** and **Rattle, Mitchell 2019** trace system-command file reads/writes, hash inputs/outputs, skip unchanged commands, and in Rattle’s case copy/replay outputs from cache. **Riker, Curtsinger & Barowy 2022** then gives the academic version for Make using syscall tracing for always-correct dependency discovery/invalidation.

This is not killed by “CI cache products exist” or “Bazel/Nix/ccache exist.” Those are mostly declared-input or domain-specific product/category overlaps. It is killed because Fabricate/Rattle/Riker overlap the proposed **mechanism**: dynamic command provenance from observed file access plus strict invalidation and output reuse.

- **Verdict: RED**

The surviving delta is mostly “for coding agents” plus eBPF and agent-shell integration. That is likely systems-engineering novelty, not enough for ASPLOS/MLSys/SOSP unless the paper’s actual contribution is a new correctness model or agent-specific scheduler/interface that old traced build systems cannot express.

- **One concrete experiment that would change verdict:** Build a 72h prototype and compare against Rattle/Fabricate-style traced command caching on real coding-agent edit-test loops. To move to YELLOW, show a workload where agent-specific properties materially change the mechanism: e.g. mixed shell/test/browser/package-manager/tool calls, env/readdir/network nondeterminism, concurrent agent edits, and partial workspace mutation where old build-cache semantics either produce false hits, excessive misses, or cannot safely replay.



## R2


#### Panelist: Fact Checker
### Fact Checker

**All four citations verified cleanly:**

| Citation | Year | Venue | Status |
|---|---|---|---|
| Delta Debugging (Zeller & Hildebrandt) | 1999 ESEC/FSE, 2002 IEEE TSE | Correct | Verified |
| C-Reduce (Regehr et al.) | 2012 PLDI | Correct | Verified |
| rr (O'Callahan et al.) | 2017 USENIX ATC | Correct | Verified |
| Perses (Sun et al.) | 2018 ICSE | Correct, repo at uw-pluverse/perses | Verified |

Pernosco as commercial rr descendant: verified. `pyrsistent` and `bcc` (BPF Compiler Collection): real, public libraries.

**Top concern (public-source-anchored):** The core contribution is applying ddmin — a 25-year-old, extremely well-understood technique — to agent traces. The "surviving delta" arguments claim novelty from heterogeneous multi-modal traces and cross-file dependency graphs, but delta debugging has already been extended to complex structured inputs (Perses for ASTs, HDD for hierarchical inputs by Misherghi & Su, PLDI 2006). A venue like ASPLOS/SOSP will ask: is the dependency graph construction across tool calls genuinely hard, or is it straightforward engineering over an existing agent framework's structured logs? The proposal doesn't cite HDD (Hierarchical Delta Debugging), which is the most directly overlapping extension of ddmin to structured/tree-shaped inputs — a reviewer will notice that gap.

**Verdict: GREEN** — all facts verified, no fabrications, mechanism is coherent and implementable. The missing HDD citation is a gap but not a factual error in what's stated.

**One concrete experiment that would change my verdict:** Run flat ddmin (no dependency graph) on 50 SWE-bench failed trajectories from OpenHands/SWE-agent public logs and measure reduction ratio and replay count vs. dependency-aware hierarchical reduction. If flat ddmin achieves comparable minimization within 2x replays, the dependency graph is engineering polish, not a research contribution — verdict drops to YELLOW (technically correct but thin novelty).



#### Panelist: Mechanism Reviewer
4 skills discovered
4 skills discovered
### Mechanism Reviewer

- **Top concern (specific, public-source-anchored)**  
The proposal composes well-known pieces rather than a new mechanism. **Delta Debugging** (Zeller & Hildebrandt, “Simplifying and Isolating Failure-Inducing Input”, 1999/2002, https://www.cs.purdue.edu/homes/xyzhang/fall07/Papers/delta-debugging.pdf) gives the core ddmin subset-testing algorithm. **Hierarchical Delta Debugging** (Misherghi & Su, “HDD: Hierarchical Delta Debugging”, ICSE 2006, https://www.cs.ucdavis.edu/~su/publications/icse06.pdf) already applies delta debugging to tree-structured inputs with pruning. **C-Reduce** (Regehr et al., 2012, https://github.com/csmith-project/creduce ; PLDI paper “Test-Case Reduction for C Compiler Bugs”) and **Perses** (Sun et al., 2018, https://github.com/uw-pluverse/perses ; ICSE 2018 “Perses: Syntax-Guided Program Reduction”, https://dl.acm.org/doi/10.1145/3180155.3180236) implement multi-pass minimization including syntax-guided file reduction—exactly Phase 3. **ReproZip** (2013/2014, https://reprozip.readthedocs.io/ ; DOI 10.1145/2593882.2593904) records syscalls/ptrace, file dependencies, env vars, and packages them for deterministic replay, matching the recording/replay substrate (syscall interception, file provenance, containerized replay). **rr** (Mozilla, 2017, https://rr-project.org/ ; USENIX ATC 2017 “Engineering Record And Replay For Deployability”, https://www.usenix.org/system/files/conference/atc17/atc17-o_callahan.pdf) provides low-level deterministic replay with reverse execution. **Hypothesis** (2015–, https://github.com/HypothesisWorks/hypothesis) “shrinks” failing examples via automated minimization, the same conceptual goal for sequences.

**Overlap:**  
* Dependency graph pruning + ddmin = HDD + program slicing for test reduction (known).  
* File/Env capture + replay = ReproZip/rr.  
* Syntax-guided file minimization = Perses/C-Reduce passes.  
* Failure minimization = Hypothesis shrinking.

**Surviving delta claimed:** heterogeneous multi-modal agent traces (tool calls + file trees + env + LLM I/O) with cross-modality dependencies. That is an **application domain** (agent trajectories from SWE-agent/OpenHands) rather than a new primitive. The mechanism does not specify a novel graph algorithm, replay technique, or handling of LLM non-determinism beyond “already logged”.  

**Killed-seed collision:** The output includes “a provenance report mapping removed steps to dependency reasons”. This is **Failure Attribution for Coding Agents** (Seed E), which is explicitly listed under **KILLED / HIGHLY SUSPECT**: “Attribute failure to model / tool / flaky test / env / dep / network.” The trial also overlaps **Seed K** (“Agent Observability with Causal Replay – Causal instrumentation + replay/attribution mechanism (not dashboard)”).  

**Hardware narrative:** The context emphasizes heterogeneous accelerators and agent infra, but the mechanism uses generic eBPF/syscall capture and container replay; no accelerator-aware scheduling, KV-cache, or serving-interface interaction is involved, so the hardware angle does not support the thesis.

**Implementability/Measurability:** Yes—ingest SWE-agent JSON, use bcc/libbpf for syscalls, pyrsistent for state, run ddmin/HDD, replay in Docker, measure reduction ratio, minimization time, replay fidelity. A 72 h P0 could prototype on a few SWE-bench Lite failures.

**Distinctness:** Weak at mechanism level; it is delta debugging + provenance replay applied to agent logs, with attribution that is explicitly killed.

- **Verdict: RED**  
  Mechanism is implementable and measurable, but not distinct: it stitches Delta Debugging/HDD, ReproZip/rr, Perses/C-Reduce, and Hypothesis-style shrinking for a new log format, and it directly includes killed failure-attribution output. Without a novel primitive, it is incremental engineering rather than a venue-level systems contribution.

- **One concrete experiment that would change your verdict**  
  Implement the P0 on 10–20 failed **SWE-bench Lite** trajectories (public SWE-agent/OpenHands logs). Compare:  
  1. **Flat ddmin** on step sequences (no dependency graph).  
  2. **ReproZip-only** (record/replay without minimization).  
  3. **Your dependency-guided hierarchical delta debugging** (graph pruning + ddmin + Perses-style file reduction).  

  **Metrics:** (a) minimal trace size (|steps|, bytes of file snapshots), (b) minimization wall-clock time, (c) replay success rate (fraction of minimized traces that still reproduce P), (d) validity rate (fraction of candidate reductions rejected due to broken dependencies).  

  **What would flip to YELLOW/GREEN:** If (i) flat ddmin frequently produces **invalid** replays because it violates read-after-write or env dependencies while your graph-guided approach maintains >90 % replay fidelity, **and** (ii) you achieve ≥5× smaller traces than ReproZip-only with ≤2× minimization overhead, **and** (iii) you demonstrate a case where LLM output non-determinism is handled (e.g., fixing completions or seeding) so minimization succeeds where rr/ReproZip alone cannot due to model variance. Absent such gap-closing evidence, the mechanism remains prior-art composition.
### Mechanism Reviewer

- **Top concern (specific, public-source-anchored)**  
The proposal composes well-known pieces rather than a new mechanism. **Delta Debugging** (Zeller & Hildebrandt, “Simplifying and Isolating Failure-Inducing Input”, 1999/2002, https://www.cs.purdue.edu/homes/xyzhang/fall07/Papers/delta-debugging.pdf) gives the core ddmin subset-testing algorithm. **Hierarchical Delta Debugging** (Misherghi & Su, “HDD: Hierarchical Delta Debugging”, ICSE 2006, https://www.cs.ucdavis.edu/~su/publications/icse06.pdf) already applies delta debugging to tree-structured inputs with pruning. **C-Reduce** (Regehr et al., 2012, https://github.com/csmith-project/creduce ; PLDI paper “Test-Case Reduction for C Compiler Bugs”) and **Perses** (Sun et al., 2018, https://github.com/uw-pluverse/perses ; ICSE 2018 “Perses: Syntax-Guided Program Reduction”, https://dl.acm.org/doi/10.1145/3180155.3180236) implement multi-pass minimization including syntax-guided file reduction—exactly Phase 3. **ReproZip** (2013/2014, https://reprozip.readthedocs.io/ ; DOI 10.1145/2593882.2593904) records syscalls/ptrace, file dependencies, env vars, and packages them for deterministic replay, matching the recording/replay substrate (syscall interception, file provenance, containerized replay). **rr** (Mozilla, 2017, https://rr-project.org/ ; USENIX ATC 2017 “Engineering Record And Replay For Deployability”, https://www.usenix.org/system/files/conference/atc17/atc17-o_callahan.pdf) provides low-level deterministic replay with reverse execution. **Hypothesis** (2015–, https://github.com/HypothesisWorks/hypothesis) “shrinks” failing examples via automated minimization, the same conceptual goal for sequences.

**Overlap:**  
* Dependency graph pruning + ddmin = HDD + program slicing for test reduction (known).  
* File/Env capture + replay = ReproZip/rr.  
* Syntax-guided file minimization = Perses/C-Reduce passes.  
* Failure minimization = Hypothesis shrinking.

**Surviving delta claimed:** heterogeneous multi-modal agent traces (tool calls + file trees + env + LLM I/O) with cross-modality dependencies. That is an **application domain** (agent trajectories from SWE-agent/OpenHands) rather than a new primitive. The mechanism does not specify a novel graph algorithm, replay technique, or handling of LLM non-determinism beyond “already logged”.  

**Killed-seed collision:** The output includes “a provenance report mapping removed steps to dependency reasons”. This is **Failure Attribution for Coding Agents** (Seed E), which is explicitly listed under **KILLED / HIGHLY SUSPECT**: “Attribute failure to model / tool / flaky test / env / dep / network.” The trial also overlaps **Seed K** (“Agent Observability with Causal Replay – Causal instrumentation + replay/attribution mechanism (not dashboard)”).  

**Hardware narrative:** The context emphasizes heterogeneous accelerators and agent infra, but the mechanism uses generic eBPF/syscall capture and container replay; no accelerator-aware scheduling, KV-cache, or serving-interface interaction is involved, so the hardware angle does not support the thesis.

**Implementability/Measurability:** Yes—ingest SWE-agent JSON, use bcc/libbpf for syscalls, pyrsistent for state, run ddmin/HDD, replay in Docker, measure reduction ratio, minimization time, replay fidelity. A 72 h P0 could prototype on a few SWE-bench Lite failures.

**Distinctness:** Weak at mechanism level; it is delta debugging + provenance replay applied to agent logs, with attribution that is explicitly killed.

- **Verdict: RED**  
  Mechanism is implementable and measurable, but not distinct: it stitches Delta Debugging/HDD, ReproZip/rr, Perses/C-Reduce, and Hypothesis-style shrinking for a new log format, and it directly includes killed failure-attribution output. Without a novel primitive, it is incremental engineering rather than a venue-level systems contribution.

- **One concrete experiment that would change your verdict**  
  Implement the P0 on 10–20 failed **SWE-bench Lite** trajectories (public SWE-agent/OpenHands logs). Compare:  
  1. **Flat ddmin** on step sequences (no dependency graph).  
  2. **ReproZip-only** (record/replay without minimization).  
  3. **Your dependency-guided hierarchical delta debugging** (graph pruning + ddmin + Perses-style file reduction).  

  **Metrics:** (a) minimal trace size (|steps|, bytes of file snapshots), (b) minimization wall-clock time, (c) replay success rate (fraction of minimized traces that still reproduce P), (d) validity rate (fraction of candidate reductions rejected due to broken dependencies).  

  **What would flip to YELLOW/GREEN:** If (i) flat ddmin frequently produces **invalid** replays because it violates read-after-write or env dependencies while your graph-guided approach maintains >90 % replay fidelity, **and** (ii) you achieve ≥5× smaller traces than ReproZip-only with ≤2× minimization overhead, **and** (iii) you demonstrate a case where LLM output non-determinism is handled (e.g., fixing completions or seeding) so minimization succeeds where rr/ReproZip alone cannot due to model variance. Absent such gap-closing evidence, the mechanism remains prior-art composition.



#### Panelist: Workload Auditor
### Workload Auditor

**Top concern (specific, public-source-anchored)**
The standard public workloads for coding agents (e.g., OpenHands or SWE-agent on SWE-bench) have inherently short trace lengths—typically capped at 30 to 100 steps due to LLM context window limits and cost constraints. Delta debugging (`ddmin`) is designed to minimize massive inputs (like 10,000-line fuzzing outputs) down to a handful of lines. Applying an $O(N)$ or $O(N \log N)$ replay-based reduction algorithm to a 40-step agent log is computationally expensive (requiring dozens of container rebuilds and test executions) and solves a problem that a developer can currently fix just by reading the short trajectory log. There is no public workload of "long-running" (thousands of steps) agent traces to justify this infrastructure.

**Verdict: RED**
Public agent workloads (like SWE-bench) produce short trajectories where automated trace minimization is drastically over-engineered and likely slower than human inspection. Without public datasets of highly complex, long-running autonomous agents, the workload does not justify the system.

**One concrete experiment that would change your verdict**
Take 50 randomly selected failed OpenHands trajectories on SWE-bench (where the agent explored fruitlessly before failing). Run a baseline `ddmin` script over the tool-calls and file-edits. Prove empirically that (a) these traces contain >70% "dead" steps that actively confuse human debugging, and (b) replay-based minimization can strip a 40-step trajectory down to the 3-step causal failure chain in under 3 minutes of compute time.



#### Panelist: Hostile Reviewer
### Hostile Reviewer

**Top concern: This is ddmin (1999) wearing an agent-trace trenchcoat, and the replay assumption is fatally undermined by LLM non-determinism.**

The core algorithm is 27 years old. The proponent's "surviving delta" against Zeller amounts to "we handle heterogeneous inputs" — that's engineering, not a systems contribution. C-Reduce already showed that domain-specific reduction passes on structured inputs outperform generic ddmin; this work would need to demonstrate an equivalent leap for agent traces, not just claim the input format is harder.

Worse: the entire mechanism depends on a **deterministic failure predicate** evaluated via **replay**, but LLM completions are stochastic. If you record and replay LLM outputs verbatim, you're minimizing a *script*, not an *agent run* — the minimized trace tells you which recorded actions were causally necessary, but says nothing about whether a live agent would hit the same failure. If you re-query the LLM during replay, non-determinism means your interestingness test is flaky, and ddmin's correctness guarantees (1-minimality) collapse. The proponent hand-waves this with "already logged by agent frameworks" but never addresses the fundamental tension. This is not a detail — it's the load-bearing wall.

Additionally, this decomposes into Seed C (provenance graph) + Seed D (deterministic replay) + textbook ddmin. If the provenance graph and replay infrastructure are the hard parts, those seeds are the actual contributions; the delta-debugging layer on top is a straightforward application. The proponent needs to explain why this composition is a paper rather than a CLI tool built on top of C and D.

Finally, the 72h scope is implausible: eBPF syscall interception, containerized replay with CoW snapshots, hierarchical delta debugging with intermediate caching, Perses-style syntax-guided reduction for code files — any ONE of these is a week of work.

**Verdict: RED** — The novelty over ddmin is insufficient for ASPLOS/SOSP without a genuine systems insight beyond "new input format." The non-determinism/replay tension is unresolved and potentially unresolvable within the proposed mechanism.

**One concrete experiment that would change my verdict:** Show that on 20+ real SWE-bench-verified failures from OpenHands/SWE-agent, **statistical delta debugging** (re-running the live agent, not replaying recorded outputs, with a probabilistic interestingness test using ≥3 replications per candidate) achieves ≥5× trace reduction in median while keeping wall-clock cost under 3× the original run. This would demonstrate (a) that the non-determinism problem has a practical solution, (b) that the reduction is large enough to matter, and (c) that the cost is bounded — which together would constitute a systems result, not just an application of a textbook algorithm. Without handling live non-determinism, this is a log-processing script, not agent infrastructure.



#### Panelist: Artifact Strategist
### Artifact Strategist
- Top concern (specific, public-source-anchored)

The artifact boundary is not yet durable. `ddmin` and C-Reduce survived because they expose a simple contract: input plus an “interestingness” predicate. Agent runs do not yet have a stable equivalent. Public frameworks like SWE-agent (`https://github.com/SWE-agent/SWE-agent`) and OpenHands (`https://github.com/All-Hands-AI/OpenHands`) log trajectories, but their event formats, tool semantics, workspace handling, and replay assumptions are framework-specific. If `agent-reduce` is just an adapter over one trace JSON format plus snapshots, community pickup will be weak.

The stronger durable artifact would be: **a trace schema + replay harness + reducer API** for coding-agent failures, with first-class adapters for SWE-agent/OpenHands and an `interestingness.sh`-style predicate interface like Delta Debugging/C-Reduce.

- Verdict: **YELLOW**

There is a real artifact-shaped opportunity: failed agent trajectories are bulky, hard to debug, and likely to become a recurring infra problem. But the current proposal risks becoming a clever reduction tool trapped inside unstable framework logs rather than a reusable community primitive.

- One concrete experiment that would change your verdict

In 72h, take 20-30 failed public SWE-agent or OpenHands runs on SWE-bench Lite, implement a minimal `agent-reduce` that removes tool calls/file deltas under a replayable failure predicate, and report: median trace-size reduction, replay success rate, reducer wall-clock cost, and how many minimized traces can be exported as standalone repro scripts. If >70% replay successfully and median reduction is >3x, I’d move this toward GREEN.



#### Panelist: Prior-Art Killer
### Prior-Art Killer

- **Top concern:** **BugDoc: Algorithms to Debug Computational Processes, Lourenço/Freire/Shasha, 2020** is the strongest mechanism-overlap kill.
  - Public source: arXiv: `2004.06530`, SIGMOD 2020.
  - Mechanism overlap: BugDoc treats a failed computational pipeline as a run with provenance, iteratively re-executes candidate subsets/configurations, and infers succinct root-cause explanations for failures. Your agent trajectory is essentially a computational pipeline where nodes are tool calls, file edits, env states, and observations.
  - This overlaps the core research mechanism: **provenance-guided failure isolation by replay/testing candidate reductions**, not merely “debugging exists.”

- **Why this is a real kill, not product-existence FUD:** I am not claiming a public product already exists called “Agent Run Delta Minimizer.” The issue is that the proposed contribution’s central mechanism is already public: use provenance plus iterative execution to isolate the minimal/succinct failure-inducing subset of a computational process. Agent traces are a new domain object, but the algorithmic spine reads like BugDoc + Delta Debugging/Zeller 2002 + C-Reduce/Perses-style reduction.

- **Surviving delta:** The agent-specific pieces are replaying LLM/tool trajectories, handling nondeterministic model outputs, file-tree snapshots, and shell/browser side effects. That is useful infrastructure, but as written it is likely an **application/adaptation** unless the paper proves a new reduction model needed specifically for agents.

- **Verdict: RED**
  - The sharp claim is too close to existing provenance-guided computational-pipeline debugging and classic delta debugging.
  - For ASPLOS/MLSys/SOSP, “agent trajectories are heterogeneous” is probably insufficient unless the mechanism beats a BugDoc/ddmin-style baseline for reasons intrinsic to agent systems.

- **Experiment that would change verdict:** Build a 72h P0 on public SWE-agent/OpenHands traces: compare against a baseline of flat ddmin + BugDoc-style provenance pruning. If the proposed agent-specific dependency model reduces replay attempts or final trace size by >3-5x while preserving failure reproduction under LLM/tool nondeterminism, the verdict could move to YELLOW.



## D


#### Panelist: Mechanism Reviewer
4 skills discovered
4 skills discovered
### Mechanism Reviewer
- **Top concern (specific, public-source-anchored)**: The mechanism is a composition of well-documented reproducibility and record/replay systems plus LLM request memoization. **CDE** (USENIX 2011/2012) uses syscall interposition to capture file/process/network dependencies and create portable packages: https://pg.ucsd.edu/publications/CDE-create-portable-Linux-packages-short-paper_USENIX-2011.pdf, https://pg.ucsd.edu/publications/CDE-create-portable-Linux-packages-overview_CiSE-2012.pdf. **ReproZip** (2016) records provenance via system-call tracing and bundles dependencies for reproducible reruns: https://fchirigati.com/publication/2016-reprozip-computational-reproducibility, https://www.reprozip.org/. **rr** (2017) provides lightweight deterministic process record/replay for Linux user-space: https://rr-project.org/, https://github.com/rr-debugger/rr. **ReVirt** (OSDI 2002) demonstrates VM-level logging/replay: https://www.usenix.org/conference/osdi-02/revirt-enabling-intrusion-analysis-through-virtual-machine-logging-and-replay. The proposal adds an OpenAI-compatible proxy that stores LLM requests/responses and replays them, plus a tool wrapper that records argv/env/io and a Git/container restore. LLM response caching is a standard pattern (HTTP VCR-style tapes; LangSmith/Langfuse provide tracing but not hermetic replay). Filesystem “capture changed files + digests after each tool call” and “restore repo/container” is exactly **sandbox snapshot/rollback** and **agent FS via internal sandbox snapshot/rollback**, both listed in your KILLED / HIGHLY SUSPECT items (“generic sandbox checkpoint/rollback”, “agent FS via internal sandbox snapshot/rollback (already covered internally)”). **Sciunits** (arXiv:1707.05731, 2017) already packages research objects with provenance and execution context: https://arxiv.org/abs/1707.05731. At the mechanism level, the delta is applying these existing tools to a coding-agent loop and defining a “step id” and “divergence index” label. That is a usage/wrapper, not a new record/replay primitive, scheduler, or provenance representation. For ASPLOS/MLSys/SOSP, the bar is a distinct mechanism; this reads as ReproZip/CDE dependency capture + rr-style replay + LLM memoization repackaged for agents, which the killed list explicitly flags.

- **Verdict: RED**  
  **Justification**: Implementable in 72h (proxy + strace + file diff + container reset) and measurable via `replay_equivalence`, but the core is generic sandbox checkpoint/rollback and syscall-captured dependency bundling already covered by CDE/ReproZip/rr and explicitly marked “highly suspect/killed”. No new mechanism for deterministic replay, provenance representation, or agent-specific scheduling; the “agent-level” distinction is labeling and orchestration, not a mechanism-level advance.

- **One concrete experiment that would change your verdict**: Build the P0 harness and run 20 SWE-bench Lite tasks with SWE-agent (public). For each run, produce three replay artifacts: (1) **ReproZip bundle** of the whole agent process tree (baseline), (2) **LLM-proxy only** (record/replay model messages but no file-dependency tracking, just Git reset + rerun tools), (3) **Full proposal** (LLM-proxy + strace/eBPF dependency lists + per-tool file digest capture + container restore + network allowlist recording). Measure `replay_equivalence` (final patch equality, test result equality, touched-file digests, per-step divergence). Also inject 30 labeled failures: 10 model-output flips, 10 tool I/O corruptions, 10 env/dep changes. Report attribution accuracy of the “divergence index” vs a simple diff of final states. If (3) achieves ≥90% replay equivalence where (1) ≤50% (demonstrating that ReproZip alone cannot handle LLM nondeterminism + incremental repo mutation in agent loops) **and** attribution accuracy ≥80% with ablation showing the step-grained dependency list (not just file diffs) is necessary, that would prove a mechanism-level delta beyond generic packaging/replay. Absent that gap, it remains a wrapper on killed prior art.
### Mechanism Reviewer
- **Top concern (specific, public-source-anchored)**: The mechanism is a composition of well-documented reproducibility and record/replay systems plus LLM request memoization. **CDE** (USENIX 2011/2012) uses syscall interposition to capture file/process/network dependencies and create portable packages: https://pg.ucsd.edu/publications/CDE-create-portable-Linux-packages-short-paper_USENIX-2011.pdf, https://pg.ucsd.edu/publications/CDE-create-portable-Linux-packages-overview_CiSE-2012.pdf. **ReproZip** (2016) records provenance via system-call tracing and bundles dependencies for reproducible reruns: https://fchirigati.com/publication/2016-reprozip-computational-reproducibility, https://www.reprozip.org/. **rr** (2017) provides lightweight deterministic process record/replay for Linux user-space: https://rr-project.org/, https://github.com/rr-debugger/rr. **ReVirt** (OSDI 2002) demonstrates VM-level logging/replay: https://www.usenix.org/conference/osdi-02/revirt-enabling-intrusion-analysis-through-virtual-machine-logging-and-replay. The proposal adds an OpenAI-compatible proxy that stores LLM requests/responses and replays them, plus a tool wrapper that records argv/env/io and a Git/container restore. LLM response caching is a standard pattern (HTTP VCR-style tapes; LangSmith/Langfuse provide tracing but not hermetic replay). Filesystem “capture changed files + digests after each tool call” and “restore repo/container” is exactly **sandbox snapshot/rollback** and **agent FS via internal sandbox snapshot/rollback**, both listed in your KILLED / HIGHLY SUSPECT items (“generic sandbox checkpoint/rollback”, “agent FS via internal sandbox snapshot/rollback (already covered internally)”). **Sciunits** (arXiv:1707.05731, 2017) already packages research objects with provenance and execution context: https://arxiv.org/abs/1707.05731. At the mechanism level, the delta is applying these existing tools to a coding-agent loop and defining a “step id” and “divergence index” label. That is a usage/wrapper, not a new record/replay primitive, scheduler, or provenance representation. For ASPLOS/MLSys/SOSP, the bar is a distinct mechanism; this reads as ReproZip/CDE dependency capture + rr-style replay + LLM memoization repackaged for agents, which the killed list explicitly flags.

- **Verdict: RED**  
  **Justification**: Implementable in 72h (proxy + strace + file diff + container reset) and measurable via `replay_equivalence`, but the core is generic sandbox checkpoint/rollback and syscall-captured dependency bundling already covered by CDE/ReproZip/rr and explicitly marked “highly suspect/killed”. No new mechanism for deterministic replay, provenance representation, or agent-specific scheduling; the “agent-level” distinction is labeling and orchestration, not a mechanism-level advance.

- **One concrete experiment that would change your verdict**: Build the P0 harness and run 20 SWE-bench Lite tasks with SWE-agent (public). For each run, produce three replay artifacts: (1) **ReproZip bundle** of the whole agent process tree (baseline), (2) **LLM-proxy only** (record/replay model messages but no file-dependency tracking, just Git reset + rerun tools), (3) **Full proposal** (LLM-proxy + strace/eBPF dependency lists + per-tool file digest capture + container restore + network allowlist recording). Measure `replay_equivalence` (final patch equality, test result equality, touched-file digests, per-step divergence). Also inject 30 labeled failures: 10 model-output flips, 10 tool I/O corruptions, 10 env/dep changes. Report attribution accuracy of the “divergence index” vs a simple diff of final states. If (3) achieves ≥90% replay equivalence where (1) ≤50% (demonstrating that ReproZip alone cannot handle LLM nondeterminism + incremental repo mutation in agent loops) **and** attribution accuracy ≥80% with ablation showing the step-grained dependency list (not just file diffs) is necessary, that would prove a mechanism-level delta beyond generic packaging/replay. Absent that gap, it remains a wrapper on killed prior art.



#### Panelist: Workload Auditor
### Workload Auditor
- **Top concern (specific, public-source-anchored):** The target workload (e.g., SWE-bench executed via SWE-agent/OpenHands) might not exhibit enough OS/tool-level non-determinism to justify a heavy OS-level recording infrastructure. If simply caching the LLM API calls (using a standard HTTP proxy or VCR.py) already yields identical tool outputs in the isolated Docker containers used by these benchmarks, then the proposed system solves a non-existent problem for current public workloads.
- **Verdict: YELLOW**
  The baseline workloads (SWE-bench, HumanEval) exist and are heavily used, but it is empirically unproven whether they require anything beyond naive LLM response caching to achieve deterministic replay. If environment divergence is rare, the systems contribution lacks motivation.
- **One concrete experiment that would change your verdict:** Run 50 SWE-bench Lite issues with SWE-agent, recording all LLM responses and environment I/O. Perform a "naive replay" by playing back *only* the LLM responses (letting the tools execute live in a fresh, identical container) and measure the exact step-divergence rate where tool stdout/stderr/exit-codes differ from the original run (e.g., due to flaky tests, timestamps, or network drift). A divergence rate >20% proves the workload requires this OS-level system (GREEN); a rate <5% kills the idea (RED).



#### Panelist: Fact Checker
### Fact Checker — Trial D: Deterministic Agent Replay

**Citation verification:**

| # | Citation | Year | Status |
|---|----------|------|--------|
| 1 | rr (record & replay debugger) | 2017 | **VERIFIED.** O'Callahan et al., USENIX ATC 2017. Repo and project site real. |
| 2 | ReVirt (VM logging/replay) | 2002 | **VERIFIED.** Dunlap et al., OSDI 2002, UMich. |
| 3 | CDE (syscall interposition, short paper) | 2011 | **VERIFIED.** Philip Guo, USENIX LISA 2011. |
| 4 | CDE (CiSE overview) | 2012 | **VERIFIED.** Same author, Computing in Science & Engineering 2012. **FLAG: this is the same tool cited twice — padding the prior art count.** |
| 5 | ReproZip | 2016 | **VERIFIED.** Chirigati, Freire et al., NYU. reprozip.org is real. |
| 6 | Sciunits | 2017 | **LIKELY VERIFIED.** Tanu Malik et al., arXiv 1707.05731. Plausible ID for July 2017. **Cannot fully confirm arXiv ID from memory — unverified, cannot kill.** |
| 7 | LangSmith tracing | — | **VERIFIED.** Real LangChain product, public docs. |
| 8 | Langfuse | — | **VERIFIED.** Real open-source repo on GitHub. |

---

**Top concern (specific, public-source-anchored):**

The prior art analysis has a critical blind spot: **SWE-agent and OpenHands — the two systems the proponent explicitly plans to build on — are not cited as prior art, despite both having trajectory logging and partial replay built in.** SWE-agent stores full trajectories (prompts, model outputs, actions, observations) as JSON by design ([github.com/princeton-nlp/SWE-agent](https://github.com/princeton-nlp/SWE-agent)). OpenHands uses an event-stream architecture that records all agent events and supports trajectory inspection ([github.com/All-Hands-AI/OpenHands](https://github.com/All-Hands-AI/OpenHands)). The surviving delta over these systems — hermetic OS-level replay of tool side-effects — is real but much thinner than presented, and it overlaps heavily with **CRIU** (checkpoint/restore in userspace, not cited) and **PANDA** (whole-system record/replay for dynamic analysis, not cited). The double-citation of CDE (entries 3 and 4) further inflates the appearance of thorough coverage.

Secondary concern: the `replay_equivalence` metric requires byte-level digest equality of stdout/stderr and files, but real tool outputs contain timestamps, PIDs, tempfile paths, and non-deterministic ordering. The proposal doesn't address normalization, making the metric likely to report false divergences in practice.

---

**Verdict: YELLOW**

All factual citations check out, but the prior art gap around the target systems' own replay capabilities (SWE-agent trajectories, OpenHands event streams) and missing lower-level replay work (CRIU, PANDA) means the surviving delta is overstated. The contribution risks reading as "well-engineered integration of known techniques" rather than a novel systems insight — a characterization a reviewer at SOSP/ASPLOS would reach quickly.

---

**One concrete experiment that would change my verdict:**

Run a head-to-head: take 50 SWE-bench Verified instances, execute them with SWE-agent's built-in trajectory replay (feeding back recorded model outputs), and measure how often the replay diverges from the original run. If divergence rate is >30% — meaning existing trajectory logging is insufficient for deterministic replay without OS-level tool recording — then the systems contribution is clearly justified and the verdict moves to GREEN. If divergence is <5%, the existing tooling already solves most of the problem and the paper needs a sharper framing of what the remaining 5% buys you.



#### Panelist: Artifact Strategist
### Artifact Strategist

- Top concern: The durable artifact risks being “ReproZip/CDE + LLM trace proxy” rather than a new community primitive. Public prior art already covers execution capture/replay (`rr`, ReVirt), dependency packaging (`CDE`, `ReproZip`), and LLM run tracing (`LangSmith`, `Langfuse`). The artifact only becomes durable if it defines an agent-native replay contract: trace schema, replay modes, divergence taxonomy, and integrations with real coding-agent runtimes like OpenHands/SWE-agent.

- Verdict: YELLOW  
  Strong artifact potential as an **Agent Replay Trace Format + replay harness**, especially for debugging coding-agent failures and sharing reproducible agent runs. But as stated, adoption is uncertain unless it proves replay works across messy real agent trajectories, not just controlled shell sessions.

- One concrete experiment that would change your verdict:  
  In 72h, implement replay for OpenHands or SWE-agent on 20 SWE-bench Lite tasks. Record model responses, tool I/O, file digests, env, and network policy; then replay from a clean checkout/container with network disabled or stubbed. Report exact final patch match, test outcome match, first divergence step, trace size, and runtime overhead. If replay equivalence is >80% with actionable divergence reports for the rest, this moves toward GREEN.



#### Panelist: Hostile Reviewer
### Hostile Reviewer — Seed D: Deterministic Agent Replay

**Top concern:** This is computational reproducibility with an "agent" sticker on it. The proponent's own prior-art table is a confession: rr, ReproZip, CDE, Sciunits, ReVirt — five systems that record-and-replay executions. The claimed "surviving delta" in every row is the same hand-wave: *"but ours is for agents."* Strip the LLM proxy (which is just an HTTP mock — any integration-test framework does this) and the filesystem recorder (strace/eBPF, decades old), and what remains? A `replay_equivalence` metric that is nearly tautological: if you feed recorded model outputs back in and replay recorded tool outputs, of course you get the same patch. You've removed every source of non-determinism by construction. The interesting question — what happens when you *don't* have the recorded outputs, or when you *perturb* one step — is completely unaddressed.

The mechanism section is a build manifest, not a research contribution. Model proxy, tool wrapper, strace, network allowlist, digest comparison — this is DevOps plumbing. A strong SWE could build it in a weekend with `mitmproxy` + `faketime` + `unionfs` + a JSON log. The KILLED list explicitly flags "generic sandbox checkpoint/rollback" and "benchmark-only papers." This idea is both: checkpoint everything, replay everything, report match rates across SWE-bench. Where is the science?

Worse, the agent-infra narrative is absent. Replay doesn't make agents faster, cheaper, more capable, or safer. It doesn't enable new agent architectures or unlock new system designs. Seeds A/B/C have clear infra payoffs (cache reuse accelerates edit-test loops, provenance enables safe tool-result sharing). This seed's payoff is "you can reproduce a run" — a property that pinning your model version + container image already approximates, and that nobody in the agent-infra community has identified as a bottleneck.

**Verdict: RED.** (1) The delta over ReproZip + HTTP mocking is engineering, not research. (2) No demonstrated agent-infra payoff beyond reproducibility, which is table-stakes infrastructure, not a publication-worthy contribution at SOSP/ASPLOS.

**One experiment that would change my verdict:** Don't just replay — *counterfactually perturb*. At step `k`, substitute an alternative model response (or inject a tool failure), then replay forward and measure: does the agent self-correct? How far does divergence propagate? What fraction of final-patch correctness survives? If you can show that replay enables **causal intervention analysis** — bisecting failures, measuring agent robustness to perturbation, or identifying which steps are load-bearing vs. noise — then you have a research contribution. That's Seed E (failure attribution) powered by replay infrastructure, and it would justify the plumbing. Without it, you've built a tape recorder and called it science.



#### Panelist: Prior-Art Killer
### Prior-Art Killer

- **Top concern:** **AgentRR: “Get Experience from Practice: LLM Agents with Record & Replay,” Feng et al., 2025.**  
  This is the strongest public mechanism-overlap kill. It explicitly imports record/replay into LLM agent frameworks: record the agent’s environment interactions and internal decision process, summarize the trace into structured “experience,” then replay it with check functions as safety/trust anchors. That overlaps the core novelty claim of deterministic agent replay far more than LangSmith/Langfuse-style tracing does.

- **Mechanism overlap, not mere product existence:**  
  LangSmith, Langfuse, SWE-agent trajectories, and OpenHands logs show product/dataset existence: traces of prompts, actions, observations, and tool steps. They are not by themselves a kill because they generally do not provide hermetic filesystem/env/network replay or equivalence checking.  
  AgentRR is different: it claims the same conceptual mechanism boundary, agent record + replay, including environment interaction trace, internal decision trace, replay, and correctness checks.

- **Why this is bad for Trial D:**  
  The remaining delta is mostly systems packaging: OpenAI-compatible proxy, shell wrapper, `strace`/eBPF dependencies, network cassette, final patch/test digest equivalence. But those pieces are already classic public mechanisms from **rr, 2017**, **CDE, 2011/2012**, **ReproZip, 2016**, and **VCR.py, 2013-era public library**. So the paper risk is “AgentRR + ReproZip/CDE/VCR for coding agents,” not a clean new mechanism.

- **Verdict: RED**  
  Broad deterministic agent replay is already claimed publicly by AgentRR 2025 at the agent-mechanism level. The exact coding-agent/SWE patch replay variant may be useful engineering, but as stated it looks like a straightforward composition of known agent R&R plus known OS/network record-replay.

- **Experiment that would change the verdict:**  
  Show a capability AgentRR/CDE/ReproZip/VCR cannot express: e.g. replay 100 OpenHands/SWE-agent runs while selectively re-executing only causally necessary tool calls, proving minimal divergence localization for patch/test outcome changes under repo/env drift. If the mechanism is causal/minimal replay and attribution, not just deterministic replay, verdict could move to YELLOW.



## A


#### Panelist: Mechanism Reviewer
4 skills discovered
4 skills discovered
### Mechanism Reviewer

- **Top concern (specific, public-source-anchored)**  
  **BuildXL’s process sandboxing + observed file access logging + cache is mechanism-level prior art.**  
  * BuildXL is open source (https://github.com/microsoft/BuildXL) and documents per-process observed file operations persisted for cache hits. `Documentation/Specifications/TraceFile.md` states: “The tracing of file accesses is used to store dependencies for each pip… The observed file accesses are also stored for cache hits…” (2020 public OSS; internal system older).  
  * BuildXL’s cache (“Build Cache”) maps pip fingerprints (command line, declared inputs, environment) to outputs and reuses across machines, with sandbox enforcement of observed accesses. This overlaps: syscall-level file/env provenance, write-set capture, strict invalidation, and command-result reuse for arbitrary processes launched by the build.  
  * **ReproZip** (2013, https://fchirigati.com/publication/2013-reprozip-tapp and PDF) traces system calls to capture files, environment, and dependencies needed to reproduce executions. It packages provenance for replay, overlapping dynamic provenance collection.  
  * **Bazel Remote Caching** (https://bazel.build/remote/caching, 2015+) and **ccache** (https://ccache.dev/manual/latest.html, 2002+) establish that content-hash invalidation and command-output caching are well-trodden. Bazel’s action cache keys on command, inputs, env; ccache does strict header dependency tracking for compilers.  
  * **Delta risk:** The proposal’s surviving delta rests on (a) “arbitrary coding-agent shell commands with no build-rule authoring” and (b) agent-trajectory scoping, network-poison policy, and “why-miss” feedback.  
    * (a) is weakened by BuildXL’s ability to sandbox and trace arbitrary processes (pips) without requiring a full build language for ad-hoc commands; BuildXL is used for large-scale builds but its mechanism is process-level observation, not language-level declarations.  
    * (b) Agent scoping and feedback are policy/UX layers. The core mechanism—eBPF/strace provenance → dependency frontier → cache lookup → overlay materialization—is the same as BuildXL’s observed-inputs cache. Unless the mechanism adds a **new invalidation primitive** or **new correctness guarantee** that BuildXL/ReproZip cannot express, the contribution is application-framing (“agent CI”) rather than mechanism novelty.  
  * Additional overlap: **Tup** (https://gittup.org/tup/manual.html, 2009+) and **Nix** (https://nixos.org/research/, 2004+) cover file-based dependency invalidation and hermetic caching.  
  * **Network handling:** Treating network as poison/default-miss is sensible but not mechanism-distinct; BuildXL/ReproZip both acknowledge network as a hermeticity boundary. Capturing mirrored endpoint response hashes is a policy choice, not a new mechanism.

- **Verdict: YELLOW**  
  **Implementable:** Yes. eBPF or `strace` fallback, overlayfs/btrfs snapshots, content hashing, and a key-value cache are all feasible in 72h for a limited command set.  
  **Measurable:** Yes. Metrics: hit rate, edit-test-loop latency, bytes saved, correctness via replay validation (re-run on miss vs hit and compare outputs), false-positive/negative invalidation rate.  
  **Distinctness:** Weak at mechanism level. The syscall-provenance cache with strict invalidation is strongly anticipated by BuildXL’s observed-access cache and ReproZip’s provenance capture. Surviving delta relies on “agent” framing and policies (trajectory scoping, network poison, feedback). For ASPLOS/MLSys/SOSP, this reads as **BuildXL applied to coding-agent CI** unless the mechanism introduces a primitive BuildXL cannot do (e.g., safe caching under explicit non-hermetic network with verifiable response identity, or provenance-aware partial materialization with formal guarantees).

- **One concrete experiment that would change your verdict**  
  **P0 (72h) experiment:**  
  1. **Dataset:** Public coding-agent traces from SWE-bench or OpenDevin runs on GitHub repos (e.g., `pytest`, `npm test`, `mypy`, `ruff` invocations). Record 20–50 agent trajectories with repeated edit-test loops.  
  2. **Prototype:** `agent-cache run -- <cmd>` using `strace` (eBPF optional) to capture read set (files, dirs, env, exec closure), write set, exit code, stdout/stderr. Implement overlay materialization and strict rehash invalidation. Default network=poison; allow an explicit `--mirror` list with response-body hashing.  
  3. **Baseline:** Run the same command stream through **BuildXL** (open-source) configured to sandbox and cache arbitrary processes, and through a **ReproZip-packaged** replay (to show provenance capture without caching).  
  4. **Measures:**  
     * **Correctness:** For each cache hit, re-execute from scratch and `diff` outputs (files, stdout/stderr, exit code). Report false-hit rate.  
     * **Coverage:** Hit rate and latency reduction on agent loops vs BuildXL on identical streams.  
     * **Mechanism stress:** Introduce (a) a file outside the observed frontier changing, (b) a directory glob where child set changes, (c) a network fetch to a mirrored endpoint with unchanged vs changed body hash. Show A invalidates correctly and safely hits when only non-frontier files change; demonstrate any case where BuildXL’s model (or ReproZip’s packaging) cannot produce a safe hit or requires manual declarations.  
  5. **Outcome that flips to GREEN:** A achieves **>30% end-to-end latency reduction** on agent edit-test loops with **zero false hits** across all trajectories, and demonstrates **≥1 concrete command class** (e.g., `pytest -k <test>` or `npm test` with config file globs and env reads) where BuildXL either (i) cannot cache without per-command declaration overhead, or (ii) produces false negatives/positives due to lack of directory-enumeration snapshots or env-closure policy, while A’s mechanism handles it out-of-the-box. Publish the trace, invalidation logs, and “why-miss” explanations.  
  6. **Outcome that flips to RED:** BuildXL matches or exceeds A on hit rate and correctness with comparable effort, or A shows false hits under network/directory-glob cases, proving the mechanism is not safely distinct.
### Mechanism Reviewer

- **Top concern (specific, public-source-anchored)**  
  **BuildXL’s process sandboxing + observed file access logging + cache is mechanism-level prior art.**  
  * BuildXL is open source (https://github.com/microsoft/BuildXL) and documents per-process observed file operations persisted for cache hits. `Documentation/Specifications/TraceFile.md` states: “The tracing of file accesses is used to store dependencies for each pip… The observed file accesses are also stored for cache hits…” (2020 public OSS; internal system older).  
  * BuildXL’s cache (“Build Cache”) maps pip fingerprints (command line, declared inputs, environment) to outputs and reuses across machines, with sandbox enforcement of observed accesses. This overlaps: syscall-level file/env provenance, write-set capture, strict invalidation, and command-result reuse for arbitrary processes launched by the build.  
  * **ReproZip** (2013, https://fchirigati.com/publication/2013-reprozip-tapp and PDF) traces system calls to capture files, environment, and dependencies needed to reproduce executions. It packages provenance for replay, overlapping dynamic provenance collection.  
  * **Bazel Remote Caching** (https://bazel.build/remote/caching, 2015+) and **ccache** (https://ccache.dev/manual/latest.html, 2002+) establish that content-hash invalidation and command-output caching are well-trodden. Bazel’s action cache keys on command, inputs, env; ccache does strict header dependency tracking for compilers.  
  * **Delta risk:** The proposal’s surviving delta rests on (a) “arbitrary coding-agent shell commands with no build-rule authoring” and (b) agent-trajectory scoping, network-poison policy, and “why-miss” feedback.  
    * (a) is weakened by BuildXL’s ability to sandbox and trace arbitrary processes (pips) without requiring a full build language for ad-hoc commands; BuildXL is used for large-scale builds but its mechanism is process-level observation, not language-level declarations.  
    * (b) Agent scoping and feedback are policy/UX layers. The core mechanism—eBPF/strace provenance → dependency frontier → cache lookup → overlay materialization—is the same as BuildXL’s observed-inputs cache. Unless the mechanism adds a **new invalidation primitive** or **new correctness guarantee** that BuildXL/ReproZip cannot express, the contribution is application-framing (“agent CI”) rather than mechanism novelty.  
  * Additional overlap: **Tup** (https://gittup.org/tup/manual.html, 2009+) and **Nix** (https://nixos.org/research/, 2004+) cover file-based dependency invalidation and hermetic caching.  
  * **Network handling:** Treating network as poison/default-miss is sensible but not mechanism-distinct; BuildXL/ReproZip both acknowledge network as a hermeticity boundary. Capturing mirrored endpoint response hashes is a policy choice, not a new mechanism.

- **Verdict: YELLOW**  
  **Implementable:** Yes. eBPF or `strace` fallback, overlayfs/btrfs snapshots, content hashing, and a key-value cache are all feasible in 72h for a limited command set.  
  **Measurable:** Yes. Metrics: hit rate, edit-test-loop latency, bytes saved, correctness via replay validation (re-run on miss vs hit and compare outputs), false-positive/negative invalidation rate.  
  **Distinctness:** Weak at mechanism level. The syscall-provenance cache with strict invalidation is strongly anticipated by BuildXL’s observed-access cache and ReproZip’s provenance capture. Surviving delta relies on “agent” framing and policies (trajectory scoping, network poison, feedback). For ASPLOS/MLSys/SOSP, this reads as **BuildXL applied to coding-agent CI** unless the mechanism introduces a primitive BuildXL cannot do (e.g., safe caching under explicit non-hermetic network with verifiable response identity, or provenance-aware partial materialization with formal guarantees).

- **One concrete experiment that would change your verdict**  
  **P0 (72h) experiment:**  
  1. **Dataset:** Public coding-agent traces from SWE-bench or OpenDevin runs on GitHub repos (e.g., `pytest`, `npm test`, `mypy`, `ruff` invocations). Record 20–50 agent trajectories with repeated edit-test loops.  
  2. **Prototype:** `agent-cache run -- <cmd>` using `strace` (eBPF optional) to capture read set (files, dirs, env, exec closure), write set, exit code, stdout/stderr. Implement overlay materialization and strict rehash invalidation. Default network=poison; allow an explicit `--mirror` list with response-body hashing.  
  3. **Baseline:** Run the same command stream through **BuildXL** (open-source) configured to sandbox and cache arbitrary processes, and through a **ReproZip-packaged** replay (to show provenance capture without caching).  
  4. **Measures:**  
     * **Correctness:** For each cache hit, re-execute from scratch and `diff` outputs (files, stdout/stderr, exit code). Report false-hit rate.  
     * **Coverage:** Hit rate and latency reduction on agent loops vs BuildXL on identical streams.  
     * **Mechanism stress:** Introduce (a) a file outside the observed frontier changing, (b) a directory glob where child set changes, (c) a network fetch to a mirrored endpoint with unchanged vs changed body hash. Show A invalidates correctly and safely hits when only non-frontier files change; demonstrate any case where BuildXL’s model (or ReproZip’s packaging) cannot produce a safe hit or requires manual declarations.  
  5. **Outcome that flips to GREEN:** A achieves **>30% end-to-end latency reduction** on agent edit-test loops with **zero false hits** across all trajectories, and demonstrates **≥1 concrete command class** (e.g., `pytest -k <test>` or `npm test` with config file globs and env reads) where BuildXL either (i) cannot cache without per-command declaration overhead, or (ii) produces false negatives/positives due to lack of directory-enumeration snapshots or env-closure policy, while A’s mechanism handles it out-of-the-box. Publish the trace, invalidation logs, and “why-miss” explanations.  
  6. **Outcome that flips to RED:** BuildXL matches or exceeds A on hit rate and correctness with comparable effort, or A shows false hits under network/directory-glob cases, proving the mechanism is not safely distinct.



#### Panelist: Workload Auditor
### Workload Auditor
- **Top concern (specific, public-source-anchored):** In actual public coding agent traces (e.g., SWE-bench trajectories from OpenHands or SWE-agent), agents typically execute highly scoped tests (`pytest specific_test.py`) immediately after editing the exact dependencies of those tests. This iterative edit-test loop workload fundamentally forces cache misses on the critical path, likely making the actual cache hit rate—and latency savings—negligible compared to LLM inference time.
- **Verdict:** YELLOW
- **Justification:** The systems mechanism is a great fit (BuildXL without the annotation tax), but the paper will be rejected if state-of-the-art agent workloads don't naturally exhibit high volumes of redundant, cache-hitting command executions. 
- **Concrete experiment:** Parse 100 public SWE-bench execution traces from OpenHands/SWE-agent, extract the sequence of file edits and shell commands, and simulate the proposed eBPF strict-invalidation logic to measure the theoretical cache hit rate and absolute wall-clock time saved.



#### Panelist: Fact Checker
### Fact Checker

**Citation-by-citation verification:**

| # | Cited | Verdict | Notes |
|---|-------|---------|-------|
| 1 | Bazel Remote Caching, 2015+ | **Verified** | Bazel open-sourced March 2015, remote caching well-documented. Mechanism description accurate. |
| 2 | BuildXL, "2020 public OSS" | **Year wrong** | Microsoft open-sourced BuildXL in **November 2019**, not 2020. Repo URL and mechanism description are accurate. The specific claim about "`TraceFile.md` documents per-process observed file operations persisted even for cache hits" is **unverified, cannot kill** — BuildXL does log observed file accesses, but I cannot confirm this exact document name exists in the repo. |
| 3 | ReproZip, Chirigati et al., TaPP 2013 | **Verified** | NYU project, Fernando Chirigati is a real author, TaPP 2013 workshop paper is real. Mechanism description accurate. |
| 4 | Nix/NixOS, 2004+ | **Verified** | Eelco Dolstra's early work ~2003-2004, PhD thesis 2006. Content-addressed store and binary cache description accurate. |
| 5 | ccache, 2002+ | **Verified** | Andrew Tridgell, circa 2002. Compiler-specific caching description accurate. |
| 6 | Tup, 2009+ | **Verified** | Mike Shal's build system, GitHub repo exists. File-based dependency description accurate. |

**Missing dangerous prior art (not cited):**

- **fsatrace** (https://github.com/jacereda/fsatrace) — intercepts filesystem calls specifically for build-system caching. Very close mechanism overlap with the proposed eBPF/strace provenance layer. Should be cited and differentiated.
- **Buck2** (Meta, open-sourced 2023) — uses sandboxed execution with observed file access tracking for action caching. Particularly relevant since the researcher is at a hyperscaler.
- **fabricate** (https://github.com/bruceeckel/fabricate, ~2009) — build tool that auto-discovers dependencies via strace, caches based on observed reads. Small project but almost exactly the "zero-annotation syscall provenance → cache" mechanism claimed as novel.

---

### Top concern (specific, public-source-anchored)

The surviving delta against **BuildXL** is dangerously thin. BuildXL already sandboxes arbitrary processes, logs observed file accesses without build-rule annotations, and caches outputs based on observed dependencies — on Linux (via ptrace/sandbox) and at scale. The proposal acknowledges this ("this is the most dangerous overlap") but waves it away by saying "A survives only if framed around agent-issued arbitrary CI/test commands." That's a framing difference, not a mechanism difference. A reviewer who knows BuildXL will see through it. **fabricate** makes it worse: it already proved the "strace → auto-dependency → cache" loop for arbitrary commands in 2009.

### Verdict: YELLOW

The core mechanism (syscall tracing → dependency frontier → invalidating cache for arbitrary commands) has strong prior art in BuildXL, fabricate, and fsatrace. The agent-specific layer (trajectory scoping, "why miss" feedback, network-as-poison policy) is genuinely novel but undersold — the proposal spends more words on the well-trodden provenance plumbing than on what makes agent workloads structurally different from build workloads.

### One concrete experiment that would change my verdict

**Run fabricate or fsatrace on 50 real SWE-bench coding-agent traces** and measure: (a) what fraction of repeated commands are cacheable with pure file-provenance, (b) how often agents hit non-file nondeterminism (network, time, randomness) that breaks naive caching, and (c) the end-to-end latency savings. If (b) is >30% — meaning agent commands are fundamentally messier than build commands — that's the paper's real contribution: characterizing why agent CI caching needs a different invalidation model than build systems. If (b) is <5%, BuildXL already solves this and the idea is dead.



#### Panelist: Hostile Reviewer
### Hostile Reviewer — Trial A: Agent-Aware CI Cache

**Top concern: This is a general-purpose command cache with an "agent" sticker on it.**

The proponent acknowledges BuildXL is "the most dangerous overlap" but undersells the severity. BuildXL already traces per-process file operations (`TraceFile.md`), caches arbitrary command outputs, and operates at scale — the mechanism section of Trial A reads like a BuildXL feature spec with `s/build action/agent command/`. The claimed surviving delta — "agent-issued arbitrary CI/test commands, agent feedback loops" — doesn't hold:

1. **BuildXL already handles arbitrary commands**, not just MSBuild. Its `Process` pip abstraction wraps any command line with observed-dependency tracking. The "no build-rule authoring" claim is the only real delta, and that's an engineering convenience, not a research contribution.

2. **The "agent-specific layer" is three bullet points of glue.** Scoping cache to a session is a namespace. "Why miss" feedback is a log line. "Bias toward commands agents repeat" is a frequency heuristic. None of these exploit anything structurally unique about agents — swap "agent" for "developer in a terminal" and the system is identical. If your paper's agent-infra contribution survives replacing "agent" with "human developer," you don't have an agent-infra paper.

3. **No agent-specific invariant is exploited.** Agents have properties that humans don't: predictable edit locality (single-function patches), deterministic retry structure, machine-readable intent (the prompt/plan), and the ability to *change behavior* in response to cache signals mid-trajectory. A real agent-infra cache would co-design the cache protocol with the agent's planning loop — e.g., the agent queries the cache *before* deciding what to edit, or the cache shapes the agent's exploration strategy. None of that is here. The agent is a black box that emits shell commands.

4. **The 72h timeline is fantasy for correct syscall-level caching.** BuildXL took years to get sandbox correctness right on Linux (they still call it "experimental"). A strace/eBPF-based cache that handles symlinks, `/proc` reads, shared memory, signals, ptys, and non-deterministic outputs (timestamps in logs, PIDs in error messages) in 72 hours will either be unsound or scoped down to `pytest` on a single repo — at which point you've built ccache for pytest and the contribution collapses further.

---

**Verdict: RED**

The core mechanism is prior art (BuildXL + ccache lineage). The agent-specific contribution is a thin namespace/feedback layer that doesn't exploit any structural property of agents. This is build-system plumbing with agent marketing, not agent infrastructure research. ASPLOS/SOSP reviewers who know BuildXL will reject on overlap; MLSys reviewers will ask where the ML/agent co-design is.

---

**One concrete experiment that would change my verdict:**

Show that **agent-cache-aware planning changes agent behavior in a measurable, non-trivial way** — not just "agent runs faster because cache hit." Specifically: run SWE-bench Verified instances with and without the agent having access to a cache-state oracle (can query "would this command hit?" before deciding its next edit). If the cache-aware agent solves strictly more tasks (not just faster, but *more*) because it uses cache signals to guide exploration (e.g., skipping edits whose tests would be cached-identical to a prior failure, or preferring edit paths with higher cache reuse), that's an agent-infra result. That demonstrates the cache is *co-designed with agent reasoning*, not bolted underneath it. The control is the same agent with the same cache but no oracle access — same speedup, but no behavioral change. If the oracle doesn't help, this is plumbing. If it does, you have a paper.



#### Panelist: Artifact Strategist
### Artifact Strategist
- Top concern: **BuildXL is already the durable artifact-shaped prior art.** It publicly provides sandboxed process execution, observed file accesses, and cached output replay for arbitrary build/test processes: https://github.com/microsoft/BuildXL. The surviving artifact must not look like “BuildXL for agents” with thinner engineering; it needs an agent-native surface that BuildXL/Bazel/ReproZip do not provide.

- Verdict: **YELLOW**
  
  This can produce a durable artifact as a CLI/runtime layer: `agent-cache run`, provenance DB, replayable write-set materializer, and “why hit/miss” explanations for coding agents. Community pickup is plausible if it works on unmodified repos and common agent loops, but correctness trust and prior-art differentiation are the main risks.

- One concrete experiment that would change your verdict:
  
  Build a 72h `strace`-based prototype and run it on 3 public repos across Python/JS/Go or Rust with real repeated edit-test loops. For each cached hit, also run the command uncached in a shadow workspace and compare exit code, stdout/stderr, and workspace diff. If it shows meaningful latency reduction with zero stale hits across induced edits to read files, unread files, env vars, lockfiles, and glob-sensitive dirs, I would move this toward **GREEN**.



#### Panelist: Prior-Art Killer
### Prior-Art Killer

- **Top concern:** **Fabricate, 2009**: https://github.com/brushtechnology/fabricate  
  This is a very direct mechanism overlap. Fabricate runs arbitrary commands, discovers dependencies automatically via `strace` on Linux, records input/output files plus MD5 hashes in `.deps`, and skips re-execution when dependencies and outputs are unchanged. Its public docs explicitly say it can run `run('command', 'arg1')`, infer dependencies/outputs, and “only actually execute the command if those dependencies have changed.”

This is not a kill because “a build tool exists.” It is a kill because the core mechanism in Trial A is already public: transparent command-result reuse for arbitrary commands using syscall/file-access provenance plus content-hash invalidation. The agent framing, stdout replay, network poison policy, and “why miss” feedback are useful product adaptations, but they do not yet look like a new ASPLOS/MLSys/SOSP mechanism.

- **Backstop concern:** **BuildXL / CloudBuild, 2016-2020 public**: https://github.com/microsoft/BuildXL  
  Strong overlap on sandboxed process execution, observed file-access logging, cacheable process outputs, and large-scale CI/developer build reuse. This makes the “production-grade syscall-provenance cache” angle even harder to defend.

- **Verdict: RED**  
  The central claim is already substantially covered by Fabricate-style automatic dependency discovery and BuildXL-style sandboxed build caching. Trial A only survives if the paper’s mechanism is specifically agent-native in a way prior build caches cannot emulate, not merely “apply dynamic provenance caching to coding-agent commands.”

- **One concrete experiment that would change the verdict:**  
  In 72h, run real coding-agent edit-test traces across several repos and compare against Fabricate/BuildXL-style provenance caching. I would change to YELLOW only if Agent-Aware CI Cache shows a new mechanism that safely caches high-value agent commands that Fabricate/BuildXL cannot handle, such as nondeterministic env/network/tool-output cases, with zero stale hits under mutation tests and a large hit-rate/latency win attributable to agent trajectory signals rather than ordinary file provenance.

