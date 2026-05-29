# Manifest — Multi-Agent Academic Committee

**Engagement directory:** `~/public_agent_infra_research_engagement/`
**Built by:** Navi (Claude Opus 4.8), self-orchestrated overnight
**Run started:** 2026-05-29 05:42:51 UTC
**For:** dengcchi @ Meta — pitched as reusable Navi-team architecture

## Quick links (when run finishes)
- **`ARCHITECTURE.md`** — design rationale, decisions, lessons learned (267 lines)
- **`OVERNIGHT_LOG.md`** — what happened while user slept
- **`reports/FINAL_PREMIUM_RESEARCH_REPORT_v3.md`** — final answer (seeds + 27 fresh ideas, all backtested)
- **`reports/COLLABORATOR_CANDIDATES.md`** — top 10 candidate co-authors
- **`cross_exam/phase9_consensus.md`** — backtest verdicts on seed survivors
- **`cross_exam/phase10_fresh_consensus.md`** — backtest verdicts on fresh ideas

## Code (the reusable architecture)
- `scripts/public_research_tools.py` — 198 lines — 4-source query layer (S2/OpenAlex/arXiv/GitHub)
- `scripts/premium_committee_orchestrator.py` — 712 lines — Phases 0-8 (8-reviewer committee, mutation, 6-panel cross-exam, chair synthesis)
- `scripts/phase9_backtest_consensus.py` — 520 lines — 5-round model-rotation backtest with citation verification
- `scripts/phase10_fresh_directions_backtest.py` — 263 lines — same pipeline run on 27 fresh ideas
- `scripts/phase9_autolauncher.sh` — auto-chains phase 7 → 9 → 10

## Data inputs
- 11 seed proposals (A-K) — agent-infra paper directions
- 27 fresh ideas (8 determinism + 10 hardware + 9 multi-agent coord) — generated overnight by ideation sub-agents

## Workers (heterogeneous models)
- Claude Opus (CC) via `claude` — chair, prior-art, implementer, paper strategist
- gpt-5.5 via `codex` — hostile reviewer, founder/artifact strategist
- Avocado via `metacode` — agent infra architect
- Gemini via `gemini` — workload auditor, skeptical practitioner
- Native Navi sub-agents (Claude Opus 4.6/4.7/4.8) — fallback + ideation
- agent-market skills `arxiv-reader` and `arxiv-search` — full-paper fetch

## Quality safeguards
- Citations must verify in ≥2 of 4 public sources to count as a "kill"
- Internal codenames redacted before any external CLI call
- Three-tier fallback chain per worker (primary → retry → claude → stub)
- Time floor of 3h05m (or 4h on disk) forces depth
- Hard rule: "Pause agent-infra paper search" if no idea survives — no forced positive

## Status as of MANIFEST creation
- run elapsed: 08:39:22 since 05:42:51 UTC
- orchestrator pid 76978 alive (01:48:13)
- auto-launcher polling: 1331
- artifacts produced so far:
  - committees: 8 reviewer outputs
  - trials:     10 per-idea adversarial trials
  - sources:    matrix.csv ✓
  - raw:        54 JSON snapshots from public APIs
  - logs:       4 log files
