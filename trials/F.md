# Trial F: Agent Infra x LLM Serving Interface

_proponent=claude hostile=gemini time=2026-05-29T08:34:48.499331Z_

## 1. The Sharp Claim (one sentence)

Coding-agent runtimes can reduce wasted LLM compute and tail latency by exposing agent-lifecycle events to the serving layer as cancellability, priority, routing, batching, and speculative-budget controls.

## 2. Mechanism (specific, implementable)

Add an `AgentServingIntent` side channel between agent runtime and LLM serving:

```text
request_id
trajectory_id
branch_id
phase: plan | edit | test_debug | review | summarize
priority: interactive | unblock_tool | background | speculative
deadline_ms
cancellable: true/false
supersedes: [request_id]
branch_survival_prob
max_speculative_tokens
model_quality_floor
```

Serving layer implements:

- `CancelGroup(trajectory_id, branch_id)` when a branch, test hypothesis, or edit path is obsolete.
- Priority queues for unblock-critical turns, especially after tool/test results arrive.
- Batch-class separation so long speculative/background generations do not delay short high-value turns.
- Dynamic routing: cheap model for low-survival speculative branches, stronger model for final patch/review turns.
- Speculative-budget controller: allocate more parallel generations only when downstream tool/CI slots are idle and branch survival probability is high.
- Metrics exported back to runtime: queue delay, tokens generated after supersession, cancellation latency, model route, batch wait, cost per solved task.

This is not KV pinning, prefix caching, or cache residency. The control object is agent state, not token state.

## 3. Public Prior Art (>=4 entries; cite title, URL or repo, year, exact mechanism overlap, surviving delta)

1. **Orca: A Distributed Serving System for Transformer-Based Generative Models**, 2022  
   URL: https://www.usenix.org/conference/osdi22/presentation/yu  
   Mechanism overlap: iteration-level scheduling and selective batching for generation requests.  
   Surviving delta: Orca optimizes generic serving throughput/latency; it does not consume coding-agent lifecycle events such as branch supersession, tool unblock, or speculative hypothesis death.

2. **Efficient Memory Management for Large Language Model Serving with PagedAttention / vLLM**, 2023  
   URL: https://arxiv.org/abs/2309.06180  
   Repo: https://github.com/vllm-project/vllm  
   Mechanism overlap: continuous batching, request scheduling substrate, production-facing LLM serving API.  
   Surviving delta: vLLM exposes serving efficiency mechanisms but not an agent-runtime contract for cancelability, phase-aware priority, or branch-level speculative budget.

3. **SGLang: Efficient Execution of Structured Language Model Programs**, 2024  
   URL: https://arxiv.org/abs/2312.07104  
   Repo: https://github.com/sgl-project/sglang  
   Mechanism overlap: structured LLM programs, runtime-level execution, RadixAttention/prefix reuse, parallel calls.  
   Surviving delta: SGLang is very close on “program structure meets serving,” but the proposed delta is specifically online agent event feedback into serving policy: tool results, obsolete branches, queue unblock, and solve-budget-aware cancellation.

4. **Parrot: Efficient Serving of LLM-based Applications with Semantic Variable**, 2024  
   URL: https://arxiv.org/abs/2405.19888  
   Mechanism overlap: exposes application-level semantics to the serving system for efficient LLM app execution.  
   Surviving delta: this is the strongest overlap. F only survives if narrowed to long-running coding-agent control signals with measurable branch liveness, cancellation, and tool-loop scheduling, not generic semantic-variable serving.

5. **Llumnix: Dynamic Scheduling for Large Language Model Serving**, 2024  
   URL: https://arxiv.org/abs/2406.03243  
   PDF: https://www.usenix.org/system/files/osdi24-sun-biao.pdf  
   Mechanism overlap: dynamic scheduling and migration across LLM serving instances.  
   Surviving delta: Llumnix handles serving-side load dynamics; F claims the missing signal is agent-side trajectory state that predicts future value and cancelability.

6. **RouteLLM: Learning to Route LLMs with Preference Data**, 2024  
   URL: https://arxiv.org/abs/2406.18665  
   Repo: https://github.com/lm-sys/RouteLLM  
   Mechanism overlap: request routing across models to trade quality and cost.  
   Surviving delta: RouteLLM routes individual prompts; F routes based on agent phase, branch survival, and downstream tool state.

## 4. Workload Signal (does the workload exist publicly? if no public traces, say "no public traces")

Public workloads exist, but public production serving traces do not.

Usable public workload sources:

- **SWE-bench / SWE-bench Verified**: public coding-agent tasks over real GitHub issues. URL: https://www.swebench.com/
- **SWE-agent**: public coding-agent framework that emits trajectories. Repo/docs: https://github.com/SWE-agent/SWE-agent and https://swe-agent.com/
- **nebius/SWE-agent-trajectories**: public trajectory dataset. URL: https://huggingface.co/datasets/nebius/SWE-agent-trajectories
- **OpenHands**: public coding-agent runtime. Repo: https://github.com/All-Hands-AI/OpenHands
- **AgentBench**, 2024: broader agent benchmark. URL: https://openreview.net/forum?id=zAdUB0aCTQ
- **WebArena**, 2023: web-agent benchmark. URL: https://arxiv.org/abs/2307.13854

Key limitation: these give tasks and some trajectories, but not hyperscaler production traces with concurrent users, real queue pressure, cancellation timing, or serving-cluster utilization.

