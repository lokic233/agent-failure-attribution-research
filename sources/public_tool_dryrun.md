# Phase 0: Public tool dry run

Date: 2026-05-29 UTC
Operator: Navi (autonomous orchestration on cli:dengcchi-mac)

## Tools verified

| Tool | Endpoint | Status | Notes |
|---|---|---|---|
| Semantic Scholar | api.semanticscholar.org/graph/v1/paper/search | ✅ | Returns 429 on rapid-fire; backoff 4→7s recovers cleanly. n=5 confirmed for "agentic coding agents tool execution provenance" |
| OpenAlex | api.openalex.org/works | ✅ | Clean 200, fast. n=5 for "agent runtime provenance tool execution" |
| arXiv | export.arxiv.org/api/query | ✅ | Returns 429 on rapid queries; recovers within ~60s. Polite delay ≥ 3s required between calls. Single curl after cooldown: HTTP 200, 5168 bytes valid Atom XML, 0.71s |
| GitHub | api.github.com/search | ✅ | Clean 200. Limited to 60 req/h unauth; bumps to 5000 with `GITHUB_TOKEN`. n=5 for "swe-agent" repos and "openhands" repos |

## Sample results saved
- `raw/s2__agentic_coding_agents_tool_execution_provenance__7b7c592630.json`
- `raw/openalex__agent_runtime_provenance_tool_execution__e1d2b88e71.json`
- `raw/gh_repositories__SWE-agent_SWE-ReX_sandbox_tool_execution__92c9273877.json`
- arXiv probe: HTTP 200 confirmed, full retrieval will use `feedparser` with 3s polite delay

## Phase 0 verdict
GO. All four public APIs reachable from Mac. Orchestrator must:
- Apply 4s→7s exponential backoff on Semantic Scholar 429
- Sleep ≥ 3s between arXiv requests
- Resume on transient errors, never hard-fail on a single API hiccup
- Save raw JSON to `raw/` for every query (already implemented in `scripts/public_research_tools.py`)

## Confidential sources skipped
None. Run is on user's local Mac; only public APIs and local non-confidential files in this engagement directory.
