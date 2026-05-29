# Adversarial Trial: D — Deterministic Agent Replay

**Idea:** Replay prompts, model outputs, tool I/O, fs, env, network.
**Date:** 2026-05-29

---

## 1. The Sharp Claim (one sentence)

A full-stack record-replay runtime for coding agents that captures LLM API responses, tool invocations/outputs, filesystem diffs, environment variables, and network I/O, enabling bit-exact session replay, partial re-execution from arbitrary checkpoints, and counterfactual model substitution.

## 2. Mechanism (specific, implementable)

**Recording layer** (intercept at agent-environment boundary):
- **LLM calls:** Proxy all LLM API requests/responses through a recording shim. Capture request body (model, messages, tools, temperature, seed), response body (tokens, tool_calls, finish_reason), latency, and HTTP headers. Store as content-addressed cassettes keyed by (model, message_hash, tool_schema_hash).
- **Tool I/O:** Wrap every tool invocation (shell exec, file read/write, browser action, HTTP fetch) with a recorder that captures (tool_name, args, stdout, stderr, exit_code, wall_time, side_effects). Side effects include filesystem diffs (before/after hashes of touched paths) and network transcripts.
- **Filesystem:** At session start, snapshot the workspace via content-addressed tree hash (like git tree objects). After each tool call that mutates files, record an incremental diff (path, old_hash, new_hash, content_delta). Support full snapshot at configurable intervals via overlay-fs or btrfs snapshots.
- **Environment:** Record env vars, working directory, PATH, timestamps (mock `date`/`time` via LD_PRELOAD or similar), random seeds.
- **Network:** For external HTTP(S) calls made by tools, record request/response pairs (VCR-style cassette). For non-HTTP traffic, record at socket level.

**Replay engine:**
- **Exact replay:** Feed recorded LLM responses and tool outputs back to the agent framework. Agent code re-executes but all non-deterministic inputs come from the recording. Verify that agent decisions (tool calls, file edits) match the recording; flag divergence.
- **Partial replay / fork:** Restore filesystem to checkpoint at step N (from recorded diffs), load conversation history up to step N, then switch from recorded inputs to live execution. This enables "what if I used a different model from step 5 onward?"
- **Counterfactual substitution:** Replace the LLM cassette with a live call to a different model while keeping all prior tool outputs fixed. Measure behavioral divergence (different tool calls, different edits, different test outcomes).

**Storage format:** A replay journal is a sequence of `(step_id, event_type, recorded_input, recorded_output, fs_checkpoint_ref)` tuples, stored as newline-delimited JSON with content-addressed blobs for large payloads (file contents, LLM responses). Total overhead target: <5% wall-clock during recording, <2x storage vs. raw conversation logs.

## 3. Public Prior Art (>=4 entries)

### 3.1 AgentRR — "Get Experience from Practice: LLM Agents with Record & Replay"
- **Citation:** Feng et al., arXiv:2505.17716, May 2025 (SJTU)
- **URL:** https://arxiv.org/abs/2505.17716
- **Mechanism overlap:** Directly applies the record-and-replay paradigm to LLM agents. Records the agent's interaction trace (prompts, tool calls, decisions, environment responses) during task execution. Replays recorded experiences to guide agent behavior on subsequent tasks. Features multi-level experience abstraction and a "check function" for safety during replay.
- **Surviving delta:** AgentRR uses replay for *behavioral guidance* — distilling traces into reusable "experience" to improve future performance on similar tasks. It does NOT provide bit-exact deterministic reproduction of a session, does NOT mock LLM responses for exact replay, does NOT checkpoint filesystem state, and does NOT support counterfactual model substitution. AgentRR is a learning system; Idea D is a debugging/testing system. However, the recording format and the core "record agent traces for replay" framing overlap almost entirely.

### 3.2 Replayable Financial Agents — Determinism-Faithfulness Assurance Harness
- **Citation:** arXiv:2601.15322, January 2025 (IBM Client Engineering)
- **URL:** https://arxiv.org/abs/2601.15322
- **Mechanism overlap:** **DIRECT HIT.** Records tool calls, model outputs, and external API responses for financial LLM agents. Replays sessions with mocked external I/O to verify determinism and faithfulness. Measures "output drift" — how much agent behavior diverges across replays. The core mechanism (record all external I/O, mock on replay, check for divergence) is exactly the proposed approach.
- **Surviving delta:** Scoped to financial agents, not coding agents. Does not checkpoint filesystem state or support partial replay / fork-from-step-N. No counterfactual model substitution. No workspace-level environment capture. The delta is domain (coding vs. finance) and depth (full-stack environment capture vs. API-level mocking).

