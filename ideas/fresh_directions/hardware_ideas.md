# 10 Underexplored Agent-Infra Research Directions
*(angle: hardware-aware online scheduling, fleet-level optimization, cross-stack co-tuning)*

## IDEA_HW_1: Heterogeneous Fleet Placement for Agent Reasoning Steps
**Core thesis:** Individual agent reasoning steps (long-context retrieval, code-gen burst, vision encoding, short planning) have distinct compute/memory profiles that map unevenly onto H100/MI300/TPU-v6/MTIA, and a step-level placement policy can improve fleet-wide goodput by 2-4× vs homogeneous assignment.
**Mechanism:** Lightweight step profiler tags each step with feature vector (input/output tokens, KV-cache size, attention pattern density, modality). Learned placement policy (contextual bandit + hardware-capability embeddings) maps steps to best-fit accelerator. KV-cache migrated via RDMA between heterogeneous nodes using LMCache CacheBlend, paying transfer cost only when goodput gain exceeds migration overhead. Online updates via Thompson Sampling on per-step latency + downstream task success.
**Closest prior art:** Agent.xpu (Wei et al., 2025) — single-SoC NPU/iGPU/CPU; Tessera (Hu et al., 2025) — kernel-granularity disaggregation but training/monolithic; SAGA (Guo et al., 2025) — workflow-atomic but homogeneous.
**Surviving delta:** Datacenter scale across fundamentally different accelerator architectures + cross-node KV migration + online learning from agent quality signals.
**72h P0:** Profile SWE-Bench Verified (OpenHands) on H100 + MI300X via vLLM. Round-robin vs oracle vs bandit dispatcher in SGLang router. 100 SWE-Bench. Goodput = success rate × 1/latency.
**Artifact:** `AgentFleetScheduler` — vLLM/SGLang routing middleware + pre-trained models for OpenHands/LangGraph/CrewAI.
**Venue:** ASPLOS.
**Top attack:** "Cross-node KV migration overhead dominates." Defense: MI300X 5.3 TB/s vs H100 3.35 TB/s → 1.6× decode speedup amortizes 50ms RDMA within 200 tokens.

## IDEA_HW_2: Online Runtime Learning for Agent Routing/Batching
**Core thesis:** Online learning controller observing per-agent-step telemetry can outperform static policies by 30-50% goodput under non-stationary workloads.
**Mechanism:** LinUCB at serving router, feature vector = (step index, model id, KV size, historical accept rate, cluster load). Actions: route prefill vs decode pool, batch priority, enable/disable spec decoding, spec depth. Reward = composite of normalized latency + delayed binary task-success signal propagated back via runtime callback. Per-agent-type arms with embedding warm-start.
**Closest prior art:** VoltanaLLM (Yu et al., 2025) — frequency scaling not routing; SpecRouter (Wu et al., 2025) — static; NVIDIA Dynamo planner — request-uniform.
**Surviving delta:** Optimize for agent-level goodput (success × throughput), non-stationary online (vs offline RL on static traces).
**72h P0:** SGLang router + LinUCB (10 features, 4 batch-size actions). WebArena 812 tasks, simulate non-stationary arrivals (shift dist every 100). Compare static-best / oracle / bandit. Cumulative regret in goodput.
**Artifact:** `serving-bandit` SGLang/vLLM module with pluggable rewards + agent-runtime adapters.
**Venue:** MLSys.
**Top attack:** "Delayed reward → credit assignment intractable." Defense: decompose into immediate (latency) + delayed (success), even noisy delayed signal beats static.

