# Phase 10 Fresh-Direction Backtest -- IDEA_HW_10 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T12:13:25.853507+00:00_
_Source: hardware_ideas.md_

## Idea title
Serving-Layer Feedback Loops for Agent Runtime Adaptation  ⭐ HotOS-class

## Recency sweep
[no recent results]

## Citation verification
- verified: 0 -- []
- unverified: 1

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW

**Rationale:** Pie (2025) is the most damaging: it already exposes fine-grained serving-loop handlers to application-provided `inferlets`, enabling custom generation logic and KV-cache strategies inside the serving path. Autellix (2025), Continuum (2025), Pythia (2026), and HexAGenT (2026) also show that agent-aware serving interfaces and workflow/runtime feedback are now crowded territory, so the “frameworks treat LLM as stateless oracle” premise is stale. None of these cleanly implements an upward, advisory per-token entropy/spec-acceptance/contention sideband consumed by an external agent runtime, so this is not a kill, but the claim must be narrowed hard.

**New prior art found:**
- Pie: A Programmable Serving System for Emerging LLM Applications, 2025, https://arxiv.org/abs/2510.24051 — exposes fine-grained service handlers via API and delegates generation control to user `inferlets`; supports custom KV-cache strategies and bespoke generation logic. **Overlap: PARTIAL**.
- Autellix: An Efficient Serving Engine for LLM Agents as General Programs, 2025, https://arxiv.org/abs/2502.13965 — intercepts LLM calls from agent programs and enriches schedulers with program-level context for program-aware prioritization. **Overlap: PARTIAL**.
- Continuum: Efficient and Robust Multi-Turn LLM Agent Scheduling with KV Cache Time-to-Live, 2025, https://arxiv.org/abs/2511.02230 — uses tool-call prediction and KV-cache TTL to preserve/resume agent workflows across pauses. **Overlap: PARTIAL**.
- Pythia: Exploiting Workflow Predictability for Efficient Agent-Native LLM Serving, 2026, https://arxiv.org/abs/2604.25899 — passes agent/application metadata through OpenAI-compatible payloads so serving can optimize cache, scheduling, and autoscaling. **Overlap: PARTIAL**.
- HexAGenT: Efficient Agentic LLM Serving via Workflow- and Heterogeneity-Aware Scheduling, 2026, https://arxiv.org/abs/2605.16637 — models agent requests as online-revealed DAGs and schedules using workflow-level completion estimates, KV capacity, and transfer latency. **Overlap: PARTIAL**.
- Entropy-Aware Speculative Decoding Toward Improved LLM Reasoning, 2025, https://arxiv.org/abs/2512.23765 — uses token-level entropy and speculative rejection internally to improve reasoning. **Overlap: PARTIAL**.

**Mechanism delta still standing:** The surviving delta is specifically the upward, real-time metadata sideband from serving to an external agent runtime, with the agent changing decomposition/reflection/yield behavior mid-trajectory. The broader “new infra-app interface for agent serving” claim no longer stands.