### 3.3 Crab — Semantics-Aware Checkpoint/Restore for Agent Sandboxes
- **Citation:** arXiv:2604.28138, April 2025
- **URL:** https://arxiv.org/abs/2604.28138
- **Mechanism overlap:** Builds on CRIU to provide fast checkpoint/restore of agent sandbox environments. Understands agent-level constructs (not just raw process state). Enables branching (try multiple approaches from same checkpoint) and fast environment restoration. Directly addresses the "filesystem state and environment" layer of agent replay.
- **Surviving delta:** Crab is the environment layer only — it does not record or replay LLM conversations, tool call sequences, or agent decisions. It is a complementary building block, not a competing system. However, combining Crab with a trace recorder (like Replayable Financial Agents) covers most of Idea D's mechanism.

### 3.4 LangGraph Persistence / Time-Travel Debugging
- **Citation:** LangChain/LangGraph documentation, 2024+
- **URL:** https://docs.langchain.com/oss/python/langgraph/persistence
- **Mechanism overlap:** Built-in checkpointing for agent state graphs. Every step is checkpointed to a persistence backend. Supports "time-travel" — resuming execution from any past checkpoint with potentially modified state. Checkpoints capture the full graph state (messages, tool results, intermediate values).
- **Surviving delta:** Framework-specific (LangGraph only). Does not mock external I/O for deterministic replay. Does not capture filesystem state outside the graph. No support for cross-framework or cross-model replay. But the checkpoint-and-resume-from-any-point capability is exactly the "partial replay / fork" mechanism proposed.

### 3.5 rr Debugger — Process-Level Record and Replay
- **Citation:** O'Callahan et al., "Engineering Record And Replay For Deployability," USENIX ATC 2017
- **URL:** https://rr-project.org/ / https://github.com/rr-debugger/rr
- **Mechanism overlap:** Gold standard for system-level record-replay. Records all non-deterministic inputs (syscalls, signals, thread scheduling, rdtsc) and replays bit-exactly. The architectural pattern (intercept non-determinism at environment boundary, record, replay by feeding back recorded values) is exactly what Idea D proposes, lifted to the agent abstraction level.
- **Surviving delta:** rr operates at the process/syscall level, far too low for agent-level semantics. It cannot understand or manipulate agent concepts (prompts, tool calls, model selection). The delta is the abstraction level and the agent-specific features (counterfactual model swap, partial replay with environment fork).

### 3.6 SWE-agent ReplayModel + OpenHands Trajectory Replay
- **Citation:** SWE-agent (Princeton NLP, 2024+); OpenHands (All-Hands-AI, 2024+)
- **URLs:** https://github.com/princeton-nlp/SWE-agent ; https://github.com/All-Hands-AI/OpenHands
- **Mechanism overlap:** Both record detailed trajectory files AND have replay mechanisms. SWE-agent has a **`ReplayModel`** class and a dedicated **`sweagent run-replay`** CLI command that replays a recorded trajectory in a fresh Docker environment by substituting the LLM with pre-recorded actions — the exact "mock the model, re-execute tools" pattern. OpenHands has a **`replay_trajectory_path`** config option that loads and replays a trajectory before the agent responds to new instructions. SWE-agent also has `sweagent traj-to-demo` for converting trajectories to editable demos.
- **Surviving delta:** SWE-agent's replay re-executes actions in a fresh container (action-deterministic but environment observations may differ). OpenHands replay is a warm-start mechanism, not full deterministic re-execution. Neither supports counterfactual model substitution, partial replay with environment forking, or filesystem checkpointing at arbitrary steps. But the core replay loop — "feed back recorded agent decisions instead of calling the LLM" — already exists in production tools.

### 3.7 VCR-for-LLM Projects + LangSmith/Braintrust Test Cassettes
- **Citation:** LangSmith SDK (LangChain, 2024+); Braintrust SDK (2024+); tathagat22/reel, crithstudio-hash/vcr-llm (2025)
- **URLs:** https://github.com/langchain-ai/langsmith-sdk ; https://github.com/braintrustdata/braintrust-sdk-python
- **Mechanism overlap:** LangSmith uses VCR-style HTTP recording/replay for testing (records OpenAI/Anthropic API calls, replays them in CI). Braintrust records Claude Agent SDK subprocess cassettes for transport-level replay. Multiple nascent projects (reel, vcr-llm, llm-emulator) explicitly bring the VCR testing pattern to LLM APIs, supporting streaming and multiple providers. These cover the "record LLM responses, replay for determinism" layer.
- **Surviving delta:** All are test-infrastructure tools, not agent-level replay systems. They mock the HTTP layer, not the agent decision loop. No filesystem awareness, no tool I/O replay, no counterfactual support. But they demonstrate that the LLM-cassette layer is considered solved tooling, not research.

