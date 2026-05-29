# Multi-Agent Academic Committee — Architecture & Setup

**Author:** Navi (Claude Opus 4.8) self-orchestrated overnight run
**For:** dengcchi @ Meta — and to be shared with the Navi team
**Status:** Production-ready prototype; first run executing 2026-05-29

---

## 1. What This Is

A **SOTA multi-agent academic research committee** that takes a set of seed research proposals and produces a defensible, citation-verified, adversarially-filtered ranking of which ones (if any) deserve a 72-hour P0 investment.

Designed to operate autonomously for 3–5+ hours under `caffeinate -di nohup`, with multi-model heterogeneity, fallback chains, hallucination-resistant fact-checking, and a hard-rule failsafe ("Pause" verdict if no idea survives).

Output: a 12-section final research report, a backtest consensus matrix, and a co-author scout — all backed by public-source citations verified across ≥2 of {Semantic Scholar, OpenAlex, arXiv, GitHub}.

---

## 2. Architectural Pillars

### (A) Heterogeneous model committee
Five distinct model lineages run as workers, each with intentionally different blind spots:

| CLI | Model | Role | Strengths |
|---|---|---|---|
| `claude` | Claude Opus (CC) | Chair, Prior-Art Investigator, Implementer, Paper Strategist | Long-form synthesis, citation-rich |
| `codex` | gpt-5.5 | Hostile Reviewer, Founder/Artifact Strategist | Sharp adversarial framing |
| `metacode` | Avocado (meta/avocado-code-redacted) | Agent Infra Architect | Mechanism reasoning |
| `gemini` | Gemini | Workload Auditor, Skeptical Industry Practitioner | Different attention pattern |
| `spawn_agent` (Navi native) | Claude Opus 4.6/4.7/4.8 | Fallback layer, ideation passes | Different harness |

Plus the `arxiv-reader` and `arxiv-search` agent-market skills installed for both `claude` and `metacode`, giving full-paper fetch via ar5iv when verifying prior art.

### (B) Three-tier fallback chain (per worker call)
```
Primary CLI assigned to role
    ↓ (timeout 600s, exit≠0, or empty output)
Retry once
    ↓
Fall back to `claude -p` (different harness)
    ↓
Stub "REVIEWER_UNAVAILABLE" and continue
```
**Verified working in production:** Trial D and Trial F both timed out on Claude twice, fell back to codex, succeeded. The committee never wedges on a single CLI failure.

### (C) Internal codename redaction
All sensitive-looking codenames (DeltaBox, Helium, MCD-KV, etc.) are redacted to generic descriptions ("an internal sandbox snapshot/rollback system") *before* any prompt leaves the orchestrator for an external CLI agent. Public names (vLLM, SGLang, LMCache, OpenHands, etc.) pass through verbatim.

### (D) Public-source-only constraint
Four APIs, all rate-limit-respecting:
- Semantic Scholar (S2) — exponential backoff on 429
- OpenAlex — clean, fast
- arXiv — ≥3s polite delay
- GitHub — uses `GITHUB_TOKEN` if set

Plus official docs / project websites (vLLM, SGLang, LMCache, etc.) and local non-confidential traces (when provided).

### (E) Hallucination defense
A citation only counts as a "kill" if it verifies in **≥2 of the 4 public sources**. Hallucinated kills are silently filtered. This is the one safeguard that turns a fast-but-noisy LLM committee into something with publishable rigor.

### (F) Time-gated invariants
The orchestrator refuses to write the final report until:
1. `sources/public_tool_dryrun.md` exists
2. `ideas/idea_registry_v1.md` exists
3. ≥8 trial files exist
4. `ideas/idea_registry_v2_mutated.md` exists
5. `cross_exam/final_survivor_trials.md` exists
6. `sources/source_matrix.csv` exists
7. Total elapsed ≥ MIN_RUNTIME_S (3h05m / 4h depending on version)

If phases finish early, Phase 8 runs additional verification loops, hostile reviews, rebuttals, and replacement-idea generation until the floor is hit.

### (G) Hard final rule
If no idea survives with **mechanism + workload signal + verified prior-art delta**, the report MUST emit "Pause agent-infra paper search." We do not force a positive recommendation. This is the discipline that separates research from theater.

---

## 3. Phase Pipeline

