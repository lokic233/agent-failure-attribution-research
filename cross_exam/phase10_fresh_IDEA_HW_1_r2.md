# Phase 10 Fresh-Direction Backtest -- IDEA_HW_1 Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T14:06:22.802800+00:00_
_Source: hardware_ideas.md_

## Idea title
Heterogeneous Fleet Placement for Agent Reasoning Steps

## Recency sweep
[no recent results]

## Citation verification
- verified: 0 -- []
- unverified: 0

## Hostile review
## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** HOLD from R1. The fresh recency sweep surfaced zero new verified papers, so no additional kills land this round. However, R1's concerns remain fully intact: Helix (ASPLOS 2025) already demonstrates heterogeneous-GPU serving with joint placement and scheduling at datacenter scale, BanaServe (2025) already implements dynamic KV-cache migration with load rebalancing in disaggregated serving, and Dynamic KV Cache Placement (2025) formalizes runtime KV placement across heterogeneous memory tiers. The union of these three systems covers ~70% of the proposed mechanism. The idea does not get healthier just because this round found nothing new — the R1 overlaps were substantive and remain unaddressed.

**New prior art found:**
- None verified this round.

**Mechanism delta still standing:** The surviving novelty is narrow: (1) step-level profiling specifically for *agent* reasoning traces (not generic LLM requests), and (2) the online bandit that incorporates *downstream task success* (not just latency/throughput) into the placement reward signal. Neither Helix nor BanaServe close the loop on agent-quality-aware scheduling. Whether this delta is sufficient for ASPLOS depends entirely on the 72h prototype showing that agent-quality-aware placement produces meaningfully different decisions than latency-only placement — if the bandit converges to the same assignments a latency oracle would make, the "agent-aware" framing collapses and the contribution reduces to engineering integration of known techniques.
