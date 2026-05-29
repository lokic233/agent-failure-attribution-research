# Adversarial Trial: R4 — Agent Partial-Progress Checkpoint Protocol

**Date:** 2026-05-29
**Status:** Trial Complete

---

## 1. The Sharp Claim (one sentence)

A standardized, semantically-typed checkpoint schema for coding-agent progress (issue understanding → patch hypothesis → applied diff → test evidence → failure state) enables reliable cross-model/cross-agent task resumption that outperforms raw-transcript replay by discarding irrelevant trajectory noise and preserving verified, actionable milestones.

---

## 2. Mechanism (specific, implementable)

**Checkpoint schema.** Define a structured checkpoint format with typed milestone stages:

```
Checkpoint {
  stage: enum { ISSUE_UNDERSTOOD, HYPOTHESIS_FORMED, DIFF_APPLIED, TESTS_RUN, FAILURE_DIAGNOSED, COMPLETE }
  issue_summary: string           // distilled understanding of the problem
  hypothesis: string              // proposed fix rationale
  diff: unified_diff              // actual code changes applied so far
  test_evidence: TestResult[]     // which tests passed/failed/errored at this point
  failure_state: FailureDiag      // structured failure attribution (model/tool/env/flaky)
  env_snapshot: { repo_hash, deps_hash, tool_versions }
  prior_attempts: AttemptSummary[] // compressed summaries of prior failed approaches
  wall_time_ms: int
  token_budget_remaining: int
}
```

**Checkpoint writer.** Instrument a coding agent (e.g., SWE-agent, OpenHands) with checkpoint emission at each stage transition. Stage transitions are triggered by observable signals: `ISSUE_UNDERSTOOD` after the agent's first plan output; `DIFF_APPLIED` after a `git diff` is non-empty; `TESTS_RUN` after a test harness invocation; `FAILURE_DIAGNOSED` after the agent emits a retry/backtrack.

**Checkpoint consumer.** A resumption protocol that feeds the structured checkpoint (not the raw transcript) to a new agent instance (possibly a different model). The consumer receives: (1) the distilled issue summary, (2) the code diff so far, (3) test results, (4) prior failed approaches — but NOT the raw action-observation history, reasoning traces, or model-specific prompt artifacts.

**Resume experiment.** Compare three resumption strategies: (A) raw transcript replay (feed entire conversation history), (B) structured checkpoint (the schema above), (C) git-diff-only (just the code changes, no semantic context).

---

## 3. Public Prior Art (>=4 entries)

### 3.1 LangGraph Checkpointing (LangChain, 2024)
- **Repo:** https://github.com/langchain-ai/langgraph
- **Mechanism overlap:** Automatic checkpointing at every graph superstep with pluggable storage backends (SQLite, Postgres). Supports time-travel, fault tolerance (pending writes survive partial failures), and human-in-the-loop interruption/resumption. Thread-organized checkpoints with full channel state.
- **Surviving delta:** LangGraph checkpoints at *graph-execution boundaries* (structural), not at *semantic coding milestones*. It captures channel values (generic state), not typed coding artifacts (diff, test results, failure diagnosis). It does not reason about what constitutes "meaningful progress" in a software engineering task, nor does it support cross-model resumption or checkpoint-quality validation.

### 3.2 CrewAI Event-Driven Checkpointing (2024–2025)
- **Repo:** https://github.com/crewAIInc/crewAI
- **Mechanism overlap:** Event-driven automatic checkpointing triggered on configurable events (default: `task_completed`). Full runtime state snapshot including config, agent memory, task progress, intermediate outputs, and lineage tracking. Supports resume via `from_checkpoint=` and forking for parallel exploration. Over 100 configurable trigger event types.
- **Surviving delta:** CrewAI's milestones are *structurally defined* (task boundaries configured by the user), not *semantically inferred* from coding signals. It does not define a coding-specific checkpoint schema, does not include test evidence or failure attribution, and does not evaluate whether the checkpoint represents *verified, valuable progress* (e.g., "tests pass at this point"). The forking capability is unique to CrewAI but orthogonal to the semantic-milestone claim.

