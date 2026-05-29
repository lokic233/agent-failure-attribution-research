# 8 Underexplored Agent-Infra Research Directions
*(angle: reproducibility, determinism, long-horizon state — beyond simple replay)*

Pre-amble on what the seeds A–K already cover and what I'm deliberately steering AWAY from: byte-level replay, prefix-cache plumbing, generic checkpoint/sandbox, tool-call provenance for files. Each idea below targets the *agent-specific* structure that classic determinism work (rr, ReVirt, ReproZip, DEMI) does NOT capture.

---

## IDEA_DET_1: Bisimulation Replay — Equivalence Classes for Agent Traces
**Core thesis:** Replay of LLM agents should not be byte-exact; it should be *behaviorally bisimilar* — two traces are "the same run" if at every decision point they take a tool action drawn from the same canonicalized equivalence class.
**Mechanism:** At each LLM decision, record (a) tool name, (b) semantic signature of args (normalized SQL AST, canonicalized URL+params, embedding-quantized free text), (c) post-tool state hash. On replay, accept new model output if its tool call hashes to same equivalence class; if not, *steer* via constrained decoding (logit bias) before falling back to record-mode. 3-tier outcome: BISIMILAR / STEERED / DIVERGED.
**Closest verified prior art:** DFAH (Khatchadourian, 2026); LangGraph time-travel (2024); classical bisimulation (Milner, 1980).
**Surviving delta:** DFAH measures determinism scalar-style; we *define and exploit* an equivalence relation, plus add steering — a continuum between record-replay and free-rerun.
**72h P0:** SWE-Bench-Lite + WebArena, ~200 trajectories from Claude. 3 signature functions. Re-run 5× temp=1.0; measure byte-exact / bisimilar / bisimilar-after-steering replay rates. Hypothesis: 30/70/92%.
**Artifact (2-4mo):** `bisimreplay` Python decorator + benchmark of 1k traces.
**Target venue:** MLSys.
**Strongest attack:** "Equivalence relation hand-crafted." Defense: parameterized signature granularity, plot precision/recall curve.

## IDEA_DET_2: Prompt-Git — Semantic Cache Invalidation Across Prompt Edits
**Core thesis:** Prompt source code deserves a Git-like object model where cache entries are invalidated by *semantic dependency*, not byte-edit.
**Mechanism:** Parse prompt → typed AST (system_role, tool_descriptions[], examples[], instruction_clauses[], output_schema). Each cached artifact carries minimal-dependency-set computed via attention attribution + tool-arg taint. Prompt edit → AST diff → only invalidate cache entries whose dep-set intersects affected nodes.
**Closest verified prior art:** LMCache (2024); VectorQ adaptive semantic caching (2025); PromptLayer/Langfuse (2024).
**Surviving delta:** PromptLayer tracks; we compute *which downstream artifacts survive* — Git's commit log vs Bazel's incremental rebuilds.
**72h P0:** Top-50 OpenHands/Aider system prompts. AST diff. 1000 agent runs across 20 prompt edits. Measure cache hit rate vs byte-prefix / "everything past first edit" / AST-dependency. Target: 4–6× hit-rate improvement on SWE-Bench-Verified.
**Artifact (2-4mo):** `prompt-git` CLI/library, OpenAI/Anthropic/vLLM adapters.
**Target venue:** EuroSys or ASPLOS.
**Strongest attack:** "Attention attribution unreliable." Defense: only as recall booster on top of static taint; soundness from static side.

## IDEA_DET_3: CAP-for-Agents — Consistency Model Across LLM ↔ Tool ↔ Filesystem
**Core thesis:** Agent execution is implicitly a distributed system across model KV-state, tool-result cache, external FS/DB; currently no defined consistency model → silent corruption on partition/retry.
**Mechanism:** Three observers — Model, Tool-runtime, World. HLC on every (prompt, tool-call, world-state) triple. Three modes: Strong (LLM sees ≥last world commit; 2PC tool↔FS), Bounded-Stale (≤k steps old; idempotent-keyed), Causal. Implementation: content-addressed FS overlays + tool-result log with HLC stamps.
**Closest verified prior art:** Inngest (2024), Temporal (2019), LangChain Deep Agents (2025), classical CAP/PACELC.
**Surviving delta:** Existing systems give "exactly-once" as a slogan; we deliver formal consistency hierarchy + empirical measurement of how often production agents silently violate strong consistency.
**72h P0:** Aider + OpenHands on 200 SWE-Bench tasks. Inject crashes/retries at every tool boundary. Quantify divergent file states / duplicate side effects / phantom reads. Hypothesis: ≥15% of multi-tool tasks exhibit anomaly.
**Artifact (2-4mo):** `agent-consistency` runtime shim with HLC + overlayfs + `with consistency.strong():` API.
**Target venue:** SOSP or NSDI.
**Strongest attack:** "Just use Temporal." Defense: Temporal can't see the model's KV/context observer; we show concrete bugs from ignoring it.