## 4. Workload Signal

**Public traces exist abundantly:**
- **SWE-bench trajectories:** Thousands of recorded coding agent runs across SWE-agent, OpenHands, Aider, and other systems. Nebius published large-scale SWE-agent trajectory datasets on Hugging Face (https://huggingface.co/datasets/nebius/SWE-agent-trajectories).
- **AgentBench / WebArena / InterCode:** Full interaction traces across coding, web, and database tasks.
- **ToolSandbox** (arXiv:2408.04682, NAACL 2025): Stateful conversational traces with tool I/O, supports trajectory comparison against references.
- **tau-bench** (arXiv:2406.12045): Three-way interaction traces (user, agent, tools).

The workload signal is strong — there are thousands of publicly available coding agent trajectories. The problem is that these trajectories already exist and nobody has built a replay engine on top of them, which suggests either (a) the demand is lower than expected, or (b) the recording formats are insufficient for true replay and the gap is engineering rather than research.

## 5. 72h P0 Experiment

**What to build:**
1. A recording shim for OpenHands or SWE-agent that wraps LLM API calls and tool invocations, storing cassettes (request/response pairs) alongside the existing trajectory format. Add filesystem snapshots (git-style tree hashes) at each tool call boundary. ~16h implementation.
2. A replay engine that loads a recorded session, feeds back cassettes instead of making live LLM/tool calls, and verifies step-by-step agreement with the original trajectory. Flag any divergence. ~12h implementation.
3. A "fork-from-step-N" mode: restore filesystem from checkpoint, load conversation up to step N, switch from cassettes to live LLM calls (possibly with a different model). ~8h implementation.

**What to measure:**
- **Replay fidelity:** What fraction of recorded SWE-bench sessions replay bit-exactly? Where does divergence occur (floating-point in tokenizer? non-deterministic tool outputs? timestamp-dependent logic)?
- **Fork utility:** Run 50 SWE-bench tasks with GPT-4o, record trajectories. Fork from the first tool-call failure and substitute Claude Sonnet. Does fork-and-switch improve resolve rate vs. full re-run?
- **Recording overhead:** Wall-clock and storage overhead of recording vs. unrecorded runs.

**What counts as a positive signal:**
- ≥90% of sessions replay without divergence through the recording shim.
- Fork-and-switch with a different model from the failure point recovers ≥20% of tasks that the original model failed, with <50% of the cost of a full re-run.
- Recording overhead <10% wall-clock, <3x storage.

## 6. Strongest Hostile Attack

**"This is Replayable Financial Agents (2601.15322) + Crab (2604.28138) applied to coding agents. The mechanism is identical: record external I/O, mock on replay, check for divergence. Crab already handles environment checkpoint/restore. The only delta is the domain (coding agents instead of financial agents) and the combination (trace replay + environment checkpoints). Domain transfer of an existing technique is not a systems contribution — it's an applications paper. Meanwhile, AgentRR (2505.17716) already frames agent record-and-replay as a first-class concept. The VCR-style HTTP recording pattern that underpins the LLM call recording is 15+ years old (Ruby VCR gem, 2010; Python vcrpy, 2012). The filesystem snapshotting is git + overlay-fs, both well-established. No component is novel; the combination is engineering. ASPLOS/SOSP reviewers will ask 'what is the systems insight?' and the answer is 'intercept at the agent-environment boundary' — which is what every record-replay system since ReVirt (2002) has done, just at a different abstraction level."**

## 7. Proponent Rebuttal

The attack correctly identifies mechanism overlap but mischaracterizes the contribution space:

1. **Replayable Financial Agents is API-level mocking only.** It records HTTP request/response pairs and replays them. It does NOT handle stateful filesystem interactions, shell command side-effects, or multi-step environment mutations that are fundamental to coding agents. A coding agent's tool calls modify files, install packages, run tests — each changing the environment for subsequent steps. The financial agent's tools (stock price lookups, portfolio queries) are stateless reads. The statefulness gap is a genuine systems challenge.

2. **Crab is environment-only, not integrated.** Crab checkpoints the sandbox but has no awareness of the agent's conversation state, tool call sequence, or LLM responses. Combining Crab with a trace replayer is the obvious suggestion but nobody has done it, and the integration raises real questions: When do you checkpoint? How do you handle tool calls that have both environment side-effects AND conversation-relevant output? How do you fork when the filesystem state depends on prior tool calls that the new model might not make?

3. **The counterfactual model substitution is genuinely novel.** No prior system supports "replay this coding agent session but swap GPT-4 for Claude at step 7 and let the new model take over from the checkpointed environment." This requires solving the partial-replay problem: restoring environment state, replaying conversation history, and switching from recorded to live execution — while handling the fact that the new model may make completely different tool calls that diverge from the recorded trajectory.

4. **The failure-attribution angle adds value.** A replay system that can fork from each step and identify which step's LLM response caused the eventual failure (by substituting alternatives) is a debugging primitive that doesn't exist.

However, this rebuttal is strained. Points 1-2 are "nobody combined these two things" arguments, which are weak for top venues. Point 3 is the strongest but may be deemed a feature, not a paper. Point 4 is actually Idea E (Failure Attribution), not Idea D.

## 8. Risk Register

1. **Prior art kills novelty (HIGH).** AgentRR + Replayable Financial Agents + Crab collectively cover the core mechanism. Reviewers at ASPLOS/SOSP will see "record-replay applied to LLM agents" and find three 2025 papers that already did it. The surviving delta (coding domain + environment integration + counterfactual swap) may be deemed insufficient.

2. **"What's the systems insight?" (HIGH).** The recording mechanism is VCR-style HTTP mocking + filesystem snapshots + environment capture. Each component is well-known. The combination is engineering. Top systems venues demand a new principle, not a new application of established principles.

3. **LLM non-determinism undermines the premise (MEDIUM).** Even with recorded LLM responses for exact replay, the moment you do anything interesting (swap model, fork from checkpoint), the new model's non-determinism means the replay immediately diverges. The system becomes "checkpoint/restore + re-execute" rather than "replay." This reduces the contribution to environment checkpointing (Crab) plus evaluation harness.

4. **Benchmark-only trap (MEDIUM).** The most publishable use of the system is evaluating models via counterfactual replay — "which model recovers better when forked from a failure point?" This is a benchmark/evaluation contribution, and the killed list explicitly excludes "benchmark-only papers."

5. **Scope creep to Idea E (MEDIUM).** The strongest novel angle (using replay to attribute failures to specific steps/model responses) is actually Idea E (Failure Attribution for Coding Agents). If the proponent leans on this for novelty, they're arguing for E, not D.

6. **72h experiment may prove the wrong thing (MEDIUM).** High replay fidelity (≥90%) proves the recording works but doesn't demonstrate research value — it shows VCR-style mocking works, which is expected. Low fidelity would be more interesting (revealing unexpected non-determinism) but would undermine the paper's premise.

7. **Replay engines already exist in production tools (MEDIUM).** SWE-agent already has `ReplayModel` + `run-replay` CLI, and OpenHands has `replay_trajectory_path`. The "record trajectories and replay them" loop is not hypothetical — it ships in the two most prominent open-source coding agents. What remains is adding environment checkpoints and counterfactual model swaps, which is incremental on top of existing systems.

8. **VCR-for-LLM is treated as solved tooling (LOW-MEDIUM).** Multiple projects (LangSmith cassettes, Braintrust cassettes, reel, vcr-llm) treat LLM response recording/replay as a testing utility. Reviewers who see these will view the LLM-cassette layer as infrastructure, not research.

## 9. VERDICT: RED

**Justification:** The core mechanism (record agent I/O, mock on replay) has direct 2025 prior art in AgentRR and Replayable Financial Agents; the environment layer is covered by Crab. The surviving delta — integration of trace replay with environment checkpointing for coding agents, plus counterfactual model substitution — is a useful engineering contribution but lacks the systems insight required for ASPLOS/SOSP/MLSys. The strongest novel angle (failure attribution via replay) is actually Idea E, not Idea D.

**If forced to salvage:** MUTATE toward Idea E (failure attribution) or merge with Idea A/G (use replay as the mechanism for validating cache correctness in agent CI loops). Standalone "deterministic replay for coding agents" is too close to published work to survive peer review at target venues.