### 3.3 Anthropic Long-Running Agent Harness (Anthropic, 2025)
- **URL:** https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- **Mechanism overlap:** **This is the most dangerous overlap.** Anthropic's published engineering pattern uses file-based progress tracking: a `claude-progress.txt` file, a JSON feature-list with pass/fail status per feature, and git commits with descriptive messages. An "initializer agent" creates scaffolding; subsequent agent sessions read the progress file and git history to understand state and make incremental progress. This is explicitly designed for multi-session, cross-context-window resumption.
- **Surviving delta:** Narrow. Anthropic's pattern is ad-hoc and file-based rather than a formalized protocol. It does not define typed milestone stages, does not include failure attribution or prior-attempt summaries, and does not evaluate cross-model resumption. But the *concept* — structured progress artifacts that a new agent instance reads to resume — is identical. The delta is formalization, a typed schema, and the cross-model experiment.

### 3.4 Temporal.io Durable Execution (Temporal Technologies, 2020+)
- **URL:** https://temporal.io/
- **Mechanism overlap:** Deterministic replay against a persistent event history. All side effects (LLM calls, tool invocations) run as Activities whose results are durably recorded. On worker crash, workflow code replays against stored events to reconstruct state and continue. Temporal announced official OpenAI Agents SDK integration in 2025.
- **Surviving delta:** Temporal operates at the *workflow orchestration layer*, not the *agent reasoning layer*. It requires the developer to decompose logic into deterministic workflows and idempotent activities *a priori*. It does not automatically identify semantic milestones, does not define a coding-specific checkpoint schema, and its replay mechanism depends on deterministic workflow code — which LLM reasoning is not.

### 3.5 StateFlow: State-Driven Workflows (Wu et al., NeurIPS 2024)
- **Paper:** https://arxiv.org/abs/2403.11322
- **Mechanism overlap:** Models agent task-solving as a finite state machine with explicit states (planning, coding, debugging) and transitions. State representation is serializable and interpretable. Checkpoint/resume is straightforward at FSM state boundaries.
- **Surviving delta:** StateFlow's FSM states are *process phases*, not *verified progress milestones*. Being in the "debugging" state does not mean the agent has made verified progress — it could be thrashing. R4 proposes milestones that include *evidence of progress* (test results, validated diffs), not just process position.

### 3.6 AutoGen State Management (Microsoft, 2024)
- **Repo:** https://github.com/microsoft/autogen
- **Mechanism overlap:** Explicit `save_state()`/`load_state()` interface returning JSON-serializable dicts. MagenticOne orchestrator state includes `task`, `facts`, `plan`, `n_rounds`, `n_stalls` — closer to semantic state than raw message histories.
- **Surviving delta:** AutoGen's checkpointing is *manual* and *unvalidated*. The developer decides when to checkpoint, and the checkpoint does not include coding-specific signals (test results, diff quality). MagenticOne's plan/facts state is the closest to R4's semantic milestones but is not formalized as a protocol.

### 3.7 SWE-agent Trajectories (Yang et al., NeurIPS 2024)
- **Paper:** https://arxiv.org/abs/2405.15793
- **Mechanism overlap:** Full trajectory serialization as `.traj` JSON files with `(thought, action, observation, state)` tuples per step. The `state` field captures environment snapshots including `git diff`.
- **Surviving delta:** SWE-agent trajectories are *post-hoc logs for evaluation*, not *resumable checkpoints*. There is no `load_state` mechanism. The trajectory captures everything (including noise and failed attempts) rather than distilling verified milestones.

---

## 4. Workload Signal

**Partial public traces exist, but the specific resumption workload does not.**

- **SWE-bench** (Jimenez et al., 2024): 2,294 GitHub issue→PR pairs. Agents are evaluated on single-shot resolution. No interrupted/resumed runs are evaluated. However, SWE-bench instances *can* be used as the task set for an interruption experiment.
- **SWE-agent trajectory dataset** (Nebius, HuggingFace): ~300 full trajectories on SWE-bench instances. These contain step-by-step action logs that could be interrupted at arbitrary points to simulate partial progress.
- **Anthropic's multi-session pattern** (2025 blog): Describes the workload (multi-session coding with progress files) but does not release task logs or benchmark data.
- **No public benchmark** exists for "agent task resumption quality" — this would need to be constructed from SWE-bench + artificial interruption.

**Verdict:** The task workload (coding agent runs) exists publicly. The *resumption* workload (interrupted runs + resumption attempts) does not — it must be synthesized. This is feasible within 72h using SWE-bench instances.

---

## 5. 72h P0 Experiment

### What to build
1. **Checkpoint schema implementation** (~4h): Define the typed checkpoint format as a JSON schema. Implement a checkpoint writer that instruments SWE-agent or OpenHands to emit checkpoints at stage transitions (issue understood, diff applied, tests run, failure diagnosed).

