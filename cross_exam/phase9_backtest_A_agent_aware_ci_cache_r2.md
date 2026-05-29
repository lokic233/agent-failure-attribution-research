# Phase 9 Backtest — Idea A_agent_aware_ci_cache Round 2

_Reviewer CLI: claude_
_Time: 2026-05-29T10:22:39.268465+00:00_

## Recency sweep summary
- (s2, 2025) AgentSight: System-Level Observability for AI Agents Using eBPF -- https://www.semanticscholar.org/paper/0e465e7e8502cc8ff9c8272d1cc74ec034353ecb
- (s2, 2025) KubeIntellect: A Modular LLM-Orchestrated Agent Framework for End-to-End Kubernetes Management -- https://www.semanticscholar.org/paper/8bc7555fc18b00330a0794188f6625e50669574c
- (s2, 2026) Agentic Observability: Automated Alert Triage for Adobe E-Commerce -- https://www.semanticscholar.org/paper/ff63ed4c5ad91db3974a318259955302387b35ca
- (s2, 2026) AgentTrust: Runtime Safety Evaluation and Interception for AI Agent Tool Use -- https://www.semanticscholar.org/paper/93d8f04eeb2d3fb53de9d2594fa075b2fa3cfb69
- (s2, 2026) Orla: A Library for Serving LLM-Based Multi-Agent Systems -- https://www.semanticscholar.org/paper/1ec2e677f37b2087e1ec4e80576e2ef7a4803f79

## Citation verification
- verified: 1 -- ['Curtsinger & Barowy, USENIX ATC']
- unverified (cannot hard-kill): 7

## Hostile review
## Round 2 verdict

**LABEL:** YELLOW

**Rationale:** The only citation verified in ≥2 public sources this round (DP-SAPF, 2026, arXiv:2605.30312) has zero mechanism overlap — it concerns differentially private image synthesis. Per protocol, unverified citations cannot kill, and the 7 unverified citations (including the Round 1 killshots BuildXL and Riker) are excluded from this round's assessment despite being trivially publicly accessible artifacts. However, the recency sweep surfaces **AgentSight (2025)**, which demonstrates eBPF-based system-level tracing applied specifically to AI agent workloads — this directly undermines the claimed novelty of the "eBPF + agent" combination that is the paper's core positioning. AgentSight validates that the research community has already connected eBPF instrumentation to the agent runtime observability problem, reducing the surviving delta to the caching/replay layer alone rather than the full eBPF-agent-tracing stack. Additionally, **AgentTrust (2026)** demonstrates runtime interception and sandboxing of agent tool calls, overlapping with the transparent command-wrapping mechanism. These two papers together erode the novelty surface significantly, even though neither implements the full provenance-keyed caching loop.

**New prior art found this round:**
- **AgentSight (2025)** — https://www.semanticscholar.org/paper/0e465e7e8502cc8ff9c8272d1cc74ec034353ecb — eBPF-based system-level observability for AI agents. Directly overlaps the eBPF tracing + agent workload component; stops short of caching/replay but establishes the tracing infrastructure as known art in the agent context.
- **AgentTrust (2026)** — https://www.semanticscholar.org/paper/93d8f04eeb2d3fb53de9d2594fa075b2fa3cfb69 — Runtime interception of agent tool use for safety. Overlaps the transparent command-interception wrapper layer, though for safety evaluation rather than caching.

**Mechanism delta still standing:** The surviving delta narrows to the *provenance-keyed caching and replay layer* — specifically, constructing content-addressed fingerprints from dynamically-traced I/O and using them for deterministic output replay with strict invalidation. AgentSight already owns eBPF+agent tracing; AgentTrust already owns transparent agent-command interception; the cache hit/replay semantics with conservative invalidation is what remains, and that component alone (divorced from the "novel eBPF tracing for agents" framing) resembles well-known memoization-with-observed-dependencies techniques even if the unverified BuildXL/Riker citations are set aside. Recommend narrowing the contribution claim to the *agent-loop-aware cache policy and planning API* rather than the full tracing-to-caching stack.
