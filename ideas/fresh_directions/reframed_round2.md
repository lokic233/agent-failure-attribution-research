# Round-2 Reframed YELLOW → Candidate GREEN Ideas

These 5 ideas are tighter reframings of the strongest YELLOW survivors from Phase 10.
Each one strips the "X-for-agents" attack surface and locates a narrow, measurable
contribution (a proof, a measurement, a wire format, or a bound). Citations are
intentionally precise so the verifier extracts known prior art with high precision.

---

## IDEA_RF_1: Decoder Telemetry Sidechannel — A Wire-Format + Two Provably-Bounded Feedback Policies
**Core thesis:** Define a standardized in-band protocol for emitting per-decode-step telemetry as a streaming sideband in OpenAI/Anthropic SSE responses, with two reference feedback policies that have formal regret-vs-oracle bounds (not just measurements).
**Mechanism:** SSE response carries a binary sideband per token: per-token entropy, speculation-acceptance, draft-vs-target divergence, KV pressure. Two reference policies: (1) yield-on-cache-pressure with bounded recovery-time guarantee via a Lyapunov potential argument; (2) entropy-triggered Monte-Carlo rollout budgeting with a Hoeffding-bound stopping rule. Both with regret-vs-oracle proofs.
**Closest prior art (must clear):** OpenTelemetry GenAI semantic conventions (2025) — span-level metrics only, no per-token sideband, no proofs. VoltanaLLM (Yu et al., 2025) — feedback stays inside serving, not exposed to application. Helicone / Langfuse / Phoenix observability — span-level traces, no closed-loop policies. Inngest durable execution — workflow retries, not decode-time telemetry.
**Surviving delta:** The intersection of (exposed wire format) AND (closed-loop policies with regret bounds) is empty across all known prior art. OTel-GenAI is not a closed-loop. VoltanaLLM has no exposed protocol.
**72h P0:** Write wire-format spec (~30 pages), implement in vLLM as a streaming-sideband patch, two policies in OpenHands client, prove regret bound for policy 1 on synthetic Markovian KV pressure, run end-to-end measurement on H100.
**Artifact (2-4mo):** OpenInference-compatible spec PR + reference impl in vLLM and SGLang + measurement paper.
**Target venue:** OSDI 2027.
**Verifier prediction:** GREEN — wire-format protocols with formal policy bounds are unique to this contribution.

## IDEA_RF_2: OpinionShift — Empirical Measurement of Cross-Boundary Inconsistency Anomalies in Production Agent Trajectories
**Core thesis:** Measurement paper, not a system paper. Instrument the LLM↔tool↔FS observer triple in 1000+ public OpenHands SWE-Bench-Verified trajectories, define 7 anomaly classes, build a detector for each, report the empirical anomaly rate per class.
**Mechanism:** 7 anomaly classes — (1) phantom read across model context vs tool result, (2) double-side-effect across retry, (3) HLC-violating cross-agent RAG read, (4) stale-cache reads, (5) write-after-write race in tool output, (6) ordering-violation in append-only logs, (7) model-context vs filesystem state divergence. Per-class detector built on hybrid logical clocks attached to (prompt, tool_call, world_state) triples. Hand-audit 50 detector hits to compute false-positive rate.
**Closest prior art (must clear):** Sagas (Garcia-Molina & Salem 1987) — distributed transaction framework, not measurement. Temporal workflows (2020) — durable retry, no measurement of agent anomalies. CONCUR (Chen et al., arXiv 2510.04632) — measures KV congestion, not cross-observer inconsistency. PACELC (Abadi 2012) — theoretical taxonomy. AgentSentry (arXiv 2605.04785) — counterfactual safety eval per call, not anomaly measurement.
**Surviving delta:** Empirical measurement of consistency anomalies in real agent traces has zero direct prior art. Cannot be killed on prior-art grounds because the data is novel by construction — no one has measured this.
**72h P0:** 7 detectors (~700 lines Python), run on 1000 OpenHands traces, hand-audit 50 to compute false-positive rate, write up taxonomy with concrete examples.
**Artifact:** `agent-consistency-bench` — detector library + dataset + paper.
**Target venue:** SOSP 2027.
**Verifier prediction:** GREEN — measurement papers with novel data are nearly unkillable on prior art.