2. **Interruption harness** (~8h): Select 30 SWE-bench-Lite instances. Run a coding agent (e.g., GPT-4o via SWE-agent) on each. At a randomly chosen point after the agent has made partial progress (non-empty diff, at least one test invocation), kill the agent and capture: (A) the raw transcript, (B) a structured checkpoint, (C) git diff only.

3. **Resumption experiment** (~40h compute): For each interrupted instance, attempt resumption under three conditions using a *different* model (e.g., Claude Sonnet 4):
   - **Condition A:** Feed raw transcript as context → continue.
   - **Condition B:** Feed structured checkpoint → continue.
   - **Condition C:** Feed git diff only → continue.
   
   Measure: resolve rate, token cost to resolution, number of redundant actions (re-doing work already done), time to first correct patch.

4. **Cross-model variant** (~20h compute): Repeat with model pairs (GPT-4o→Claude, Claude→GPT-4o, GPT-4o→Llama-3.1-70B) to test whether structured checkpoints are more model-portable than raw transcripts.

### What to measure
- **Primary metric:** Resolve rate (% of instances where the resumed agent produces a passing patch), compared across conditions A/B/C.
- **Secondary metrics:**
  - Token cost to resolution (structured checkpoints should be cheaper by discarding noise)
  - Redundant action rate (how often the resumed agent re-does work captured in the checkpoint)
  - Cross-model portability (does the same checkpoint quality hold across model pairs?)

### Positive signal
- Condition B (structured checkpoint) achieves ≥15% higher resolve rate than Condition A (raw transcript) OR achieves comparable resolve rate at ≥40% lower token cost.
- Cross-model resumption with structured checkpoints degrades ≤10% vs. same-model resumption, while raw transcript cross-model degrades ≥25%.

---

## 6. Strongest Hostile Attack

**"Anthropic already shipped this, and the rest is just prompt engineering."**

Anthropic's published engineering blog (2025) describes *exactly* this pattern: a structured progress file (`claude-progress.txt` + JSON feature tracker with pass/fail status) that enables multi-session agent resumption across context windows. The pattern is already deployed in production Claude Code workflows. The mechanism is:

1. First agent session creates structured state (init script, progress file, feature list).
2. Subsequent sessions read progress file + git history to understand current state.
3. Agent makes incremental progress, updates the progress file, commits to git.

This is semantic-milestone checkpointing with file-based persistence. The only things R4 adds are: (a) a formal typed schema instead of ad-hoc files, (b) a controlled experiment comparing it to raw transcript replay, and (c) cross-model portability testing. But:

- (a) is an engineering contribution, not a research contribution. Formalizing an existing pattern into a JSON schema is not publishable at ASPLOS/SOSP.
- (b) is a benchmark paper measuring something that practitioners already know works (structured context > raw dumps). The "raw transcript is worse" result is unsurprising.
- (c) is the only potentially novel angle, but it's thin — it's testing whether "good prompts transfer across models," which is a prompt engineering question, not a systems question.

**The attack in one sentence:** You are proposing to formalize and benchmark an ad-hoc pattern that Anthropic already published and deployed, and the core result ("structured summaries help LLMs more than raw logs") is obvious.

---

## 7. Proponent Rebuttal

The rebuttal must separate *engineering practice* from *systems research contribution*:

1. **Anthropic's pattern is ad-hoc, not a protocol.** Their blog describes one team's approach with no formal schema, no validation, no failure attribution, and no prior-attempt tracking. R4 proposes a *standardized, typed protocol* with specific milestone stages derived from empirically observed coding-agent failure modes. The difference is akin to REST APIs vs. ad-hoc HTTP scripts — formalization enables interoperability and tooling.

2. **The experiment tests something that is NOT obvious.** The claim is not "structured context helps" (obvious). The claim is: (a) *which* structure matters (is failure attribution more important than diff? Is prior-attempt summary necessary to avoid loops?), (b) how much transcript noise hurts cross-model resumption specifically (models trained on different data may parse raw transcripts differently), and (c) whether there is a Pareto frontier between checkpoint verbosity and resumption quality. These are empirical systems questions with non-obvious answers.

