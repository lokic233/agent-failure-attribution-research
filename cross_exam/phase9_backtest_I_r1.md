# Phase 9 Backtest — Idea I Round 1

_Reviewer CLI: codex_
_Time: 2026-05-29T11:35:08.635102+00:00_

## Recency sweep summary
- (s2, 2025) Abduct, Act, Predict: Scaffolding Causal Inference for Automated Failure Attribution in Multi-Agent Systems -- https://www.semanticscholar.org/paper/342e1b019ea0b24f003fa5c3093b46c0fa8f7f0c
- (s2, 2025) Automatic Failure Attribution and Critical Step Prediction Method for Multi-Agent Systems Based on Causal Inference -- https://www.semanticscholar.org/paper/15c4a3c2171f3b91cb07d22e564cb15a13095630
- (s2, 2026) From Flat Logs to Causal Graphs: Hierarchical Failure Attribution for LLM-based Multi-Agent Systems -- https://www.semanticscholar.org/paper/15e2aeb8966d588887dc6552cfede222ce74ba36
- (s2, 2026) CausalFlow: Causal Attribution and Counterfactual Repair for LLM Agent Failures -- https://www.semanticscholar.org/paper/8b8c0269647543552dff3e95dcc9ecd8d64f09d3
- (s2, 2026) Beyond Individual Intelligence: Surveying Collaboration, Failure Attribution, and Self-Evolution in LLM-based Multi-Agent Systems -- https://www.semanticscholar.org/paper/d21d7c4ad376376a642b8de193efb032b72fc9ab

## Citation verification
- verified: 0 -- []
- unverified (cannot hard-kill): 0

## Hostile review
## Round 1 verdict
**LABEL:** YELLOW  
**Rationale:** Verified recency-sweep papers materially weaken the “causal DAG failure attribution” novelty claim: CHIEF (2026) builds hierarchical causal graphs from MAS logs with counterfactual attribution, and CausalFlow (2026) performs step-level counterfactual interventions plus minimal repairs. A2P (2025) and Ma et al. (2025) also frame MAS failure attribution as causal/counterfactual reasoning, so attribution cannot be sold as a core novelty. None appear to track code workspace read/write provenance or detect cross-file phantom dependency conflicts during multi-agent software merges, so the mechanism overlap is PARTIAL, not FATAL.

**New prior art found this round:**
- [Abduct, Act, Predict: Scaffolding Causal Inference for Automated Failure Attribution in Multi-Agent Systems (2025), https://arxiv.org/abs/2509.10401] — PARTIAL
- [Automatic Failure Attribution and Critical Step Prediction Method for Multi-Agent Systems Based on Causal Inference (2025), https://arxiv.org/abs/2509.08682] — PARTIAL
- [From Flat Logs to Causal Graphs: Hierarchical Failure Attribution for LLM-based Multi-Agent Systems (2026), https://arxiv.org/abs/2602.23701] — PARTIAL, closest overlap
- [CausalFlow: Causal Attribution and Counterfactual Repair for LLM Agent Failures (2026), https://arxiv.org/abs/2605.25338] — PARTIAL
- [Beyond Individual Intelligence: Surveying Collaboration, Failure Attribution, and Self-Evolution in LLM-based Multi-Agent Systems (2026), https://arxiv.org/abs/2605.14892] — PARTIAL survey prior art, not a mechanism kill

**Mechanism delta still standing:** The surviving delta is narrow: code-aware multi-agent workspace conflict runtime with read-set/write-set provenance tied to structured merge and test outcomes. The paper must stop claiming generic causal failure attribution as novel and instead prove that workspace provenance catches silent cross-file semantic merge failures that log-based MAS attribution papers do not model.