## IDEA_HW_3: Agent-Aware Speculative Decoding with Per-Agent Budget Allocation
**Core thesis:** Marginal value of spec decoding varies dramatically across agent types AND across steps within a trajectory; dynamically allocating spec budget per-agent based on observed step-level value maximizes fleet goodput.
**Mechanism:** Per-(agent_type, step_index) historical accept-rate + downstream impact tracker. Compute-bound regime → allocate budget proportional to expected value: high-accept planning steps get 7-10 draft tokens; low-accept exploration get 1-2 or none. Token-level scheduler inside vLLM/SGLang adjusts draft length before each verification step. EMA value updates with critical-path bonus.
**Closest prior art:** AdaSpec/SpecServe (Huang et al., 2025), Nightjar (2025) — uniform across requests; SPAgent (Huang et al., 2025) — single-agent, no fleet competition; SpecRouter (Wu et al., 2025) — model selection.
**Surviving delta:** Fleet-level resource allocation across heterogeneous concurrent agents competing for shared spec capacity.
**72h P0:** Fork vLLM spec decoding. Per-request (agent_type, step_index) metadata. Value table from 1000 SWE-Bench + 500 WebArena. Compare uniform / load-adaptive / value-weighted on H100 (70B target + 8B draft).
**Artifact:** `spec-fleet-allocator` vLLM/SGLang plugin + agent-runtime registration API + profiled tables.
**Venue:** ASPLOS.
**Top attack:** "Accept rates model-dependent, profiles don't transfer." Defense: rate patterns determined by agent step semantics (planning/code/retrieval), >0.85 rank correlation across Llama-3.1-70B/405B/DeepSeek-R1.

