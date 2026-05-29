# Phase 9 Backtest — Idea A_agent_aware_ci_cache Round 5

_Reviewer CLI: claude-4-7_
_Time: 2026-05-29T10:55:12.751502+00:00_

## Recency sweep summary
- (s2, 2025) AgentSight: System-Level Observability for AI Agents Using eBPF -- https://www.semanticscholar.org/paper/0e465e7e8502cc8ff9c8272d1cc74ec034353ecb
- (s2, 2025) KubeIntellect: A Modular LLM-Orchestrated Agent Framework for End-to-End Kubernetes Management -- https://www.semanticscholar.org/paper/8bc7555fc18b00330a0794188f6625e50669574c
- (s2, 2026) Agentic Observability: Automated Alert Triage for Adobe E-Commerce -- https://www.semanticscholar.org/paper/ff63ed4c5ad91db3974a318259955302387b35ca
- (s2, 2026) AgentTrust: Runtime Safety Evaluation and Interception for AI Agent Tool Use -- https://www.semanticscholar.org/paper/93d8f04eeb2d3fb53de9d2594fa075b2fa3cfb69
- (s2, 2026) Orla: A Library for Serving LLM-Based Multi-Agent Systems -- https://www.semanticscholar.org/paper/1ec2e677f37b2087e1ec4e80576e2ef7a4803f79
- (arxiv, 2026) Physics Is All You Need? A Case Study in Physicist-Supervised AI Development of Scientific Software -- http://arxiv.org/abs/2605.30353v1
- (arxiv, 2026) VideoMLA: Low-Rank Latent KV Cache for Minute-Scale Autoregressive Video Diffusion -- http://arxiv.org/abs/2605.30351v1
- (arxiv, 2026) AdaState: Self-Evolving Anchors for Streaming Video Generation -- http://arxiv.org/abs/2605.30349v1
- (arxiv, 2026) SchGen: PCB Schematic Generation with Semantic-Grounded Code Representations -- http://arxiv.org/abs/2605.30345v1
- (arxiv, 2026) GPIC: A Giant Permissive Image Corpus for Visual Generation -- http://arxiv.org/abs/2605.30341v1

## Citation verification
- verified: 5 -- ['Curtsinger & Barowy, USENIX ATC', 'Unmaintained since', 'Mike Shal,', 'USENIX', 'NeurIPS']
- unverified (cannot hard-kill): 3

## Hostile review
## Round 5 verdict

**LABEL:** RED

**Rationale:** The core mechanism — syscall interception to dynamically discover file I/O dependencies, content-hashing all observed inputs into a provenance key, and replaying cached outputs on key match with strict invalidation — is mechanistically identical to BuildXL (Microsoft, 2019, https://github.com/microsoft/BuildXL) and substantially overlapping with Riker (Curtsinger & Barowy, USENIX ATC 2022, https://www.usenix.org/conference/atc22/presentation/curtsinger). Both are publicly available and **acknowledged by the authors themselves** in Sections 3.1–3.2 of the submission. BuildXL sandboxes arbitrary process executions, intercepts file-system accesses (including via a documented Linux eBPF sandbox — eliminating the claimed eBPF-over-ptrace delta), builds strong fingerprints from command-line plus content hashes of observed inputs, and caches/restores outputs with strict invalidation. The authors' "surviving deltas" — targeting agent workloads rather than declared builds, and exposing a cache-aware planning API — are application-domain engineering contributions, not mechanism innovations, and do not clear the bar for a top systems venue (ASPLOS/SOSP/MLSys). The recency sweep's AgentSight (2025) further erodes the "novel combination" claim by establishing eBPF-based system-level tracing applied specifically to AI agent workloads as known prior work. The two verified-but-irrelevant papers in this round's top-3 excerpts (DP-SAPF, kernel density estimation) have zero overlap and do not change the assessment.

**New prior art found this round:** 
- No new fatal prior art beyond what Rounds 1 and 4 already identified. AgentSight (2025, https://www.semanticscholar.org/paper/0e465e7e8502cc8ff9c8272d1cc74ec034353ecb) remains the closest recency-sweep hit — partial overlap (eBPF + agent workloads) but for observability, not caching.
- AgentTrust (2026, https://www.semanticscholar.org/paper/93d8f04eeb2d3fb53de9d2594fa075b2fa3cfb69) — runtime interception of agent tool use for safety — thematically adjacent but no caching mechanism overlap.

**Mechanism delta still standing:** The only surviving delta is the *application context* (wrapping an agent's shell executor rather than a build system's task graph) and an optional cache-statistics API for agent planners — neither constitutes a novel mechanism. The content-addressed, syscall-provenance-based command cache with strict invalidation is prior art.