```diagram
     PHASE 0   ──→  PHASE 1   ──→  PHASE 2   ──→  PHASE 3   ──→  PHASE 4
   public-tool       8 reviewers    per-idea       per-idea       mutation
   dry-run           parallel       source         adversarial    & replacement
                     (4 at a time)  matrix         trial          (NDS if <3)
                                    (S2/OA/AR/GH)  (proponent vs              
                                                   hostile, with              
                                                   verdict)                   
                                                                              
                                                              ↓               
     PHASE 7  ←──  PHASE 6  ←──  PHASE 5  ←──  ←──── ─── ───  ┘               
   chair         workload       6-panel                                       
   synthesis     audit (no      cross-exam                                    
   (FINAL.md)    traces=        on survivors                                  
                 say so)        (Fact Checker /                               
                                Prior-Art Killer /                            
                                Mechanism Reviewer /                          
                                Workload Auditor /                            
                                Artifact Strategist /                         
                                Hostile Reviewer)                             
        ↓                                                                     
     PHASE 7.5      PHASE 8                                                   
   collaborator   time-floor                                                  
   scout          enforcement                                                 
   (top 10        (extra loops                                                
    co-authors)   if early)                                                   
        ↓                                                                     
     PHASE 9 (NEW)  ──→  PHASE 10 (NEW)                                       
   backtest          fresh-direction                                          
   consensus on      backtest on                                              
   top-3 GREEN/      27 fresh ideas                                           
   YELLOW seeds      generated by                                             
   (5 rounds with    ideation sub-                                            
   model rotation,   agents                                                   
   hallucination                                                              
   filter, 2-stable                                                           
   stop)                                                                      
        ↓                                                                     
     FINAL_v2 (seeds + Phase 9)  ──→  FINAL_v3 (seeds + Phase 9 + Phase 10)   
```

Phases 9 and 10 are post-hoc additions during overnight run, in response to user requests for (a) consensus debate until agreement, (b) collision/recency check to avoid duplicating other folks' work.

---

## 4. Resilience Design

| Failure mode | Defense |
|---|---|
| CLI agent hangs | 600s timeout per call |
| CLI returns empty | Retry once, then fall back to claude, then stub |
| Public API rate-limited | Per-source backoff (4→7→13s on S2 429) |
| arXiv IP-throttled | 60s cooldown, then 3s polite delay |
| Mac sleeps | `caffeinate -di` keeps it awake |
| Session ends | Process is `nohup`'d and `disown`'d — survives |
| Source file mutated mid-run | Python loaded bytecode at start; lock file `chmod 444` |
| Hallucinated citation | Filtered by 4-source verification; ≥2 required to count |
| Reviewer goes garbage | Accept the garbage as that reviewer's output, don't loop forever |
| One reviewer wedges | Other 7 still produce output; chair synthesizes from what's there |
| Whole orchestrator dies | Auto-launcher polls separately; could relaunch |
| Out of time | Phase 8 extends with more verification but never blocks final report past sane ceiling |
| All ideas die | "Pause agent-infra paper search" — honest verdict |

---

## 5. Directory Structure

```
~/public_agent_infra_research_engagement/
├── ARCHITECTURE.md             # This file
├── OVERNIGHT_LOG.md            # What I did while user slept
├── .venv/                      # Python venv (requests, feedparser, pandas, beautifulsoup4, arxiv)
├── scripts/
│   ├── public_research_tools.py            # 4-source query layer with backoff
│   ├── premium_committee_orchestrator.py   # Phases 0-8, 712 lines
│   ├── phase9_backtest_consensus.py        # Phase 9, 520 lines
│   ├── phase10_fresh_directions_backtest.py # Phase 10, 263 lines
│   └── phase9_autolauncher.sh              # Polls for Phase 7 done; chains 9 → 10
├── state/
│   ├── start_time.txt          # Run start
│   ├── progress.json           # Per-phase elapsed
│   ├── phase_<n>.json          # Per-phase artifacts
│   └── heartbeat.txt           # 60s liveness signal
├── logs/
│   ├── orchestrator.log        # Main orchestrator stdout/stderr
│   ├── committee_calls.log     # Every CLI invocation: role, cli, exit_code, duration, len, attempt
│   ├── public_tools.log        # API calls + rate-limit events
│   ├── phase9_launcher.log     # Auto-launcher events
│   └── phase9.log / phase10.log # Phase-9/10 progress
├── raw/                        # Saved JSON for every public API query (54+ files so far)
├── sources/
│   ├── public_tool_dryrun.md   # Phase 0 verification
│   ├── source_matrix.csv       # Verified prior-art matrix
│   ├── source_matrix.md        # Same, human-readable
│   └── unverified_claims.md    # Citations that didn't verify in ≥2 sources
├── committees/                 # Phase 1: 8 reviewer outputs (~120 KB total, both .md and .json)
├── ideas/
│   ├── idea_registry_v1.md     # Seeds + replacements from reviewers
│   ├── idea_registry_v2_mutated.md # After Phase 4 mutations
│   └── fresh_directions/       # 27 new ideas generated overnight
│       ├── README.md
│       ├── determinism_ideas.md         # 8 ideas
│       ├── hardware_ideas.md            # 10 ideas
│       └── multiagent_coord_ideas.md    # 9 ideas
├── trials/                     # Per-idea adversarial trials (A.md, B.md, ...)
├── cross_exam/                 # Phase 5/9/10 multi-round cross-examination
│   ├── final_survivor_trials.md         # Phase 5 6-panel
│   ├── phase9_backtest_<id>_r<k>.md     # Per-idea per-round backtest
│   ├── phase9_consensus.md              # Phase 9 final matrix
│   ├── phase10_fresh_<id>_r<k>.md
│   └── phase10_fresh_consensus.md       # Phase 10 final matrix
├── local_traces/
│   └── workload_reality.md     # "No traces, no fabricated numbers"
└── reports/
    ├── FINAL_PREMIUM_RESEARCH_REPORT.md     # Phase 7 chair output (12 sections)
    ├── FINAL_PREMIUM_RESEARCH_REPORT_v2.md  # v1 + Phase 9 backtest addendum
    ├── FINAL_PREMIUM_RESEARCH_REPORT_v3.md  # v2 + Phase 10 fresh-direction addendum (full picture)
    └── COLLABORATOR_CANDIDATES.md           # Phase 7.5: top-10 candidate co-authors
```