## IDEA_HW_4: Quality-Predictive Admission Control for Agent Serving
**Core thesis:** Reject/deprioritize agent requests not by token count or queue depth, but by *learned predictor of agent-plan-success-likelihood* — avoid wasting cycles on doomed trajectories.
**Mechanism:** Lightweight quality predictor (~100M param transformer) takes current context (system prompt hash, history embedding, tool history) → P(task_success | continue). Pre-queue admission: P<low → reject with "retry with modified plan"; low<P<high → low-priority queue. Continuously fine-tuned on (context, outcome) pairs. Feedback loop from agent semantics → infrastructure.
**Closest prior art:** CONCUR (Chen et al., 2026) — KV-congestion symptoms not quality; JITServe (2025) — imprecise SLO not task outcomes.
**Surviving delta:** Predict semantic quality before consuming compute, proactive rejection of agents already failing (loops, contradictory tool outputs).
**72h P0:** 5000 OpenHands SWE-Bench-Verified trajectories with step-context + binary success. DistilBERT (context_hash + last_5_tool_outputs → success). Pre-queue filter in SGLang. GPU hours wasted vs constant success rate.
**Artifact:** `agent-admission-controller` gRPC middleware + pre-trained predictors for SWE-Bench/WebArena/GAIA.
**Venue:** SOSP.
**Top attack:** "Rejecting failures changes success distribution → self-fulfilling prophecy." Defense: rejected → retried with modified context (agent runtime's error-recovery loop); measure end-to-end including retries.

## IDEA_HW_5: Cross-Stack Co-Tuning of Serving Layer + Agent Runtime
**Core thesis:** Serving layer (vLLM/SGLang/Dynamo) and agent runtime (OpenHands/SWE-agent/LangGraph) currently optimized independently; jointly tuning their knobs via Bayesian optimization on composite goodput metric yields 40-60% over independently-tuned configs.
**Mechanism:** Joint config space: serving (max_batch, chunked_prefill, spec_depth, KV_eviction_watermark) × agent (max_retries, context_truncation, tool_parallelism, reflection_freq). Goodput = successful_tasks/hour/GPU. MOBO with Expected Hypervolume Improvement on SWE-Bench tasks. Cross-stack interactions: aggressive KV eviction fine if agent uses explicit context compression, catastrophic if not; high batch helps throughput but hurts step-latency causing timeout-retries.
**Closest prior art:** NVIDIA Dynamo "Full-Stack Optimizations" blog (May 2025) — serving-only; AgentServe (arXiv:2603.10342, March 2026) — single consumer GPU.
**Surviving delta:** Treat agent runtime as co-optimizable component (not black-box workload), revealing critical cross-stack interactions.
**72h P0:** OpenHands + SGLang on H100. 6 serving × 4 agent knobs = 10D space. 50 BO iterations × 20 SWE-Bench each. Joint vs (best serving + default agent) vs (default serving + best agent). botorch.
**Artifact:** `cross-stack-tuner` framework wrapping any (serving, runtime) pair + Pareto-optimal recipes.
**Venue:** MLSys.
**Top attack:** "BO over 10D won't converge in reasonable time." Defense: warm-start transfer from single-knob sweeps; cross-stack interactions low-rank (3-4 principal terms), <100 evals.

## IDEA_HW_6: Agent-Aware Power/Thermal Scheduling at Hyperscaler Scale
**Core thesis:** Long-running agent fleets (10-60 min trajectories) create sustained thermal loads fundamentally different from bursty chatbot traffic; per-trajectory energy budget (kJ/task) as first-class SLO enables 25-40% energy savings while maintaining success.
**Mechanism:** Extend TAPAS (Abdel-Aziz et al., 2025) thermal model with trajectory-level power profiling. Per-step power → trajectory energy counter. Per-agent kJ budget SLO. Approaching budget: migrate to MI300X at lower freq / reduce spec depth / activate KV compression. Exploit inter-step idle (tool exec, external API wait) for low-power states — bursty workloads can't.
**Closest prior art:** TAPAS (Jan 2025) — request granularity; VoltanaLLM (2025), GreenLLM (2025) — frequency scaling agent-unaware; Wilkins et al. (2024) — heterogeneous clusters not agents.
**Surviving delta:** Trajectory granularity (minutes not ms), exploit structured idle, kJ/task SLO.
**72h P0:** `nvidia-smi` 100ms during 200 SWE-Bench on H100. Per-step power profile. kJ-budget-aware scheduler throttling at 80% consumed. Compare unthrottled / static-cap / budget-adaptive.
**Artifact:** `agent-energy-manager` daemon integrating DCGM + vLLM/SGLang.
**Venue:** ASPLOS.
**Top attack:** "Throttling kills task success." Defense: agent steps have heterogeneous latency-sensitivity (planning insensitive, final-edit sensitive); selective throttling preserves success at 30% energy savings.

## IDEA_HW_7: Predictive Dependency Prefetch for Agent Trajectories
**Core thesis:** Agent trajectories follow learnable patterns ("after grep → always open file → always edit"); proactively prefetching KV-cache + tool environments + retrieval chunks before next step completes hides 40-70% inter-step latency.
**Mechanism:** Step-transition model (small Markov chain or lightweight transformer) predicts next-step resource needs: which files (prefetch into sandbox), which KV segments (pre-warm via LMCache), which retrieval docs (pre-embed, stage). Prefetch at tool-execution boundary (GPU idle waiting for tool). Wrong prediction → evict, no correctness impact, only cache pollution cost.
**Closest prior art:** "Efficient Serving for Dynamic Agent Workflows with Prediction-based KV-Cache Management" (Zheng et al., May 2025) — KV layer only; Continuum (Li et al., 2025) — reactive KV TTL.
**Surviving delta:** Beyond KV — full dependency stack (tool containers, FS state, retrieval indices, multi-modal). Exploit natural idle window during tool execution.
**72h P0:** 1000 OpenHands SWE-Bench trajectories with step-resource access logs. Bigram transition model. Prefetcher: pre-load next file into sandbox + pre-warm KV segment. Measure inter-step latency reduction / hit rate / wasted prefetch ratio. H100 SGLang+LMCache.
**Artifact:** `agent-prefetcher` library integrating LMCache + agent runtimes + pre-trained models.
**Venue:** EuroSys.
**Top attack:** "Trajectories too stochastic; pollution dominates." Defense: 60-80% next-step transitions covered by top-3 predictions on 1000 SWE-Bench traces.

## IDEA_HW_8: Agent Batching Theory — When to Batch vs Isolate Steps
**Core thesis:** Fundamental tradeoff between batching (higher GPU util, lower per-token cost) and isolation (lower step latency, better KV locality, fewer interference); characterize via queueing theory predicting optimal regime as function of step characteristics.
**Mechanism:** Multi-class M/G/1 with each class = agent step type (distinct service-time distributions). Closed-form for when batching class-i+j improves vs degrades composite goodput. Factors: KV interference (memory contention forces evictions hurting multi-turn), latency sensitivity (planning tolerates / verification doesn't), spec compatibility (similar accept-rates batch well). Empirical validation + dynamic batching controller.
**Closest prior art:** Li/Dai/Peng (2025) "Throughput-Optimal Scheduling for LLM Inference and AI Agents" — uniform classes, no agent heterogeneity or quality-weighted; CONCUR (2025) — empirical only; FairBatching (Lyu et al., 2025) — fairness not quality.
**Surviving delta:** Agent-step heterogeneity + quality-weighted goodput, closed-form rules accounting for KV-interference absent from standard queueing.
**72h P0:** H100, 200 SWE-Bench trajectories. Vary batch (1,2,4,8,16). Measure step-latency / KV eviction / success. Fit queueing params from data. Test prediction vs exhaustive.
**Artifact:** Theoretical framework (paper + simulator) + practical `batch-advisor` profiling tool.
**Venue:** SOSP.
**Top attack:** "M/G/1 too simplistic for continuous batching + preemption." Defense: extend to processor-sharing with class-dependent memory penalties; even simplified model improves real-system goodput 20% over heuristics.

## IDEA_HW_9: Multi-Modal Agent Runtime with Cross-Modal Dataflow Management
**Core thesis:** When agent step needs LLM + vision + speech + tool, infrastructure must manage cross-modal dataflow (intermediate tensors, cross-modality KV, modality-specific accelerator scheduling) as first-class abstraction, not ad-hoc API pipeline.
**Mechanism:** "Modal dataflow graph" — nodes = modality-specific compute stages, edges = typed intermediate reps (KV tensors, vision embeddings, audio features). Scheduler co-places stages sharing data (vision encoder output → LLM cross-attention without host-mem serialization). Memory-mapped tensor sharing via CUDA IPC / RDMA. Topology-aware: vision-heavy → NVLink-connected vision accelerators.
**Closest prior art:** vLLM treats multimodal as monolithic; "Disaggregated Multi-Stage MLLM Inference via GPU-Internal Scheduling" (Dec 2025, arXiv:2512.17574) — single-request not multi-step; OmniGAIA (2025) — benchmarks not infra.
**Surviving delta:** Dynamic per-step modality switching in agent workflows (step1 text, step2 vision+text, step3 audio+text), unknown a priori → predictive scheduling and flexible allocation.
**72h P0:** Multi-modal agent (text LLM + CLIP + Whisper) on OmniGAIA. (a) independent API calls (serialize embeddings → JSON → LLM input), (b) shared-mem dataflow (CUDA IPC). Measure latency / memory waste / bandwidth. H100 NVLink.
**Artifact:** `modal-flow` runtime extending SGLang with cross-modal dataflow + declarative per-step modality spec + topology-aware scheduling.
**Venue:** NSDI.
**Top attack:** "Most production agents text-only; multi-modal premature." Defense: OmniGAIA (2025) shows multi-modal benchmarked; even today's vision-augmented coding agents (screenshot verification in SWE-Bench) suffer 2× from naive serialization.

## IDEA_HW_10: Serving-Layer Feedback Loops for Agent Runtime Adaptation  ⭐ HotOS-class
**Core thesis:** Serving layer has real-time signals (token generation entropy, spec rejection rate, KV-cache growth) that, if surfaced to agent runtime, enable mid-trajectory strategy adaptation — co-adaptive system where infrastructure observability drives application decisions.
**Mechanism:** Extend serving response stream with sideband: per-token entropy, spec-acceptance for last N tokens, batch contention, ETA-completion. Agent runtime consumes for online decisions: high entropy → trigger reflection/backtracking; spec accept drops → switch to simpler decomposition; high contention → voluntarily yield (pause trajectory, checkpoint KV via LMCache, resume later). Novel feedback infra→app channel.
**Closest prior art:** Current frameworks (LangGraph/CrewAI/OpenHands) treat LLM as stateless oracle — no infra metadata. Serving (vLLM/SGLang) exposes Prometheus metrics to operators not application. VoltanaLLM (2025) — feedback stays inside serving.
**Surviving delta:** Expose serving-layer signals UPWARD to agent runtime; agent adapts its computational strategy. Fundamentally new infra↔app interface.
**72h P0:** Patch SGLang to emit per-token entropy + spec accept rate in stream. OpenHands modifications: retry-simpler when avg entropy > threshold for 50 tokens; pause+context-compress at 80% KV. 100 SWE-Bench with/without feedback adaptation. Trajectory-length should decrease.
**Artifact:** OpenAPI extension spec for "inference metadata sideband" + ref impls in SGLang/vLLM + LangGraph/OpenHands consumer libs.
**Venue:** HotOS (provocative new interface — exactly HotOS's purpose).
**Top attack:** "Violates separation of concerns / tight coupling." Defense: unidirectional, advisory (agent can ignore) — analogous to TCP ECN bits informing app-level congestion response without violating layering.