## 5. 72h P0 Experiment (what to build, what to measure, what counts as a positive signal)

Build a trace-driven prototype, not a full serving system.

1. Instrument SWE-agent or OpenHands on 30 to 100 SWE-bench Lite/Verified tasks.
2. Capture every LLM call, tool call, test run, patch attempt, retry, branch abandonment, and final success/failure.
3. Add synthetic but transparent serving contention: replay traces through a small scheduler simulator or vLLM/SGLang wrapper with configurable concurrent agents.
4. Compare four policies:
   - FIFO continuous batching baseline.
   - Static request priority by prompt length.
   - Static model routing by phase.
   - Agent-event policy: cancel superseded requests, prioritize tool-unblocked turns, throttle low-survival speculation, isolate background batches.
5. Measure:
   - tokens generated after a request became obsolete;
   - GPU-seconds or token cost per solved task;
   - end-to-end task latency;
   - p95 queue delay for tool-unblocked turns;
   - solve rate under fixed token/GPU budget;
   - cancellation latency.
6. Positive signal:
   - at least 20 to 30 percent reduction in wasted generated tokens under contention;
   - at least 10 to 15 percent lower p95 task latency at equal solve rate;
   - no statistically visible solve-rate regression;
   - examples where agent events predict useless generation earlier than serving-layer-only signals.

## 6. Strongest Hostile Attack (the most damaging mechanism-overlap or 'not a paper' attack)

This is probably not a paper yet because Parrot, SGLang, Llumnix, Orca, vLLM, and model routers already cover “application/runtime semantics influence LLM serving.”

A reviewer can say: “You added metadata fields to a scheduler. Priority, cancellation, routing, batching, and speculative budgets are standard serving controls. Coding agents are just another workload. Without a new scheduling theorem, a new workload trace, or a surprising empirical result, this is product middleware.”

## 7. Proponent Rebuttal (specific, no hand-waving)

The defensible version is not “agent-aware serving interface” broadly. The defensible version is:

**Branch-lifecycle-aware serving for coding agents, where agent events reveal dead or low-value generations before the serving layer can infer them.**

Specific rebuttal:

- Generic LLM serving sees requests, lengths, KV state, and queue pressure; it does not know that a test result invalidated a generation, that a parallel hypothesis lost, or that an edit path is now unreachable.
- Coding agents create unusual waste: long generations continue after the runtime has enough external evidence to abandon them.
- The core mechanism is a scheduler with explicit branch liveness and downstream-tool unblock state, not just priority labels.
- The empirical claim can be public: SWE-agent/OpenHands trajectories can identify superseded branches and replay them under controlled contention.
- The paper contribution must be a workload characterization plus scheduler policy showing that agent events are predictive of wasted decode and latency-critical turns.

## 8. Risk Register (5+ ways this dies in review)

1. **Parrot/SGLang overlap**: application-structured LLM serving already exists.
2. **No public production traces**: reviewers may reject synthetic contention as unconvincing.
3. **Obvious interface**: cancellation, priority, and routing are familiar systems mechanisms.
4. **Benchmark-only smell**: replaying SWE-bench traces may look like an evaluation artifact, not a systems contribution.
5. **Weak solve-rate story**: reducing tokens is not enough if task success drops or variance is high.
6. **Agent-specific brittleness**: policy may depend on SWE-agent/OpenHands implementation details.
7. **Serving substrate dependency**: results may vanish under vLLM/SGLang’s existing batching heuristics.
8. **Model drift**: branch survival and speculation behavior may change across models.
9. **Venue mismatch**: MLSys may want stronger learning/system co-design; SOSP may want production-scale evidence; ASPLOS may want a lower-level architecture/runtime novelty.

## 9. VERDICT: one of GREEN | YELLOW | RED | MUTATE | MERGE -- with a 2-line justification

MUTATE

Do not pitch this as a generic agent-serving interface; prior art is too close and the mechanism sounds like middleware.  
Mutate to branch-lifecycle-aware cancellation/scheduling for coding agents, with public trajectory replay proving that agent events eliminate otherwise invisible wasted decode under contention.


---

## Hostile Counter-Attack

This proposal masquerades basic RPC Quality-of-Service (QoS) and standard HTTP connection management as an LLM serving breakthrough. Modern LLM inference engines, including **vLLM (2023)** and Hugging Face's **Text Generation Inference (TGI, 2023)**, already natively support request cancellation via client-side disconnects. If a coding agent explores a dead-end branch or receives a tool unblock, the runtime can simply drop the HTTP connection—immediately freeing up batch slots on the serving side without requiring a bespoke, heavy-handed `AgentServingIntent` protocol.

Furthermore, the concept of injecting application-level state into the serving layer is entirely preempted by **Parrot: Efficient Serving of LLM-based Applications with Semantic Variable (2024)**, which already formalizes exposing app-level DAG semantics to optimize LLM serving. Tree-structured execution and early cancellation are aggressively covered by **SGLang (2024)**. What remains of this proposal is essentially just an API gateway with priority queues and routing flags. Repackaging standard distributed-systems load balancing (like gRPC priority) with the prefix "agent-aware" does not yield a novel systems-research contribution. 

## Hostile Verdict
RED  
The core mechanisms (cancellation, priority) are trivially solvable using existing client-side socket disconnects (vLLM/TGI) and standard API gateways. It offers no new fundamental low-level scheduling innovation beyond passing metadata headers that replicate Parrot (2024).