## IDEA_DET_4: Agent JIT — Trace-Specialized Plan Compilation
**Core thesis:** After observing N successful traces of an agent on a workload class, compile the agent into a *restricted-DSL plan* with LLM calls reserved only for residual decision points → 10–50× speedup with bounded behavioral drift.
**Mechanism:** Profiler identifies deterministic tool sequences, always-one-way branches, pure-function params. Compiler emits TracePlan: typed DSL where most nodes are concrete functions, minority are `llm_call(prompt, fallback_to_full_agent)`. Cheap classifier guards decide JIT-vs-deopt. Inspired by tracing JITs (PyPy/V8) adapted to LLM-decision-as-bytecode.
**Closest verified prior art:** Mem^p (2025), CompileAgent (2025), Agentic Compilation (2026), LLM-Compiler (Meta, 2024).
**Surviving delta:** Existing work compiles from spec or caches whole-trace; nobody does *trace-driven specialization with deopt guards*. Deopt mechanism is the systems contribution.
**72h P0:** WebArena + SWE-Bench-Lite, 50 traces × 20 categories. Hand-build TracePlan for 3 categories. Measure plan-coverage / speedup / deopt rate / success-rate delta.
**Artifact (2-4mo):** `agentjit` tracer + DSL interpreter + guard synthesis.
**Target venue:** ASPLOS.
**Strongest attack:** "Workloads not repetitive enough." Defense: measure on BFCL-v3+AppWorld+customer-support; even 30% category-coverage gives sharp drop because JITed paths are 50× faster.

## IDEA_DET_5: Provenance for Reasoning, Not Just I/O
**Core thesis:** Current agent provenance captures *what was read/written* but not *why a decision was made*; we need structural log of model's reasoning chain — auditable and queryable.
**Mechanism:** Each LLM decision → reasoning record: (a) attention-attributed input token set driving chosen tool/args, (b) alternative actions ranked by logit, (c) for CoT models, structural CoT-segment graph (claim → evidence-citation edges). Reasoning DAG alongside tool-I/O DAG. Query language: `WHY(action=delete_file)`. Content-addressed Merkle storage = tamper-evident.
**Closest verified prior art:** OpenTelemetry GenAI (2025), Captum/IG (2017), ProvDB (2017), AgentSentry (2026).
**Surviving delta:** OTel spans flat; we contribute typed graph schema + query language + tamper-evident storage. Captum gives primitive; we make it production-cheap and queryable across millions of runs.
**72h P0:** vLLM wrapper, capture top-5 logit alternatives + single-step input-erasure attribution. 100 SWE-Bench tasks Llama-3.1-70B. Measure storage cost / attribution latency / 5 case studies of wrong tool choice explained.
**Artifact (2-4mo):** `whyagent` runtime + UI + DSL.
**Target venue:** EuroSys / HotOS / OSDI.
**Strongest attack:** "Attribution unfaithful." Defense: don't claim mechanistic truth; consistent, queryable, tamper-evident audit signal evaluated by user-study debug-time.