## IDEA_RF_3: PromptDelta — Provably-Sound Static Taint Analysis for LLM Prompt Edits
**Core thesis:** Type-theory paper with system instantiation. A typed prompt-AST language and a static taint analysis with a soundness theorem: "if prompt edit E touches AST nodes N, any cached artifact whose taint set is disjoint from N is provably safe to reuse." Plus an empirical Pareto curve of soundness-vs-hit-rate on a real prompt-edit corpus.
**Mechanism:** Typed AST: `system_role × tool_descriptions[] × examples[] × instruction_clauses[] × output_schema`. Five inference rules over (Edit, TaintSet) pairs. Static taint propagates over tool-arg dependencies. Cache layer is a *consequence* of the soundness theorem, not the contribution. Measure conservative-vs-precise tradeoff vs an unsound oracle on 1000+ real prompt edits from OpenHands/Aider git history.
**Closest prior art (must clear):** PromptLayer / Langfuse — version tracking, no static analysis. LMCache (Yao et al., 2024) — prefix caching, no soundness proof. VectorQ (arXiv 2502.03771) — semantic cache by output similarity, not prompt structure. CDE (Guo & Engler 2011) / ReproZip (Chirigati et al. 2016) — runtime provenance, not static. Bazel — sound but for explicit deps not LLM prompt structure.
**Surviving delta:** Static taint with soundness theorem over a typed prompt language has no known precedent. POPL/PLDI would also accept.
**72h P0:** 5 inference rules + soundness proof in Coq or hand-proof, 200-line OCaml/Rust implementation, run on real prompt-edit corpus, plot hit-rate-vs-soundness Pareto.
**Artifact:** `prompt-delta` library + soundness theorem + measurement.
**Target venue:** EuroSys 2027.
**Verifier prediction:** GREEN — proof-based contributions are nearly verifier-proof.

## IDEA_RF_4: AgentTraceStore — A Trace-Specialized Storage Format with Compression-Bound Theorems
**Core thesis:** Storage-systems paper. Production agent fleets log via OpenTelemetry spans, sized for distributed-systems traces, not agent traces (huge prompt blobs, KV checkpoints, tool outputs, alt-decoding logits). Contribution: a column-store format with three innovations, each with a theorem.
**Mechanism:** (1) Prefix-shared prompt encoding with provable compression ratio — theorem: if N traces share prefix P of length L, format stores P once + N suffix deltas, total bytes ≤ L + N·avg_suffix_len. (2) Logit-quantization with bounded reconstruction error — theorem: max KL divergence under k-bit quantization ≤ f(k) for fixed token vocabulary. (3) Time-travel queries with B-tree on (agent_id, step_index, vector_clock) — proven O(log N) lookup.
**Closest prior art (must clear):** Apache Parquet — columnar storage, no agent specialization, no proven KL bounds on logit quantization. Delta Lake — versioned data lake, no compression theorem. OpenTelemetry — wire format, not storage-optimized for prompts. ClickHouse — generic columnar DB. RocksDB / LSM literature — no agent-specific compression theorems.
**Surviving delta:** Compression-bound theorems on agent-specific data (prompt sharing + logit KL bounds) are virgin territory.
**72h P0:** Format spec, ~1500 lines Rust implementation, prove compression ratio, run on 100K OpenHands traces, compare size + query latency vs Parquet+ClickHouse baseline.
**Artifact:** `agenttrace` storage format + benchmark + paper.
**Target venue:** FAST 2027.
**Verifier prediction:** GREEN — bounded-compression papers are FAST canonical.

## IDEA_RF_5: Trajectory Specialization with Provable Deopt — A Tracing JIT for LLM Agent Loops
**Core thesis:** Compiler paper. The contribution is the deoptimization correctness proof: an online divergence detector with formal bounds on (a) false-deopt rate (wasted re-runs) and (b) missed-deopt rate (wrong outputs served). Plus measurement that ≥80% of SWE-Bench-Lite trajectories within a category are JIT-able with deopt overhead <5%.
**Mechanism:** Trajectory KL-distance detector that runs in parallel with the JITed plan. Formal threshold τ derived from a Hoeffding inequality: P(missed-deopt | actual divergence) ≤ exp(-2nε²). Empirically tune τ for each task category. Deopt action: roll back to base agent, replay from last checkpoint. False-deopt overhead ≤5% measured on real workloads.
**Closest prior art (must clear):** PyPy / V8 / LuaJIT — tracing JITs with deopt for procedural code, no LLM equivalent. LLM-Compiler (Meta, arXiv 2312.04511) — parallel function calling, not tracing JIT. CompileAgent (yuer-dsl, 2025) — compiles from spec, not from observed traces. Mem^p (arXiv 2508.06433) — procedural memory, no deopt. ReaComp (arXiv 2605.05485) — compiles reasoning to symbolic solvers. None prove deopt correctness bounds.
**Surviving delta:** Deopt correctness proofs (false-deopt + missed-deopt bounds) for LLM agent loops are unique. Tracing JIT history shows the deopt mechanism is the load-bearing contribution.
**72h P0:** ~500-line detector, prove false-deopt and missed-deopt bounds via Hoeffding, run on 200 SWE-Bench-Lite trajectories from 5 categories, plot JIT speedup vs deopt overhead Pareto.
**Artifact:** `agentjit` tracer + DSL interpreter + bound proofs + benchmark.
**Target venue:** ASPLOS 2027.
**Verifier prediction:** GREEN — deopt correctness proofs are unique to this work.
