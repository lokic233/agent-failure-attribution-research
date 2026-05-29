# Phase 10 Fresh-Direction Backtest -- IDEA_HW_1 Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T14:03:53.320536+00:00_
_Source: hardware_ideas.md_

## Idea title
Heterogeneous Fleet Placement for Agent Reasoning Steps

## Recency sweep
[no recent results]

## Citation verification
- verified: 0 -- []
- unverified: 0

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW

**Rationale:** DOWNGRADE. The sweep found multiple verified systems papers that already cover the main systems substrate: Helix/ASPLOS 2025 does heterogeneous-GPU LLM serving with joint model placement and request scheduling, BanaServe 2025 does dynamic KV-cache migration plus load rebalancing in disaggregated serving, and Dynamic KV Cache Placement 2025 formalizes runtime KV placement in heterogeneous memory. What changed vs prior rounds: the “no closest papers” state is false; the idea’s novelty is now narrowed to agent-step granularity, cross-vendor accelerator placement, and online quality-aware learning.

**New prior art found:**
- Helix, 2025 / arXiv 2024: https://arxiv.org/abs/2406.01566 and https://github.com/Thesys-lab/Helix-ASPLOS25 — max-flow/MILP model placement plus per-request scheduling over heterogeneous GPUs/network; **PARTIAL**, but directly attacks heterogeneous fleet placement novelty.
- BanaServe, 2025: https://arxiv.org/abs/2510.13223 — disaggregated LLM serving with layer-level weight migration, attention-level KV-cache migration, and global KV-cache sharing; **PARTIAL**, very close on KV migration and dynamic rebalancing.
- Accelerating LLM Inference via Dynamic KV Cache Placement, 2025: https://arxiv.org/abs/2508.13231 — formal KV-cache placement across heterogeneous memory tiers with up to 5.87x simulated throughput headroom; **PARTIAL**, close on the KV-placement optimization but not fleet/device placement.
- SageServe, 2025: https://arxiv.org/abs/2502.14617 — ILP-based cloud-scale LLM routing/scaling across regions, models, hardware configs, and SLA classes; **PARTIAL**, workload-level rather than step-level.
- FlexLLM, 2025: https://discos.sogang.ac.kr/file/2025/intl_conf/MASCOTS_2025_K_Kim.pdf — cost-efficient LLM serving with heterogeneous GPUs, performance prediction, and parallelization strategy selection; **PARTIAL**, overlaps heterogeneous serving policy but not agent steps or KV migration.

**Mechanism delta still standing:** Agent-step-level placement across fundamentally different accelerator families plus online Thompson-sampling updates from downstream task success is still not killed. But the proposal must stop claiming broad novelty in heterogeneous LLM serving or KV migration; those are now prior-art components, not the contribution.