## IDEA_DET_6: Long-Horizon Memory as Storage System (LSM-for-Agents)
**Core thesis:** Multi-day agents need real *memory storage substrate* with compaction, GC, tiering — current implementations (MemGPT/Letta/Mem0) borrow OS-paging metaphors but lack LSM-tree write-amp analysis and crash-consistency.
**Mechanism:** LSM tree: L0=context window (in-RAM, append), L1=summarized episodes (vector+structured KV), L2=long-term knowledge graph, L3=cold archive. Compaction = LLM summarization with explicit write-amp accounting. GC via recall traces (demote unretrieved). Crash consistency via WAL of memory mutations. Show formally MemGPT/Letta lose recent learnings on crash without WAL.
**Closest verified prior art:** MemGPT (2023), MEMTIER (2026), Mem0 (2025), LSM literature (O'Neil 1996, RocksDB).
**Surviving delta:** Bring LSM rigor — write-amp, compaction triggers, crash recovery, tombstone GC — to agent memory. Existing work treats compaction as "summarize when full"; we treat it as tunable storage policy.
**72h P0:** LongMemEval / EngramaBench (2026), 30-day horizons. 3 policies: size-tiered / leveled / time-windowed. Measure write-amp / recall accuracy / recovery-time. Hypothesis: leveled gives 2× lower write-amp at equal accuracy.
**Artifact (2-4mo):** `agentlsm` embeddable lib backing Letta/LangGraph + crash-stress harness.
**Target venue:** EuroSys or FAST.
**Strongest attack:** "LLM-summarization-as-compaction is algorithmic, not systems." Defense: contribution is policy framework + crash consistency + write-amp accounting; show 5× cost/quality knob range that algorithm-only paper can't.

## IDEA_DET_7: Speculative Agent State Machines — Dependency-Aware Speculation
**Core thesis:** Token-level spec decoding heavily mined; next frontier is *agent-decision-level speculation* — speculatively executing branches of agent's plan in parallel under dependency-aware abort/commit.
**Mechanism:** Plan-DAG with high-confidence next-action prediction + likely follow-up tool. Immediate action runs normally; follow-up runs in COW sandbox. Next LLM decision: confirm → commit COW; else abort. STM-style dependency tracker detects when speculation reads state actual next-action wrote. Side-effecting tools gated by confidence threshold + per-tool rollback flag.
**Closest verified prior art:** LLM-Compiler (2024), Act While Thinking (2026), STM (Shavit & Touitou 1995), Mooncake (2024).
**Surviving delta:** Existing speculative tool exec only safe/idempotent or requires annotation. We provide typed effect system + STM dependency tracking → speculation across stateful tools with provable rollback.
**72h P0:** ToolBench/BFCL-v3. 2-step lookahead speculator running most-likely next-tool in COW FS while LLM still generating next decision. Measure hit rate / latency reduction / rollback cost. Hypothesis: 35–50% hit rate, 1.4–1.8× latency reduction.
**Artifact (2-4mo):** `specagent` runtime with COW FS sandbox + STM tracker + tool-effect-type registry.
**Target venue:** ASPLOS or MLSys.
**Strongest attack:** "Side effects make speculation unsafe." Defense: classify tools by effect type, only speculate sound-rollback ones; ≥60% of real workload tool calls are read-only or rollbackable.

## IDEA_DET_8: Determinism Bisect — Root-Cause Localization in Trace Divergence  ⭐ TOP PICK
**Core thesis:** When two runs of same agent on same input diverge, `git bisect`-style binary search across causal layers (sampler RNG / kernel-batch / tool RPC / retrieval / world state) localizes divergence source automatically — turning debugging nightmare into one-command tool.
**Mechanism:** Layered nondeterminism stack: L0=fp/kernel order, L1=sampling RNG, L2=tool RPC, L3=retrieval index, L4=world/clock. Each has *pin* op (L0: deterministic kernels; L1: fix seed; L2: record-replay; L3: snapshot; L4: virtual clock). On divergence, re-run with progressively more layers pinned, report first layer where divergence vanishes = root cause. Plus *minimum-pin-set* algorithm for smallest combination sufficient for byte-exact reproduction.
**Closest verified prior art:** Atil et al. (2025), LLM-42 (2026), DFAH (2026), rr (Mozilla 2017), git bisect (Torvalds 2007).
**Surviving delta:** First tool treating agent nondeterminism as *layered hierarchy* with automated localization — `git bisect` analog for agent stacks. Min-pin-set is novel and practically valuable.
**72h P0:** Implement L1, L3, L4 pins (cheapest) on Llama agent + ToolBench. Inject deliberate divergences at each layer. Measure bisect localization accuracy + runtime. Then add L0 via deterministic kernels (vLLM hooks).
**Artifact (2-4mo):** `agentbisect` CLI: `agentbisect run --agent X --input Y --runs 20` → divergence-source report + recommended pin set. Adapters for vLLM/llama.cpp/OpenAI, FAISS/Chroma, common tool RPCs.
**Target venue:** OSDI or EuroSys (debugging-tools have long history; rr/ReVirt/DEMI).
**Strongest attack:** "Just always pin everything." Defense: full pinning 5–20× slower, kills cache, incompatible with prod; min-pin-set is the practical contribution.

## RECOMMENDED TOP-3 (researcher fit × novelty × defendability):
1. **IDEA_DET_8 (Determinism Bisect)** — strongest researcher-fit, clearest tool artifact, OSDI-class.
2. **IDEA_DET_3 (CAP-for-Agents)** — most ambitious, SOSP-class; "find real anomalies in production agents" is a paper by itself.
3. **IDEA_DET_1 (Bisimulation Replay)** — clean theoretical contribution + practical replay tool; uses constrained-decoding skill without making KV-cache the thesis.

IDEA_DET_4 (Agent JIT) and IDEA_DET_6 (LSM-for-Agents) are strong alternatives.
