Codex CLI at Meta (https://fburl.com/codex.cli.users)
Using Codex Plugboard v2 passthrough
Installing privacylib@claude-templates for preset llm_rules_on (NOT(GK 'claude_code_llm_rules_disabled' failed))
Warning: failed to run agent-market for plugins 'privacylib': No such file or directory (os error 2)

🥑 Start using Avocado/MetaCode today and contribute to Muse Spark 🥑
Help us improve Avocado by using it for your daily workflows for the next 3-4 weeks. Learn more: https://fburl.com/workplace/5v9ba122

Reading additional input from stdin...
OpenAI Codex v0.133.0
--------
workdir: /Users/dengcchi/public_agent_infra_research_engagement/framing_debate
model: gpt-5.5
provider: responses
approval: never
sandbox: danger-full-access
reasoning effort: none
reasoning summaries: none
session id: 019e74e9-d1ea-74b3-9c56-08575457b43e
--------
user
You are a hostile systems reviewer for OSDI / SOSP / ASPLOS / MLSys / EuroSys / NSDI.

CONTEXT: A research committee has surfaced 3 GREEN survivors after multi-round adversarial backtest:
- IDEA_DET_8: Determinism Bisect — git-bisect-style binary search across causal layers (sampler RNG / kernel-batch / tool RPC / retrieval / world state) to localize agent nondeterminism. Targets OSDI/EuroSys.
- IDEA_DET_6: LSM-for-Agents — multi-day agent memory as LSM-tree with write-amp accounting, compaction policies, crash consistency via WAL.
- IDEA_RF_4: AgentTraceStore — column-store agent trace format with provable compression bounds.

An earlier promising idea, "Failure Attribution for Coding Agents" (Seed E), was killed by the committee as too application-oriented for systems venues.

CRITICAL QUESTION:
DET_8 is currently framed as "automated debugging tool" via the bisect metaphor. The user fears this is too application-oriented. Can DET_8 be elevated into a fundamental systems contribution? Specifically:

1. What is the DEEPEST systems problem hidden underneath "failure attribution / determinism bisect"?
2. What is the MINIMAL RUNTIME ABSTRACTION required to solve it?
3. Do {deterministic replay, counterfactual execution, state snapshotting, trace storage, partial re-execution} form a coherent systems contribution, or are they disconnected?
4. Should failure attribution be repositioned as evaluation/application, not primary contribution?

Then evaluate these 5 alternative framings:
- A. Deterministic Replay Runtime for Autonomous Agents (state capture, replay, env reconstruction, tool replay)
- B. Counterfactual Execution Engine for Long-Horizon Agent Trajectories (trajectory bisect, partial replay, branch execution, root cause localization)
- C. Agent State Checkpointing and Recovery System (snapshotting, storage, recovery, incremental execution)
- D. Agent Trace Operating System (trace persistence, execution history, replay scheduling, observability)
- E. Failure Attribution for Coding Agents (classification, diagnosis, debugging) [the original, still listed for comparison]

For each framing, give:
- Systems novelty score (1-10) with one-sentence justification citing specific prior art
- Research defensibility (1-10) — likelihood of surviving hostile review
- Publication potential — best venue + acceptance probability
- Long-term platform value — does this create reusable infrastructure?
- Strongest hostile-reviewer attack
- Strongest defense

Then RANK A-E by composite quality.

Then propose a recommended PAPER TITLE for the top framing.

Then per-venue analysis (OSDI, SOSP, ASPLOS, MLSys, EuroSys, NSDI):
- Would this venue accept this framing? Yes/Borderline/No
- Specific prior art reviewer would cite to attack
- What evidence is needed to flip Borderline → Yes

FINAL RECOMMENDATION: Should "Failure Attribution" be (i) Core Contribution, (ii) Evaluation Story, (iii) Benchmark, (iv) Removed Entirely?

OPTIMIZE FOR:
- Fundamental systems contribution (not benchmark gains)
- Reusable abstraction
- Future research extensibility
- Likelihood of surviving hostile review

Be BRUTALLY critical. Assume reviewers know rr (Mozilla 2017), ReVirt (2002), DEMI, ReproZip (2016), Themis (NSDI 2020), Mooncake (2024), LMCache (2024), Continuum (2025), and recent agent-runtime work (LangGraph, OpenHands, AutoGen, AgentSentry 2026).

Output structured Markdown with clear sections. Length: 3000-5000 words.
hook: SessionStart
hook: SessionStart
hook: SessionStart Completed
hook: SessionStart Completed
hook: UserPromptSubmit
hook: UserPromptSubmit Completed
codex
**Bottom Line**
DET_8 is only publishable at OSDI/SOSP/EuroSys if it stops being “a debugger for agent failures” and becomes a **runtime abstraction for controlled re-execution of nondeterministic, externally coupled computations**.

The deepest systems problem is not failure attribution. It is:

> **How do we make long-horizon autonomous agent executions replayable, branchable, and causally comparable when their behavior depends on stochastic model calls, mutable external services, retrieved knowledge, tools, kernels, filesystems, and time-varying world state?**

That is a real systems problem. It sits at the intersection of deterministic replay, provenance, snapshotting, distributed tracing, workflow recovery, and counterfactual execution. The danger is that every one of those areas has decades of prior art. DET_8 must therefore define a **new minimal abstraction** specific to agentic computation, not merely recombine rr/ReVirt/ReproZip/Themis/LangGraph with an LLM wrapper.

---

## 1. Deepest Systems Problem

The hidden systems problem is **causal control over partially replayable executions**.

Traditional replay systems assume one of three worlds:

1. **Process replay**: capture enough low-level nondeterminism to replay a process or VM.
   Examples: ReVirt, VMware replay, rr.

2. **Workflow replay**: record task inputs/outputs and deterministically replay a DAG.
   Examples: Temporal-style workflow engines, provenance systems, ML pipelines.

3. **Environment packaging/reproducibility**: freeze dependencies, filesystem state, packages, and execution metadata.
   Examples: ReproZip, containers, Nix, artifact evaluation tooling.

Agent executions violate all three assumptions.

An autonomous agent trajectory is:

- **Long-horizon**: thousands of steps, often over hours or days.
- **Externally coupled**: tool calls, APIs, repos, browser state, tickets, search indexes, model endpoints.
- **Semantically nondeterministic**: LLM sampling, provider routing, tokenizer/model revision changes, batching artifacts.
- **Partially observable**: some services expose inputs/outputs but not internal state.
- **Partially controllable**: you can replay a tool response, but maybe not the actual service state.
- **Branchable**: the interesting question is often “what if this one decision/tool result/retrieval result had differed?”
- **Layered**: nondeterminism can arise from sampler RNG, model serving, retrieval, tool transport, filesystem, scheduler, kernel, clock, or mutable world state.

So the real problem is not “find the bad step.” It is:

> **Build a runtime that exposes agent execution as a causally structured object whose dependencies can be captured, replayed, substituted, and re-executed at chosen boundaries.**

That is more fundamental than debugging. Debugging becomes one application.

The systems contribution must answer:

- What is the unit of replay?
- What state must be captured at each boundary?
- Which nondeterministic inputs are recordable versus reconstructable versus unreplayable?
- How do you define equivalence of two executions?
- How do you bound storage and replay cost?
- How do you safely branch from a prior execution point?
- How do you attribute divergence to a causal layer without pretending full determinism exists?

If DET_8 is framed as “git bisect for failures,” reviewers will say: nice tool, obvious metaphor, insufficient systems depth. If framed as **counterfactual replay runtime for externally coupled agent computations**, it has a stronger chance.

---

## 2. Minimal Runtime Abstraction

The minimal abstraction is not “trace logging.” It is a **replayable execution capsule with causal boundaries**.

A plausible abstraction:

```text
AgentStep {
  logical_time
  parent_step
  agent_state_ref
  prompt_context_ref
  model_invocation {
    model_id
    provider
    parameters
    seed_or_sampling_metadata
    request
    response
    serving_metadata
  }
  tool_invocations[]
  retrieval_invocations[]
  filesystem_delta
  environment_observations
  declared_dependencies
  replay_policy
}
```

But the key is not the schema. The key is the runtime contract:

> At every agent boundary, the runtime must separate **decision state**, **external observations**, and **side effects**, and assign each one a replay mode.

Replay modes should be first-class:

| Mode | Meaning |
|---|---|
| `recorded` | Use the exact previously observed value. |
| `recomputed` | Re-run the operation under current state. |
| `mocked` | Substitute synthetic or edited value. |
| `snapshotted` | Restore prior state and re-run. |
| `opaque` | Known dependency, cannot be replayed faithfully. |
| `nondeterministic` | Runtime records outcome but cannot control source. |

The minimal runtime abstraction therefore consists of:

1. **Causal execution log**
   Records agent decisions, model calls, tool calls, retrievals, state transitions, side effects, and dependency edges.

2. **Replay boundary**
   A well-defined point where execution can be resumed from captured state.

3. **Externalization layer**
   Tool/model/retrieval/world interactions must go through interceptors that record enough metadata to replay or substitute results.

4. **State capsule**
   Captures agent memory, prompt context, local filesystem deltas, open task metadata, relevant environment state, and references to immutable artifacts.

5. **Branch operator**
   Allows `resume(step_id, overrides)`.

6. **Divergence predicate**
   Defines when two executions differ meaningfully: output token difference, tool sequence difference, task success difference, state delta difference, etc.

7. **Cost model**
   Storage, replay time, recomputation cost, snapshot frequency, and trace growth.

Without these, DET_8 is a debugging UI. With these, it becomes a systems runtime.

---

## 3. Are Replay, Counterfactuals, Snapshotting, Trace Storage, And Partial Re-Execution Coherent?

Yes, but only if they are organized around one central abstraction:

> **Branchable replay of externally coupled agent executions.**

Otherwise they look disconnected.

A hostile reviewer will reject a paper that says:

- We log traces.
- We checkpoint state.
- We replay model calls.
- We bisect failures.
- We store traces efficiently.

That is a bag of mechanisms.

A coherent systems paper says:

> Existing replay systems cannot support autonomous agents because agent executions interleave stochastic decisions, mutable external observations, and irreversible side effects. We introduce a runtime abstraction that decomposes each execution step into replayable decision state, external observations, and side-effecting actions. This enables partial replay and counterfactual branch execution with bounded capture overhead and quantified fidelity.

Then each mechanism has a necessary role:

| Mechanism | Role in coherent system |
|---|---|
| Deterministic replay | Reconstruct a prior trajectory under recorded observations. |
| Counterfactual execution | Branch from a prior state with selected substitutions. |
| State snapshotting | Avoid replaying from the beginning and support long-horizon runs. |
| Trace storage | Persist causal dependencies and large model/tool artifacts. |
| Partial re-execution | Reduce cost and isolate causal layers. |
| Failure attribution | Evaluation workload demonstrating utility. |

The unifying systems question is:

> What runtime support is necessary and sufficient to make agent executions replayable and branchable at useful granularity?

That can survive review. “We built an automated debugger” probably cannot.

---

## 4. Should Failure Attribution Be Repositioned?

Yes.

Failure attribution should be **evaluation story**, not primary contribution.

As a primary contribution, it sounds application-specific:

- coding agents only;
- diagnosis taxonomies are subjective;
- failures are benchmark-dependent;
- attribution quality may be hard to validate;
- reviewers will ask why this belongs in OSDI rather than ICSE, FSE, CHI, or an agent workshop.

As an evaluation story, it is strong:

- demonstrates the runtime’s value;
- gives concrete workloads;
- creates measurable outcomes;
- shows that branchable replay enables debugging that ordinary traces cannot.

Recommended positioning:

> The paper is not about failure attribution. The paper is about **controlled re-execution for agent systems**. Failure attribution is one downstream use case used to evaluate whether the runtime exposes useful causal structure.

Final recommendation at end: **Failure Attribution = Evaluation Story**, possibly with a benchmark artifact, but not core.

---

# Framing Evaluation

## A. Deterministic Replay Runtime for Autonomous Agents

**Systems Novelty: 7/10**

This is the cleanest systems framing, but it directly enters the territory of ReVirt, rr, VMware replay, ReproZip, workflow replay, and provenance systems. Novelty depends on proving that agent executions require a different replay abstraction because model calls, tool calls, retrieval, and mutable external services cannot be captured by process-level or VM-level replay alone.

**Research Defensibility: 7/10**

Defensible if the paper is precise about the replay contract and honest about fidelity limits. Weak if it claims full deterministic replay of agents, because LLM backends and external services are often opaque.

**Publication Potential**

- Best venue: EuroSys or OSDI.
- Acceptance probability: 18-25% if executed well; below 10% if it is merely logging plus replay wrappers.

**Long-Term Platform Value**

High. A replay runtime could become foundational infrastructure for agent testing, debugging, regression analysis, auditing, and compliance.

**Strongest Hostile-Reviewer Attack**

“This is rr/ReVirt/ReproZip for LangChain. You record inputs and outputs of nondeterministic calls and replay them. That is standard record/replay. The paper lacks a new abstraction or hard systems result.”

**Strongest Defense**

“Existing replay systems capture low-level execution or package environments, but they do not model agent executions as layered interactions among model sampling, retrieval state, tool side effects, memory, and mutable world observations. Our contribution is a replay contract and runtime that exposes these dependencies at semantic boundaries, supports selective substitution, and quantifies replay fidelity/cost across long-horizon autonomous workloads.”

**Verdict**

Strong candidate, but must avoid overclaiming determinism. “Deterministic replay” is a dangerous title because reviewers will demand exactness.

---

## B. Counterfactual Execution Engine for Long-Horizon Agent Trajectories

**Systems Novelty: 8/10**

This is the strongest framing. It moves beyond ordinary replay into **branchable, partially controlled re-execution**. Prior art exists in deterministic replay, provenance, what-if analysis, workflow systems, causal debugging, and ML experiment tracking, but counterfactual execution for long-horizon autonomous agents is less saturated.

**Research Defensibility: 8/10**

Defensible if the system defines branch points, replay modes, divergence predicates, and a cost/fidelity model. It will be attacked as “debugging,” but the systems abstraction is stronger than failure classification.

**Publication Potential**

- Best venue: OSDI or EuroSys.
- Acceptance probability: 22-32% with a strong implementation and evaluation.
- SOSP possible but harder, probably 10-15% unless the abstraction is unusually crisp.

**Long-Term Platform Value**

Very high. This could become reusable infrastructure for regression testing, safety evaluation, incident analysis, prompt/model migration, agent CI, and reproducibility.

**Strongest Hostile-Reviewer Attack**

“Counterfactual execution is just replay with edited inputs. The paper dresses up a debugging workflow as a runtime contribution. There is no general systems principle beyond checkpoint, log, and rerun.”

**Strongest Defense**

“The challenge is not editing inputs; it is making externally coupled, stochastic, side-effecting agent trajectories branchable without requiring full VM-level capture or full service determinism. The paper introduces a minimal runtime abstraction that separates decision state, observations, and side effects, enabling selective replay across causal layers with measured fidelity and bounded overhead.”

**Verdict**

Best framing. It naturally subsumes deterministic replay, snapshotting, trace storage, and partial re-execution. It also demotes failure attribution to a compelling application.

---

## C. Agent State Checkpointing and Recovery System

**Systems Novelty: 5/10**

Checkpoint/restart is ancient and heavily studied. Agent-specific checkpointing is useful, but the framing risks looking incremental relative to process checkpointing, VM snapshots, workflow engines, serverless checkpointing, ML training checkpointing, and recent LLM serving/memory systems like Mooncake and LMCache.

**Research Defensibility: 5/10**

Defensible as infrastructure, but weak for top systems venues unless there is a genuinely new consistency model for agent state and external side effects.

**Publication Potential**

- Best venue: MLSys or EuroSys workshop; maybe ASPLOS if tied to memory/runtime efficiency.
- Acceptance probability: 8-15% at EuroSys/OSDI; lower at SOSP.
- MLSys: 15-20% if tied to efficient long-running LLM agent execution.

**Long-Term Platform Value**

Medium to high. Useful infrastructure, especially for long-running agents, but less intellectually distinctive.

**Strongest Hostile-Reviewer Attack**

“This is checkpoint/restart for a Python workflow with LLM calls. The hard problems were solved decades ago. The agent-specific pieces are engineering glue.”

**Strongest Defense**

“Agent state is not process state: it includes prompt history, memory compaction, external observations, irreversible tool calls, retrieval snapshots, and model invocation metadata. We provide a consistency model for recovering long-horizon agent executions under partial external replayability.”

**Verdict**

Too narrow if primary. Better as one mechanism inside B.

---

## D. Agent Trace Operating System

**Systems Novelty: 6/10**

Potentially ambitious, but “operating system” will provoke skepticism. Trace persistence, scheduling, observability, and replay are known ideas. The framing risks sounding like platform branding rather than a precise systems contribution.

**Research Defensibility: 5/10**

Weak unless the paper defines a hard abstraction comparable to a trace kernel, execution substrate, or provenance runtime. Reviewers dislike vague “OS for X” claims.

**Publication Potential**

- Best venue: EuroSys or NSDI if focused on distributed observability.
- Acceptance probability: 8-18%, highly execution-dependent.
- OSDI/SOSP: low unless narrowed.

**Long-Term Platform Value**

High if actually built. A trace substrate for agents could be valuable across debugging, auditing, evaluation, and compliance. But platform value is not enough for a systems paper.

**Strongest Hostile-Reviewer Attack**

“This is a trace database plus orchestration layer. Calling it an OS is marketing. The paper lacks a crisp problem statement and measurable systems claim.”

**Strongest Defense**

“Agent systems need a persistent execution substrate because their control plane is trace-derived: replay, scheduling, audit, memory, recovery, and branch execution all operate over execution history. We define trace as the kernel object and show that multiple runtime services can be implemented efficiently over it.”

**Verdict**

Good long-term product/platform direction, risky paper framing. Too broad for a first paper.

---

## E. Failure Attribution for Coding Agents

**Systems Novelty: 3/10**

As primary framing, weak. Failure attribution, debugging taxonomies, coding-agent diagnosis, and root-cause labels are application-facing. Reviewers will cite software engineering debugging, program slicing, provenance, causal debugging, and recent agent observability systems.

**Research Defensibility: 3/10**

Low for OSDI/SOSP/EuroSys. Better for ICSE/FSE, an agent evaluation venue, or an ML systems workshop if paired with a strong dataset.

**Publication Potential**

- Best venue: ICSE/FSE/ASE, not OSDI/SOSP.
- Acceptance probability at OSDI/SOSP/EuroSys: 3-8%.
- MLSys: 8-12% if tied to model/tool evaluation, still borderline.

**Long-Term Platform Value**

Medium. It may produce useful labels, dashboards, and debugging methods, but likely not a reusable systems substrate.

**Strongest Hostile-Reviewer Attack**

“This is an application study of coding-agent failures with a debugging tool. The systems mechanisms are straightforward logging and replay. The contribution belongs in software engineering or agent evaluation, not a top systems venue.”

**Strongest Defense**

“Failure attribution is only the motivating workload; the underlying runtime supports controlled re-execution of externally coupled agent trajectories. Coding agents are a demanding testbed because they combine repositories, tools, model calls, tests, and mutable state.”

**Verdict**

Do not use as the paper’s center. Keep it as evaluation.

---

# Ranking

## 1. B. Counterfactual Execution Engine for Long-Horizon Agent Trajectories

Best combination of novelty, defensibility, and platform value. It naturally unifies replay, snapshotting, trace storage, branch execution, and attribution.

## 2. A. Deterministic Replay Runtime for Autonomous Agents

Strong and clear, but vulnerable to prior-art attacks. Also “deterministic” may be too strong because agent environments are only partially controllable.

## 3. D. Agent Trace Operating System

High platform ambition but too vague and marketing-prone. Could be a future umbrella after the core abstraction is proven.

## 4. C. Agent State Checkpointing and Recovery System

Useful mechanism but not enough as the main paper unless the consistency model is exceptional.

## 5. E. Failure Attribution for Coding Agents

Weakest for systems venues. Strong as a use case, weak as a contribution.

---

# Recommended Paper Title

**Branchable Replay for Long-Horizon Autonomous Agents**

Alternative, slightly more systems-heavy:

**Controlled Re-Execution of Externally Coupled Agent Trajectories**

Best title for OSDI/EuroSys:

**Branchable Replay: Controlled Re-Execution for Long-Horizon Agent Systems**

This avoids overclaiming full determinism while making the systems contribution clear.

---

# Per-Venue Analysis

## OSDI

**Would Accept? Borderline → Yes if crisp**

OSDI could accept this if the abstraction is clean, the implementation is real, and the evaluation shows that existing replay/provenance/workflow systems fail on agent workloads.

**Reviewer Prior Art Attacks**

- rr: deterministic user-space replay.
- ReVirt: VM-level replay.
- ReproZip: reproducible execution packaging.
- Themis: testing and nondeterminism/control in distributed systems.
- Temporal/workflow replay systems.
- LangGraph/OpenHands/AutoGen as existing agent orchestration substrates.

**Evidence Needed to Flip to Yes**

- Show that process/VM replay is insufficient because the relevant nondeterminism is semantic and externally mediated.
- Demonstrate branch replay across model, retrieval, tool, filesystem, and world-state layers.
- Quantify overhead: capture cost, storage growth, replay latency, branch cost.
- Show meaningful causal localization with fewer re-executions than naïve replay.
- Provide a clear replay fidelity taxonomy instead of pretending all runs are exactly deterministic.

## SOSP

**Would Accept? Borderline/No**

SOSP demands a sharper intellectual leap. “Replay for agents” may be viewed as timely but not deep enough unless the abstraction is exceptional.

**Reviewer Prior Art Attacks**

- ReVirt and VM replay.
- Deterministic replay literature broadly.
- Distributed systems provenance.
- Program slicing/causal debugging.
- Workflow engines.
- Recent agent runtime systems.

**Evidence Needed to Flip to Yes**

- A formal model of externally coupled stochastic execution.
- A minimality argument for the runtime abstraction.
- A theorem or strong empirical result around replay fidelity, branch equivalence, or bounded search.
- A system that changes how future agent runtimes are built, not just a tool layered on one framework.

## ASPLOS

**Would Accept? Borderline/No**

ASPLOS is less natural unless the paper has a strong runtime architecture, storage hierarchy, LLM serving interaction, or hardware/software angle.

**Reviewer Prior Art Attacks**

- Checkpoint/restart systems.
- Runtime tracing.
- ML serving caches like LMCache and Mooncake.
- Deterministic replay systems.
- Program execution record/replay.

**Evidence Needed to Flip to Yes**

- Deep runtime mechanisms: efficient snapshotting, incremental replay, memory hierarchy for traces, scheduler for branch execution.
- Low overhead under realistic long-running workloads.
- Interaction with model-serving nondeterminism or kernel batching.
- Clear architectural insight, not just orchestration.

## MLSys

**Would Accept? Borderline/Yes**

MLSys may be receptive because agent systems are within scope, but the paper must avoid becoming benchmark-centric. MLSys reviewers may value practical infrastructure for LLM agents.

**Reviewer Prior Art Attacks**

- LangGraph, AutoGen, OpenHands.
- Agent observability/debugging tools.
- LMCache, Mooncake, LLM serving/memory systems.
- ML experiment tracking and lineage systems.

**Evidence Needed to Flip to Yes**

- Strong agent workloads across coding, research, browser, and tool-heavy tasks.
- Demonstrate model migration, prompt regression, and tool regression use cases.
- Show runtime overhead is acceptable for production agent infrastructure.
- Compare against existing agent tracing and observability systems.

## EuroSys

**Would Accept? Yes/Borderline**

EuroSys is probably the best fit. It is receptive to pragmatic systems with a clean abstraction and strong implementation.

**Reviewer Prior Art Attacks**

- ReproZip and reproducibility systems.
- rr/ReVirt.
- Workflow replay.
- Provenance systems.
- Distributed tracing systems.

**Evidence Needed to Flip to Yes**

- A precise runtime abstraction.
- A real implementation integrated with at least two agent frameworks.
- Storage/replay/cost evaluation over long trajectories.
- Demonstrate that branchable replay supports multiple applications: debugging, regression testing, audit, recovery.
- Make limitations explicit: opaque services, irreversible side effects, provider nondeterminism.

## NSDI

**Would Accept? Borderline/No**

NSDI is plausible only if the paper emphasizes distributed external services, tool RPC replay, retrieval systems, serving endpoints, and networked environment reconstruction. Pure agent replay is less obviously NSDI.

**Reviewer Prior Art Attacks**

- Distributed tracing.
- RPC record/replay.
- Provenance in distributed systems.
- Service virtualization and API mocking.
- Workflow systems.
- Themis-like distributed testing.

**Evidence Needed to Flip to Yes**

- Show the agent as a distributed system control plane.
- Capture/replay RPC interactions across heterogeneous services.
- Handle mutable external APIs, browser sessions, retrieval indexes, and tool backends.
- Strong results on production-like distributed agent workloads.
- Clear network systems contribution beyond local trace storage.

---

# Final Recommendation On Failure Attribution

**Failure Attribution should be: (ii) Evaluation Story.**

It should not be the core contribution.

A good structure:

1. Core contribution: **branchable replay runtime for externally coupled agent trajectories**.
2. Mechanisms: causal trace, state capsules, replay policies, snapshotting, partial re-execution, branch scheduler.
3. Evaluation applications:
   - failure attribution for coding agents;
   - regression testing across model/prompt/tool versions;
   - replay-based audit;
   - recovery from interrupted long-horizon tasks;
   - counterfactual analysis of retrieval/tool/model layers.

Do not remove failure attribution entirely. It is a powerful motivating use case. But as the headline, it will get killed by hostile systems reviewers.

The paper should be DET_8 only if DET_8 means:

> **A runtime for controlled, branchable replay of nondeterministic agent executions.**

Not:

> **A bisect tool for debugging coding-agent failures.**
tokens used
10,408
**Bottom Line**
DET_8 is only publishable at OSDI/SOSP/EuroSys if it stops being “a debugger for agent failures” and becomes a **runtime abstraction for controlled re-execution of nondeterministic, externally coupled computations**.

The deepest systems problem is not failure attribution. It is:

> **How do we make long-horizon autonomous agent executions replayable, branchable, and causally comparable when their behavior depends on stochastic model calls, mutable external services, retrieved knowledge, tools, kernels, filesystems, and time-varying world state?**

That is a real systems problem. It sits at the intersection of deterministic replay, provenance, snapshotting, distributed tracing, workflow recovery, and counterfactual execution. The danger is that every one of those areas has decades of prior art. DET_8 must therefore define a **new minimal abstraction** specific to agentic computation, not merely recombine rr/ReVirt/ReproZip/Themis/LangGraph with an LLM wrapper.

---

## 1. Deepest Systems Problem

The hidden systems problem is **causal control over partially replayable executions**.

Traditional replay systems assume one of three worlds:

1. **Process replay**: capture enough low-level nondeterminism to replay a process or VM.
   Examples: ReVirt, VMware replay, rr.

2. **Workflow replay**: record task inputs/outputs and deterministically replay a DAG.
   Examples: Temporal-style workflow engines, provenance systems, ML pipelines.

3. **Environment packaging/reproducibility**: freeze dependencies, filesystem state, packages, and execution metadata.
   Examples: ReproZip, containers, Nix, artifact evaluation tooling.

Agent executions violate all three assumptions.

An autonomous agent trajectory is:

- **Long-horizon**: thousands of steps, often over hours or days.
- **Externally coupled**: tool calls, APIs, repos, browser state, tickets, search indexes, model endpoints.
- **Semantically nondeterministic**: LLM sampling, provider routing, tokenizer/model revision changes, batching artifacts.
- **Partially observable**: some services expose inputs/outputs but not internal state.
- **Partially controllable**: you can replay a tool response, but maybe not the actual service state.
- **Branchable**: the interesting question is often “what if this one decision/tool result/retrieval result had differed?”
- **Layered**: nondeterminism can arise from sampler RNG, model serving, retrieval, tool transport, filesystem, scheduler, kernel, clock, or mutable world state.

So the real problem is not “find the bad step.” It is:

> **Build a runtime that exposes agent execution as a causally structured object whose dependencies can be captured, replayed, substituted, and re-executed at chosen boundaries.**

That is more fundamental than debugging. Debugging becomes one application.

The systems contribution must answer:

- What is the unit of replay?
- What state must be captured at each boundary?
- Which nondeterministic inputs are recordable versus reconstructable versus unreplayable?
- How do you define equivalence of two executions?
- How do you bound storage and replay cost?
- How do you safely branch from a prior execution point?
- How do you attribute divergence to a causal layer without pretending full determinism exists?

If DET_8 is framed as “git bisect for failures,” reviewers will say: nice tool, obvious metaphor, insufficient systems depth. If framed as **counterfactual replay runtime for externally coupled agent computations**, it has a stronger chance.

---

## 2. Minimal Runtime Abstraction

The minimal abstraction is not “trace logging.” It is a **replayable execution capsule with causal boundaries**.

A plausible abstraction:

```text
AgentStep {
  logical_time
  parent_step
  agent_state_ref
  prompt_context_ref
  model_invocation {
    model_id
    provider
    parameters
    seed_or_sampling_metadata
    request
    response
    serving_metadata
  }
  tool_invocations[]
  retrieval_invocations[]
  filesystem_delta
  environment_observations
  declared_dependencies
  replay_policy
}
```

But the key is not the schema. The key is the runtime contract:

> At every agent boundary, the runtime must separate **decision state**, **external observations**, and **side effects**, and assign each one a replay mode.

Replay modes should be first-class:

| Mode | Meaning |
|---|---|
| `recorded` | Use the exact previously observed value. |
| `recomputed` | Re-run the operation under current state. |
| `mocked` | Substitute synthetic or edited value. |
| `snapshotted` | Restore prior state and re-run. |
| `opaque` | Known dependency, cannot be replayed faithfully. |
| `nondeterministic` | Runtime records outcome but cannot control source. |

The minimal runtime abstraction therefore consists of:

1. **Causal execution log**
   Records agent decisions, model calls, tool calls, retrievals, state transitions, side effects, and dependency edges.

2. **Replay boundary**
   A well-defined point where execution can be resumed from captured state.

3. **Externalization layer**
   Tool/model/retrieval/world interactions must go through interceptors that record enough metadata to replay or substitute results.

4. **State capsule**
   Captures agent memory, prompt context, local filesystem deltas, open task metadata, relevant environment state, and references to immutable artifacts.

5. **Branch operator**
   Allows `resume(step_id, overrides)`.

6. **Divergence predicate**
   Defines when two executions differ meaningfully: output token difference, tool sequence difference, task success difference, state delta difference, etc.

7. **Cost model**
   Storage, replay time, recomputation cost, snapshot frequency, and trace growth.

Without these, DET_8 is a debugging UI. With these, it becomes a systems runtime.

---

## 3. Are Replay, Counterfactuals, Snapshotting, Trace Storage, And Partial Re-Execution Coherent?

Yes, but only if they are organized around one central abstraction:

> **Branchable replay of externally coupled agent executions.**

Otherwise they look disconnected.

A hostile reviewer will reject a paper that says:

- We log traces.
- We checkpoint state.
- We replay model calls.
- We bisect failures.
- We store traces efficiently.

That is a bag of mechanisms.

A coherent systems paper says:

> Existing replay systems cannot support autonomous agents because agent executions interleave stochastic decisions, mutable external observations, and irreversible side effects. We introduce a runtime abstraction that decomposes each execution step into replayable decision state, external observations, and side-effecting actions. This enables partial replay and counterfactual branch execution with bounded capture overhead and quantified fidelity.

Then each mechanism has a necessary role:

| Mechanism | Role in coherent system |
|---|---|
| Deterministic replay | Reconstruct a prior trajectory under recorded observations. |
| Counterfactual execution | Branch from a prior state with selected substitutions. |
| State snapshotting | Avoid replaying from the beginning and support long-horizon runs. |
| Trace storage | Persist causal dependencies and large model/tool artifacts. |
| Partial re-execution | Reduce cost and isolate causal layers. |
| Failure attribution | Evaluation workload demonstrating utility. |

The unifying systems question is:

> What runtime support is necessary and sufficient to make agent executions replayable and branchable at useful granularity?

That can survive review. “We built an automated debugger” probably cannot.

---

## 4. Should Failure Attribution Be Repositioned?

Yes.

Failure attribution should be **evaluation story**, not primary contribution.

As a primary contribution, it sounds application-specific:

- coding agents only;
- diagnosis taxonomies are subjective;
- failures are benchmark-dependent;
- attribution quality may be hard to validate;
- reviewers will ask why this belongs in OSDI rather than ICSE, FSE, CHI, or an agent workshop.

As an evaluation story, it is strong:

- demonstrates the runtime’s value;
- gives concrete workloads;
- creates measurable outcomes;
- shows that branchable replay enables debugging that ordinary traces cannot.

Recommended positioning:

> The paper is not about failure attribution. The paper is about **controlled re-execution for agent systems**. Failure attribution is one downstream use case used to evaluate whether the runtime exposes useful causal structure.

Final recommendation at end: **Failure Attribution = Evaluation Story**, possibly with a benchmark artifact, but not core.

---

# Framing Evaluation

## A. Deterministic Replay Runtime for Autonomous Agents

**Systems Novelty: 7/10**

This is the cleanest systems framing, but it directly enters the territory of ReVirt, rr, VMware replay, ReproZip, workflow replay, and provenance systems. Novelty depends on proving that agent executions require a different replay abstraction because model calls, tool calls, retrieval, and mutable external services cannot be captured by process-level or VM-level replay alone.

**Research Defensibility: 7/10**

Defensible if the paper is precise about the replay contract and honest about fidelity limits. Weak if it claims full deterministic replay of agents, because LLM backends and external services are often opaque.

**Publication Potential**

- Best venue: EuroSys or OSDI.
- Acceptance probability: 18-25% if executed well; below 10% if it is merely logging plus replay wrappers.

**Long-Term Platform Value**

High. A replay runtime could become foundational infrastructure for agent testing, debugging, regression analysis, auditing, and compliance.

**Strongest Hostile-Reviewer Attack**

“This is rr/ReVirt/ReproZip for LangChain. You record inputs and outputs of nondeterministic calls and replay them. That is standard record/replay. The paper lacks a new abstraction or hard systems result.”

**Strongest Defense**

“Existing replay systems capture low-level execution or package environments, but they do not model agent executions as layered interactions among model sampling, retrieval state, tool side effects, memory, and mutable world observations. Our contribution is a replay contract and runtime that exposes these dependencies at semantic boundaries, supports selective substitution, and quantifies replay fidelity/cost across long-horizon autonomous workloads.”

**Verdict**

Strong candidate, but must avoid overclaiming determinism. “Deterministic replay” is a dangerous title because reviewers will demand exactness.

---

## B. Counterfactual Execution Engine for Long-Horizon Agent Trajectories

**Systems Novelty: 8/10**

This is the strongest framing. It moves beyond ordinary replay into **branchable, partially controlled re-execution**. Prior art exists in deterministic replay, provenance, what-if analysis, workflow systems, causal debugging, and ML experiment tracking, but counterfactual execution for long-horizon autonomous agents is less saturated.

**Research Defensibility: 8/10**

Defensible if the system defines branch points, replay modes, divergence predicates, and a cost/fidelity model. It will be attacked as “debugging,” but the systems abstraction is stronger than failure classification.

**Publication Potential**

- Best venue: OSDI or EuroSys.
- Acceptance probability: 22-32% with a strong implementation and evaluation.
- SOSP possible but harder, probably 10-15% unless the abstraction is unusually crisp.

**Long-Term Platform Value**

Very high. This could become reusable infrastructure for regression testing, safety evaluation, incident analysis, prompt/model migration, agent CI, and reproducibility.

**Strongest Hostile-Reviewer Attack**

“Counterfactual execution is just replay with edited inputs. The paper dresses up a debugging workflow as a runtime contribution. There is no general systems principle beyond checkpoint, log, and rerun.”

**Strongest Defense**

“The challenge is not editing inputs; it is making externally coupled, stochastic, side-effecting agent trajectories branchable without requiring full VM-level capture or full service determinism. The paper introduces a minimal runtime abstraction that separates decision state, observations, and side effects, enabling selective replay across causal layers with measured fidelity and bounded overhead.”

**Verdict**

Best framing. It naturally subsumes deterministic replay, snapshotting, trace storage, and partial re-execution. It also demotes failure attribution to a compelling application.

---

## C. Agent State Checkpointing and Recovery System

**Systems Novelty: 5/10**

Checkpoint/restart is ancient and heavily studied. Agent-specific checkpointing is useful, but the framing risks looking incremental relative to process checkpointing, VM snapshots, workflow engines, serverless checkpointing, ML training checkpointing, and recent LLM serving/memory systems like Mooncake and LMCache.

**Research Defensibility: 5/10**

Defensible as infrastructure, but weak for top systems venues unless there is a genuinely new consistency model for agent state and external side effects.

**Publication Potential**

- Best venue: MLSys or EuroSys workshop; maybe ASPLOS if tied to memory/runtime efficiency.
- Acceptance probability: 8-15% at EuroSys/OSDI; lower at SOSP.
- MLSys: 15-20% if tied to efficient long-running LLM agent execution.

**Long-Term Platform Value**

Medium to high. Useful infrastructure, especially for long-running agents, but less intellectually distinctive.

**Strongest Hostile-Reviewer Attack**

“This is checkpoint/restart for a Python workflow with LLM calls. The hard problems were solved decades ago. The agent-specific pieces are engineering glue.”

**Strongest Defense**

“Agent state is not process state: it includes prompt history, memory compaction, external observations, irreversible tool calls, retrieval snapshots, and model invocation metadata. We provide a consistency model for recovering long-horizon agent executions under partial external replayability.”

**Verdict**

Too narrow if primary. Better as one mechanism inside B.

---

## D. Agent Trace Operating System

**Systems Novelty: 6/10**

Potentially ambitious, but “operating system” will provoke skepticism. Trace persistence, scheduling, observability, and replay are known ideas. The framing risks sounding like platform branding rather than a precise systems contribution.

**Research Defensibility: 5/10**

Weak unless the paper defines a hard abstraction comparable to a trace kernel, execution substrate, or provenance runtime. Reviewers dislike vague “OS for X” claims.

**Publication Potential**

- Best venue: EuroSys or NSDI if focused on distributed observability.
- Acceptance probability: 8-18%, highly execution-dependent.
- OSDI/SOSP: low unless narrowed.

**Long-Term Platform Value**

High if actually built. A trace substrate for agents could be valuable across debugging, auditing, evaluation, and compliance. But platform value is not enough for a systems paper.

**Strongest Hostile-Reviewer Attack**

“This is a trace database plus orchestration layer. Calling it an OS is marketing. The paper lacks a crisp problem statement and measurable systems claim.”

**Strongest Defense**

“Agent systems need a persistent execution substrate because their control plane is trace-derived: replay, scheduling, audit, memory, recovery, and branch execution all operate over execution history. We define trace as the kernel object and show that multiple runtime services can be implemented efficiently over it.”

**Verdict**

Good long-term product/platform direction, risky paper framing. Too broad for a first paper.

---

## E. Failure Attribution for Coding Agents

**Systems Novelty: 3/10**

As primary framing, weak. Failure attribution, debugging taxonomies, coding-agent diagnosis, and root-cause labels are application-facing. Reviewers will cite software engineering debugging, program slicing, provenance, causal debugging, and recent agent observability systems.

**Research Defensibility: 3/10**

Low for OSDI/SOSP/EuroSys. Better for ICSE/FSE, an agent evaluation venue, or an ML systems workshop if paired with a strong dataset.

**Publication Potential**

- Best venue: ICSE/FSE/ASE, not OSDI/SOSP.
- Acceptance probability at OSDI/SOSP/EuroSys: 3-8%.
- MLSys: 8-12% if tied to model/tool evaluation, still borderline.

**Long-Term Platform Value**

Medium. It may produce useful labels, dashboards, and debugging methods, but likely not a reusable systems substrate.

**Strongest Hostile-Reviewer Attack**

“This is an application study of coding-agent failures with a debugging tool. The systems mechanisms are straightforward logging and replay. The contribution belongs in software engineering or agent evaluation, not a top systems venue.”

**Strongest Defense**

“Failure attribution is only the motivating workload; the underlying runtime supports controlled re-execution of externally coupled agent trajectories. Coding agents are a demanding testbed because they combine repositories, tools, model calls, tests, and mutable state.”

**Verdict**

Do not use as the paper’s center. Keep it as evaluation.

---

# Ranking

## 1. B. Counterfactual Execution Engine for Long-Horizon Agent Trajectories

Best combination of novelty, defensibility, and platform value. It naturally unifies replay, snapshotting, trace storage, branch execution, and attribution.

## 2. A. Deterministic Replay Runtime for Autonomous Agents

Strong and clear, but vulnerable to prior-art attacks. Also “deterministic” may be too strong because agent environments are only partially controllable.

## 3. D. Agent Trace Operating System

High platform ambition but too vague and marketing-prone. Could be a future umbrella after the core abstraction is proven.

## 4. C. Agent State Checkpointing and Recovery System

Useful mechanism but not enough as the main paper unless the consistency model is exceptional.

## 5. E. Failure Attribution for Coding Agents

Weakest for systems venues. Strong as a use case, weak as a contribution.

---

# Recommended Paper Title

**Branchable Replay for Long-Horizon Autonomous Agents**

Alternative, slightly more systems-heavy:

**Controlled Re-Execution of Externally Coupled Agent Trajectories**

Best title for OSDI/EuroSys:

**Branchable Replay: Controlled Re-Execution for Long-Horizon Agent Systems**

This avoids overclaiming full determinism while making the systems contribution clear.

---

# Per-Venue Analysis

## OSDI

**Would Accept? Borderline → Yes if crisp**

OSDI could accept this if the abstraction is clean, the implementation is real, and the evaluation shows that existing replay/provenance/workflow systems fail on agent workloads.

**Reviewer Prior Art Attacks**

- rr: deterministic user-space replay.
- ReVirt: VM-level replay.
- ReproZip: reproducible execution packaging.
- Themis: testing and nondeterminism/control in distributed systems.
- Temporal/workflow replay systems.
- LangGraph/OpenHands/AutoGen as existing agent orchestration substrates.

**Evidence Needed to Flip to Yes**

- Show that process/VM replay is insufficient because the relevant nondeterminism is semantic and externally mediated.
- Demonstrate branch replay across model, retrieval, tool, filesystem, and world-state layers.
- Quantify overhead: capture cost, storage growth, replay latency, branch cost.
- Show meaningful causal localization with fewer re-executions than naïve replay.
- Provide a clear replay fidelity taxonomy instead of pretending all runs are exactly deterministic.

## SOSP

**Would Accept? Borderline/No**

SOSP demands a sharper intellectual leap. “Replay for agents” may be viewed as timely but not deep enough unless the abstraction is exceptional.

**Reviewer Prior Art Attacks**

- ReVirt and VM replay.
- Deterministic replay literature broadly.
- Distributed systems provenance.
- Program slicing/causal debugging.
- Workflow engines.
- Recent agent runtime systems.

**Evidence Needed to Flip to Yes**

- A formal model of externally coupled stochastic execution.
- A minimality argument for the runtime abstraction.
- A theorem or strong empirical result around replay fidelity, branch equivalence, or bounded search.
- A system that changes how future agent runtimes are built, not just a tool layered on one framework.

## ASPLOS

**Would Accept? Borderline/No**

ASPLOS is less natural unless the paper has a strong runtime architecture, storage hierarchy, LLM serving interaction, or hardware/software angle.

**Reviewer Prior Art Attacks**

- Checkpoint/restart systems.
- Runtime tracing.
- ML serving caches like LMCache and Mooncake.
- Deterministic replay systems.
- Program execution record/replay.

**Evidence Needed to Flip to Yes**

- Deep runtime mechanisms: efficient snapshotting, incremental replay, memory hierarchy for traces, scheduler for branch execution.
- Low overhead under realistic long-running workloads.
- Interaction with model-serving nondeterminism or kernel batching.
- Clear architectural insight, not just orchestration.

## MLSys

**Would Accept? Borderline/Yes**

MLSys may be receptive because agent systems are within scope, but the paper must avoid becoming benchmark-centric. MLSys reviewers may value practical infrastructure for LLM agents.

**Reviewer Prior Art Attacks**

- LangGraph, AutoGen, OpenHands.
- Agent observability/debugging tools.
- LMCache, Mooncake, LLM serving/memory systems.
- ML experiment tracking and lineage systems.

**Evidence Needed to Flip to Yes**

- Strong agent workloads across coding, research, browser, and tool-heavy tasks.
- Demonstrate model migration, prompt regression, and tool regression use cases.
- Show runtime overhead is acceptable for production agent infrastructure.
- Compare against existing agent tracing and observability systems.

## EuroSys

**Would Accept? Yes/Borderline**

EuroSys is probably the best fit. It is receptive to pragmatic systems with a clean abstraction and strong implementation.

**Reviewer Prior Art Attacks**

- ReproZip and reproducibility systems.
- rr/ReVirt.
- Workflow replay.
- Provenance systems.
- Distributed tracing systems.

**Evidence Needed to Flip to Yes**

- A precise runtime abstraction.
- A real implementation integrated with at least two agent frameworks.
- Storage/replay/cost evaluation over long trajectories.
- Demonstrate that branchable replay supports multiple applications: debugging, regression testing, audit, recovery.
- Make limitations explicit: opaque services, irreversible side effects, provider nondeterminism.

## NSDI

**Would Accept? Borderline/No**

NSDI is plausible only if the paper emphasizes distributed external services, tool RPC replay, retrieval systems, serving endpoints, and networked environment reconstruction. Pure agent replay is less obviously NSDI.

**Reviewer Prior Art Attacks**

- Distributed tracing.
- RPC record/replay.
- Provenance in distributed systems.
- Service virtualization and API mocking.
- Workflow systems.
- Themis-like distributed testing.

**Evidence Needed to Flip to Yes**

- Show the agent as a distributed system control plane.
- Capture/replay RPC interactions across heterogeneous services.
- Handle mutable external APIs, browser sessions, retrieval indexes, and tool backends.
- Strong results on production-like distributed agent workloads.
- Clear network systems contribution beyond local trace storage.

---

# Final Recommendation On Failure Attribution

**Failure Attribution should be: (ii) Evaluation Story.**

It should not be the core contribution.

A good structure:

1. Core contribution: **branchable replay runtime for externally coupled agent trajectories**.
2. Mechanisms: causal trace, state capsules, replay policies, snapshotting, partial re-execution, branch scheduler.
3. Evaluation applications:
   - failure attribution for coding agents;
   - regression testing across model/prompt/tool versions;
   - replay-based audit;
   - recovery from interrupted long-horizon tasks;
   - counterfactual analysis of retrieval/tool/model layers.

Do not remove failure attribution entirely. It is a powerful motivating use case. But as the headline, it will get killed by hostile systems reviewers.

The paper should be DET_8 only if DET_8 means:

> **A runtime for controlled, branchable replay of nondeterministic agent executions.**

Not:

> **A bisect tool for debugging coding-agent failures.**