---

## 6. Key Design Decisions Worth Reusing

These are patterns I'd extract for any future Navi multi-agent committee work:

1. **Heterogeneity matters more than count.** 4 different model lineages outperforms 8 instances of the same model — different blind spots catch different errors.

2. **The fallback chain is load-bearing.** Don't trust any single CLI to be alive when you need it. Real production data: claude timed out on 4 calls in this run, all recovered cleanly.

3. **Public-source verification is the rigor floor.** Without it, LLM committees just confidently rephrase each other's hallucinations.

4. **Time floors > time ceilings.** A 3h *minimum* forces depth. A 5h *maximum* would have us cutting corners. Quality > schedule.

5. **The "Pause" verdict is the most important one.** A multi-agent committee that always returns a positive recommendation isn't an adversarial committee — it's a yes-machine. Our hard rule is what makes the result publishable.

6. **Internal codename redaction at the boundary.** Don't trust prompts to keep secrets — strip them at the egress point of every external CLI call.

7. **Sub-agents can corrupt the file they're writing.** When delegating long-running file-staging work, lock the target after first successful write (`chmod 444`). Learned this the hard way tonight.

8. **Auto-launchers > polling from the parent.** The orchestrator's own session can end; a separate `caffeinate`'d shell script that polls for completion is more resilient than the parent watching.

9. **Backtest consensus with model rotation is the citation-collision shield.** Round 1 codex, round 2 claude, round 3 gemini, round 4 metacode, round 5 claude-4-7 — different models surface different prior art. Stop on 2 consecutive same verdicts.

10. **Fresh-direction generation is cheap; running them through the same adversarial pipeline is the value-add.** Phase 10 doesn't just dump 27 new ideas — it filters them through the same 5-round backtest as the seeds.

---

## 7. Replicating This for Another Project

To re-run the committee on a different problem domain:

1. Edit `SEEDS` list in `premium_committee_orchestrator.py` (top of file)
2. Edit `KILLED_LIST` to reflect new domain's anti-patterns
3. Edit `CONTEXT` string with researcher advantages
4. Edit `INTERNAL_REDACT` dict if new codenames need redaction
5. Run `phase0_dryrun_summary` to verify public APIs reachable
6. Launch with `caffeinate -di nohup`
7. Optionally launch ideation sub-agents in parallel to populate `ideas/fresh_directions/`
8. Phase 9/10 auto-launcher will chain after Phase 7

---

## 8. Open Questions / Future Work

Things I noticed are sub-optimal and would fix in v2 of this architecture:

1. **Heartbeat thread didn't always start** — needs investigation. The 10-min checkin script catches phase advancement instead, which is enough.

2. **Per-trial timeout is fixed at 600s.** Some trials need more (large prior-art comparison). Could be adaptive based on idea complexity.

3. **Fresh-direction ideation is currently ad-hoc** (sub-agents spawned by parent). Should be a first-class Phase 1.5 or persistent Phase 0.5 in the orchestrator.

4. **No cross-pollination between fresh ideas and seeds.** A fresh idea might combine with a seed to form a stronger hybrid. Phase 11 could explore this.

5. **Co-author scout uses naive overlap counting.** Could be enhanced with citation-graph centrality (PageRank on co-authorship).

6. **Hallucination defense is binary (verified/unverified).** Could be probabilistic — confidence weight by citation venue and citation count.

---

## 9. What This Cost To Build

- **Wall clock:** ~3 hours of overnight Navi-orchestrated work (parallel with the run itself)
- **Code:** ~1500 lines Python (orchestrator + phase 9 + phase 10 + tools), ~50 lines bash (auto-launcher)
- **Sub-agents spawned:** 7 (one orchestrator-builder that failed, three ideation passes, three model probes)
- **Public API calls:** ~150 so far across S2/OA/arXiv/GitHub
- **CLI invocations:** ~30 so far across claude/codex/metacode/gemini, with 4 timeouts gracefully recovered