3. **Cross-model portability is a systems contribution, not prompt engineering.** If structured checkpoints enable a Llama-3.1-70B to resume a GPT-4o agent's work at near-parity, this has concrete infrastructure implications: it enables heterogeneous agent fleets, model failover, and cost-optimized routing. The checkpoint protocol becomes an *interface boundary* in a multi-model serving system — which is squarely in the ASPLOS/SOSP wheelhouse.

4. **No existing system combines semantic milestones + test evidence + failure attribution + cross-model resumption.** LangGraph/Temporal/CrewAI checkpoint at structural boundaries. SWE-agent logs everything without distillation. Anthropic's pattern has no failure attribution. R4 unifies these into a single protocol and measures each component's marginal contribution via ablation.

---

## 8. Risk Register

| # | Risk | Severity | Mitigation |
|---|------|----------|------------|
| 1 | **"Just prompt engineering."** Reviewers dismiss the checkpoint schema as a prompt template, not a systems contribution. ASPLOS/SOSP reviewers will ask: "where is the system?" | HIGH | Frame as an *agent infrastructure protocol* with a reference runtime implementation. Include checkpoint writer instrumentation, storage backend, and resumption API — not just a JSON schema. Show the protocol enables concrete system capabilities (heterogeneous routing, preemptive checkpointing under resource pressure). |
| 2 | **Anthropic overlap.** Reviewers find the Anthropic blog post and conclude the idea is already deployed in production. | HIGH | Acknowledge the blog post explicitly. Position R4 as the *first rigorous evaluation* of this pattern: controlled experiment, ablation study, cross-model portability analysis. Anthropic described a pattern; R4 provides the science. |
| 3 | **Unsurprising results.** "Of course structured summaries outperform raw transcripts" — reviewers consider the finding obvious. | MEDIUM | The interesting results are in the *ablations*: which checkpoint fields matter? Does failure attribution prevent loops? Does prior-attempt summary help? Is there a verbosity-quality tradeoff? If all fields contribute equally, that's less interesting. The experiment must produce non-obvious findings in the component analysis. |
| 4 | **SWE-bench ceiling effects.** Many SWE-bench instances are "easy" (single-file, small diff). Interruption + resumption may not matter when the task is trivially completable from scratch. | MEDIUM | Use SWE-bench-Verified (harder subset) and filter for instances requiring ≥3 tool calls. Introduce interruption at genuinely partial points (after some but not all changes). Include longer-horizon tasks from SWE-bench-M or real multi-file issues. |
| 5 | **Cross-model confounds.** Differences in resumption quality across models may be due to model capability, not checkpoint format. A better model resumes better regardless of checkpoint structure. | MEDIUM | Control by testing both directions (GPT-4o→Claude AND Claude→GPT-4o) and including a same-model baseline. Use matched-capability models (e.g., two frontier models) to isolate checkpoint-format effects from capability effects. |
| 6 | **Scope creep into workflow engines.** Reviewers ask "why not just use Temporal?" and the paper has no good answer for why a new protocol is needed vs. wrapping coding agents in existing durable execution frameworks. | MEDIUM | Run an explicit Temporal baseline: wrap SWE-agent in a Temporal workflow with Activity-level checkpointing. Show that Temporal's structural checkpoints underperform semantic checkpoints because they don't distill progress or attribute failures — they just replay everything. |
| 7 | **No adoption path.** Even if the results are positive, no agent framework will adopt a new checkpoint schema without ecosystem buy-in. Paper is a one-off benchmark. | LOW | Release the schema as an open spec with reference implementations for SWE-agent and OpenHands. Frame as interoperability standard (like LSP for editors, but for agent resumption). |

---

## 9. VERDICT: YELLOW

**Justification:** The mechanism has heavy overlap with Anthropic's published multi-session agent pattern (2025) and CrewAI's event-driven checkpointing, making the novelty claim fragile at top venues. However, the cross-model portability angle and the component ablation study (which checkpoint fields matter?) are genuinely unstudied, and the 72h experiment is feasible. This idea survives if repositioned away from "novel protocol" and toward "first rigorous empirical study of agent state portability across models, with actionable findings for heterogeneous agent infrastructure."

**Recommended mutation:** Merge with Seed F (Agent Infra × LLM Serving Interface) — the checkpoint protocol becomes the *interface contract* between the agent runtime and the serving layer. When an agent is preempted (by scheduler, by budget, by serving-layer timeout), the serving layer emits a structured checkpoint that any model can resume from. This ties the checkpoint to a concrete systems mechanism (preemption/migration) rather than being a standalone schema paper.
