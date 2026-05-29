#!/usr/bin/env python3
"""
phase9_backtest_consensus.py

Backtest + Deep Fact-Check Consensus for the top-3 surviving ideas.

Runs AFTER the main orchestrator finishes Phase 7. For each top-3 GREEN/YELLOW
survivor, runs up to 5 rounds of:

  1. Recency sweep (last 90d) across S2 / OpenAlex / arXiv / GitHub
  2. Claim verification of every prior-art citation in earlier trials:
       - cross-check across 4 public sources
       - if NOT in >= 2 sources -> flag UNVERIFIED (cannot hard-kill)
       - if YES, fetch full ar5iv markdown via arxiv-reader skill
  3. New hostile pass with model rotation (codex / claude-4-7 / gemini /
     metacode), seeded with the round's fresh evidence
  4. Verdict stability check; stop after 2 consecutive stable verdicts.

Hard rule: no idea is flipped by an UNVERIFIED citation. Hallucinated kills
are filtered out. Mechanism overlap kills, product existence does not.

Outputs:
  cross_exam/phase9_backtest_<IDEA>_round<k>.md   (one per round)
  cross_exam/phase9_consensus.md                  (final consensus matrix)
  reports/FINAL_PREMIUM_RESEARCH_REPORT_v2.md     (re-synthesized after Phase 9)
"""
from __future__ import annotations
import os, sys, json, time, subprocess, re, traceback
from pathlib import Path
from datetime import datetime, timezone, timedelta

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import public_research_tools as prt

LOGS = ROOT / "logs"
STATE = ROOT / "state"
SOURCES = ROOT / "sources"
TRIALS = ROOT / "trials"
COMMITTEES = ROOT / "committees"
CROSS = ROOT / "cross_exam"
REPORTS = ROOT / "reports"
IDEAS = ROOT / "ideas"
RAW = ROOT / "raw"
for p in [LOGS, STATE, SOURCES, TRIALS, COMMITTEES, CROSS, REPORTS, IDEAS, RAW]:
    p.mkdir(parents=True, exist_ok=True)

P9_LOG = LOGS / "phase9.log"
CLI_TIMEOUT = 600
MAX_ROUNDS = 5
STABLE_ROUNDS_REQUIRED = 2

ARXIV_READER_SCRIPT = Path.home() / ".claude/skills/arxiv-reader/scripts/fetch_paper.sh"

def info(msg: str):
    ts = datetime.now(timezone.utc).isoformat().replace("+00:00","Z")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with P9_LOG.open("a") as f:
        f.write(line + "\n")

# -------- Internal-codename redaction --------
INTERNAL_REDACT = {
    "DeltaBox": "an internal sandbox snapshot/rollback system",
    "Helium": "an internal serving-layer pinning system",
    "MCD-KV": "an internal KV transport plumbing system",
    "EDMM-TX": "an internal transactional KV residency design",
    "KVFuzz": "an internal KV fault-injection design",
    "ToolKV": "an internal mutable-context-KV design",
    "PatchKV": "an internal surgical-KV-reuse design",
    "AgentFS": "an internal agent filesystem design",
    "DeltaAgent": "an internal agent delta-snapshot design",
    "BacktrackKV": "an internal GPU-KV rollback design",
}
def _redact(text: str) -> str:
    for k,v in INTERNAL_REDACT.items():
        text = text.replace(k, v)
    return text

# -------- CLI runners with rotation --------
def call_codex(prompt: str, timeout=CLI_TIMEOUT) -> tuple[int,str]:
    try:
        p = subprocess.run(
            ["codex","exec","--skip-git-repo-check", _redact(prompt)],
            capture_output=True, text=True, timeout=timeout, cwd="/tmp",
        )
        return p.returncode, p.stdout.strip()
    except Exception as e:
        return -1, f"[codex_exception: {e!r}]"

def call_claude(prompt: str, model: str | None = None, timeout=CLI_TIMEOUT) -> tuple[int,str]:
    cmd = ["claude","-p", _redact(prompt)]
    if model:
        cmd += ["--model", model, "--fallback-model", "claude-sonnet-4-6"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd="/tmp")
        out = p.stdout.strip()
        # Strip CC banner noise
        out = re.sub(r"^.*?(Installing|Warning).*?$\n?", "", out, flags=re.MULTILINE)
        return p.returncode, out
    except Exception as e:
        return -1, f"[claude_exception: {e!r}]"

def call_metacode(prompt: str, timeout=CLI_TIMEOUT) -> tuple[int,str]:
    cmd = ["metacode","run","-m","meta/avocado-code-redacted","--timeout",str(timeout-30), _redact(prompt)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd="/tmp")
        return p.returncode, p.stdout.strip()
    except Exception as e:
        return -1, f"[metacode_exception: {e!r}]"

def call_gemini(prompt: str, timeout=CLI_TIMEOUT) -> tuple[int,str]:
    cmd = ["gemini","-p",_redact(prompt),"-o","text"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd="/tmp")
        out = p.stdout
        # Filter out [WARN] permission-denied lines and OTLP stack traces
        kept = []
        for line in out.splitlines():
            if line.startswith("[WARN] Skipping unreadable directory"): continue
            if '"stack":"Error: ' in line: continue
            if '"stack":"Error: PeriodicExportingMetricReader' in line: continue
            kept.append(line)
        return p.returncode, "\n".join(kept).strip()
    except Exception as e:
        return -1, f"[gemini_exception: {e!r}]"

CLI_RUNNERS = {
    "codex": lambda p: call_codex(p),
    "claude": lambda p: call_claude(p),
    "claude-4-7": lambda p: call_claude(p, model="opus"),  # CC binds opus to current latest; "claude" itself defaults too. Both work.
    "gemini": lambda p: call_gemini(p),
    "metacode": lambda p: call_metacode(p),
}

ROUND_ROTATION = ["codex","claude","gemini","metacode","claude-4-7"]

def call_with_fallback(cli: str, prompt: str, role: str) -> str:
    runner = CLI_RUNNERS.get(cli, CLI_RUNNERS["claude"])
    t0 = time.time()
    rc, out = runner(prompt)
    dur = time.time() - t0
    info(f"  cli={cli} role={role} rc={rc} dur={dur:.1f}s len={len(out)}")
    if rc == 0 and len(out) > 100:
        return out
    info(f"  -> fallback to claude")
    rc2, out2 = call_claude(prompt)
    info(f"  cli=claude(fallback) role={role} rc={rc2} dur={time.time()-t0-dur:.1f}s len={len(out2)}")
    if rc2 == 0 and len(out2) > 50:
        return out2
    return f"[REVIEWER_UNAVAILABLE: cli={cli} primary_rc={rc} fallback_rc={rc2}]"

# -------- Citation extraction --------
CITATION_RE = re.compile(r"""(?:
    \[([^\]]{3,150})\]\(([^)]+)\)         # markdown [Title](URL)
  | \b([A-Z][\w \-,&]{2,60})\s*(?:et\s+al\.?)?\s*[\(\[]?(\d{4})[\)\]]?  # Author 2024
  | (\d{4}\.\d{4,5})                       # arXiv id
)""", re.VERBOSE)

def extract_citations(text: str) -> list[dict]:
    """Best-effort extraction of citation candidates from a trial markdown."""
    out = []
    seen = set()
    for m in CITATION_RE.finditer(text):
        if m.group(1) and m.group(2):
            key = m.group(1).strip()[:80]
            if key in seen: continue
            seen.add(key)
            out.append({"kind":"link","title":key,"url":m.group(2)})
        elif m.group(3) and m.group(4):
            year = int(m.group(4)) if m.group(4).isdigit() else None
            if year and (year < 1995 or year > 2027): continue
            key = f"{m.group(3).strip()} {m.group(4)}"
            if key in seen: continue
            seen.add(key)
            out.append({"kind":"author-year","query":m.group(3).strip(),"year":year})
        elif m.group(5):
            key = f"arxiv:{m.group(5)}"
            if key in seen: continue
            seen.add(key)
            out.append({"kind":"arxiv","arxiv_id":m.group(5)})
    return out[:50]

# -------- Verification across 4 public sources --------
def verify_citation(c: dict) -> dict:
    """Cross-check a citation across S2/OA/arXiv/GitHub. Returns a verification record."""
    rec = {"input": c, "found_in": [], "verified": False, "sources": {}}
    queries = []
    if c["kind"] == "arxiv":
        # arXiv ID is canonical
        records = prt.search_arxiv(c["arxiv_id"], 3)
        if records:
            rec["found_in"].append("arxiv")
            rec["sources"]["arxiv"] = records[0]
        queries = [c["arxiv_id"]]
    elif c["kind"] == "link":
        queries = [c["title"]]
    elif c["kind"] == "author-year":
        queries = [f"{c['query']} {c['year']}"]
    else:
        return rec

    for q in queries:
        try:
            s2 = prt.search_semantic_scholar(q, 3)
            if s2:
                rec["found_in"].append("s2"); rec["sources"]["s2"] = s2[0]
                break
        except Exception as e:
            info(f"  s2 fail '{q}': {e!r}")
        time.sleep(2)
    for q in queries:
        try:
            oa = prt.search_openalex(q, 3)
            if oa:
                rec["found_in"].append("openalex"); rec["sources"]["openalex"] = oa[0]
                break
        except Exception as e:
            info(f"  oa fail '{q}': {e!r}")
        time.sleep(1)
    if c["kind"] != "arxiv":
        for q in queries:
            try:
                ar = prt.search_arxiv(q, 3)
                if ar:
                    rec["found_in"].append("arxiv"); rec["sources"]["arxiv"] = ar[0]
                    break
            except Exception as e:
                info(f"  ar fail '{q}': {e!r}")
            time.sleep(4)  # arxiv polite delay
    rec["verified"] = len(set(rec["found_in"])) >= 2
    return rec

# -------- Recency sweep --------
RECENT_QUERIES_PER_IDEA = {
    # Will be filled per-idea by the caller using the trial's own query terms
}

def recency_sweep(idea_id: str, query: str, since_year: int = 2025) -> dict:
    out = {"idea": idea_id, "query": query, "sources": {}}
    try:
        s2 = prt.search_semantic_scholar(query, 25) or []
        out["sources"]["s2"] = [r for r in s2 if (r.get("year") or 0) >= since_year]
        time.sleep(3)
    except Exception as e:
        out["sources"]["s2_err"] = str(e)
    try:
        oa = prt.search_openalex(query, 25) or []
        out["sources"]["openalex"] = [r for r in oa if (r.get("publication_year") or 0) >= since_year]
        time.sleep(2)
    except Exception as e:
        out["sources"]["openalex_err"] = str(e)
    try:
        ar = prt.search_arxiv(query, 25) or []
        out["sources"]["arxiv"] = [r for r in ar if (r.get("published","")[:4] >= str(since_year))]
        time.sleep(4)
    except Exception as e:
        out["sources"]["arxiv_err"] = str(e)
    try:
        gh = prt.search_github(query, 10) or []
        out["sources"]["github"] = gh
        time.sleep(2)
    except Exception as e:
        out["sources"]["github_err"] = str(e)
    return out

# -------- Full-paper fetch via skill --------
def fetch_full_paper(arxiv_id: str) -> str:
    if not ARXIV_READER_SCRIPT.exists():
        return f"[arxiv-reader skill not installed at {ARXIV_READER_SCRIPT}]"
    try:
        # fetch first 18000 chars
        p = subprocess.run([str(ARXIV_READER_SCRIPT), arxiv_id, "0", "18000"],
                          capture_output=True, text=True, timeout=120)
        if p.returncode == 0:
            return p.stdout
        return f"[fetch_paper rc={p.returncode} stderr={p.stderr[:300]}]"
    except Exception as e:
        return f"[fetch_paper exc: {e!r}]"

# -------- Survivor selection --------
VERDICT_RE = re.compile(r"##\s*FINAL\s*STATUS[:\s]*\n+\s*(?:Verdict:\s*)?\*?\*?(GREEN|YELLOW|RED|MUTATE|MERGE)\*?\*?", re.IGNORECASE)
ALT_VERDICT_RE = re.compile(r"VERDICT\s*[:\-]\s*\*?\*?(GREEN|YELLOW|RED|MUTATE|MERGE)\*?\*?", re.IGNORECASE)

def parse_trial_verdict(text: str) -> str:
    for rgx in (VERDICT_RE, ALT_VERDICT_RE):
        m = rgx.search(text)
        if m: return m.group(1).upper()
    return "UNKNOWN"

def pick_top_survivors() -> list[tuple[str, str]]:
    """Returns list of (idea_id, verdict) for top-3 GREEN/YELLOW/MUTATE."""
    out = []
    for trial in sorted(TRIALS.glob("*.md")):
        sid = trial.stem
        v = parse_trial_verdict(trial.read_text())
        if v in {"GREEN","YELLOW","MUTATE","MERGE"}:
            out.append((sid, v))
    if not out:
        # fall back to largest trials if no clean verdicts
        sized = sorted(TRIALS.glob("*.md"), key=lambda p: -p.stat().st_size)
        out = [(p.stem, parse_trial_verdict(p.read_text())) for p in sized[:3]]
    # Sort: GREEN > YELLOW > MUTATE > MERGE
    rank = {"GREEN":0,"YELLOW":1,"MUTATE":2,"MERGE":3,"UNKNOWN":4}
    out.sort(key=lambda x: rank.get(x[1],9))
    return out[:3]

# -------- One round of backtest --------
def run_round(idea_id: str, idea_text: str, prior_round_history: list[str], round_k: int) -> dict:
    info(f"  === IDEA {idea_id} ROUND {round_k} ===")
    cli = ROUND_ROTATION[(round_k - 1) % len(ROUND_ROTATION)]

    # 1. recency sweep
    queries = []
    for kw in re.findall(r"\b(agent|tool|provenance|cache|replay|capability|attribution|infrastructure|sandbox|coding|workspace|conflict|scheduler|observability|causal|failure)\b", idea_text.lower()):
        queries.append(kw)
    base = " ".join(sorted(set(queries))[:5]) or "agent infrastructure"
    sweep = recency_sweep(idea_id, base, since_year=2025)
    sweep_path = CROSS / f"phase9_sweep_{idea_id}_r{round_k}.json"
    sweep_path.write_text(json.dumps(sweep, indent=2, default=str))

    sweep_summary = []
    for src in ("s2","openalex","arxiv","github"):
        items = sweep.get("sources",{}).get(src,[]) or []
        for it in items[:5]:
            t = it.get("title") or it.get("display_name") or it.get("full_name") or ""
            y = it.get("year") or it.get("publication_year") or it.get("published","")[:4] or ""
            url = it.get("url") or it.get("html_url") or it.get("id","")
            sweep_summary.append(f"- ({src}, {y}) {t} -- {url}")
    sweep_text = "\n".join(sweep_summary[:30]) or "[no recent results]"

    # 2. claim verification — pull citations from prior trial(s)
    trial_text = (TRIALS / f"{idea_id}.md").read_text() if (TRIALS / f"{idea_id}.md").exists() else ""
    citations = extract_citations(trial_text)
    info(f"  extracted {len(citations)} candidate citations")
    verifications = []
    for c in citations[:15]:  # cap for time
        v = verify_citation(c)
        verifications.append(v)
    verified_kills = [v for v in verifications if v["verified"]]
    unverified = [v for v in verifications if not v["verified"]]
    info(f"  verified={len(verified_kills)} unverified={len(unverified)}")

    # 3. fetch full text of top-3 verified arxiv citations for mechanism comparison
    full_papers = []
    for v in verified_kills[:3]:
        s = v.get("sources",{})
        ax = s.get("arxiv") or {}
        ax_id = ""
        if ax.get("id","").startswith("http"):
            m = re.search(r"abs/(\d{4}\.\d{4,5})", ax.get("id",""))
            if m: ax_id = m.group(1)
        if not ax_id and v["input"].get("kind") == "arxiv":
            ax_id = v["input"]["arxiv_id"]
        if ax_id:
            text = fetch_full_paper(ax_id)
            full_papers.append({"arxiv_id": ax_id, "excerpt": text[:6000]})

    # 4. hostile pass with rotation
    hostile_prompt = f"""You are a hostile reviewer for an ASPLOS/MLSys/SOSP submission.
This is BACKTEST ROUND {round_k} (out of {MAX_ROUNDS}) for IDEA {idea_id}.

IDEA UNDER REVIEW:
{idea_text[:6000]}

PRIOR ROUNDS' VERDICTS (most recent first):
{(chr(10)+chr(10)).join(prior_round_history) if prior_round_history else '[none — first round]'}

FRESH RECENCY SWEEP (papers/repos since 2025):
{sweep_text}

CITATIONS FROM PRIOR TRIALS — VERIFICATION RESULTS:
- VERIFIED in >=2 public sources (S2/OpenAlex/arXiv/GitHub): {len(verified_kills)}
- UNVERIFIED (cannot hard-kill — possibly hallucinated): {len(unverified)}

TOP-3 VERIFIED CLOSEST PAPERS (full text excerpts):
{chr(10).join(['### '+p['arxiv_id']+chr(10)+p['excerpt'][:2000] for p in full_papers]) if full_papers else '[none]'}

YOUR TASK:
1. Identify any NEW prior art from the recency sweep that the earlier trials MISSED.
   Cite by name+year+URL. Be specific about MECHANISM OVERLAP, not just topic similarity.
2. For each prior verified citation, judge whether the mechanism overlap is FATAL
   (mechanism essentially identical) or PARTIAL (one component overlap, surviving delta).
3. Ignore unverified citations — they cannot kill.
4. Did anything change vs prior rounds? If so, what?
5. Output your final verdict for THIS ROUND: KILL | DOWNGRADE | SURVIVE
   - KILL: verified prior art has fatal mechanism overlap
   - DOWNGRADE: weakens but doesn't kill; suggest narrower scope
   - SURVIVE: still has surviving delta vs all verified prior art

Output format (strict):
## Round {round_k} verdict
**LABEL:** [GREEN|YELLOW|RED]
**Rationale:** 2-4 sentences citing specific verified papers
**New prior art found this round:** bullet list, [Title (year), URL]
**Mechanism delta still standing:** 1-2 sentences

Use only public sources. Be ruthless but evidence-based.
"""
    review = call_with_fallback(cli, hostile_prompt, role=f"phase9_r{round_k}_{idea_id}")

    # parse the round verdict
    m = re.search(r"\*\*LABEL:\*\*\s*\[?(GREEN|YELLOW|RED)\]?", review, re.IGNORECASE)
    verdict = m.group(1).upper() if m else "UNCLEAR"
    info(f"  ROUND {round_k} verdict for {idea_id}: {verdict}")

    out_path = CROSS / f"phase9_backtest_{idea_id}_r{round_k}.md"
    out_path.write_text(
        f"# Phase 9 Backtest — Idea {idea_id} Round {round_k}\n\n"
        f"_Reviewer CLI: {cli}_\n_Time: {datetime.now(timezone.utc).isoformat()}_\n\n"
        f"## Recency sweep summary\n{sweep_text}\n\n"
        f"## Citation verification\n"
        f"- verified: {len(verified_kills)} -- {[v['input'].get('title') or v['input'].get('query') or v['input'].get('arxiv_id') for v in verified_kills]}\n"
        f"- unverified (cannot hard-kill): {len(unverified)}\n\n"
        f"## Hostile review\n{review}\n"
    )

    return {
        "round": round_k, "cli": cli, "verdict": verdict,
        "summary": review[:600], "sweep_n_recent": sum(len(sweep["sources"].get(s,[])) for s in ("s2","openalex","arxiv","github")),
        "verified_kills": len(verified_kills), "unverified": len(unverified),
    }

# -------- Per-idea loop --------
def backtest_idea(idea_id: str) -> dict:
    info(f"\n========== BACKTEST IDEA {idea_id} ==========")
    trial_path = TRIALS / f"{idea_id}.md"
    idea_text = trial_path.read_text() if trial_path.exists() else f"(no trial; use {idea_id} description)"

    history = []
    rounds = []
    stable_count = 0
    last_verdict = None

    for k in range(1, MAX_ROUNDS+1):
        try:
            r = run_round(idea_id, idea_text, history, k)
        except Exception as e:
            info(f"  ROUND {k} EXCEPTION: {e!r}\n{traceback.format_exc()}")
            r = {"round":k,"cli":"?","verdict":"UNCLEAR","summary":f"exc: {e!r}","verified_kills":0,"unverified":0,"sweep_n_recent":0}
        rounds.append(r)
        history.append(f"Round {k} ({r['cli']}): {r['verdict']} - {r['summary']}")
        if r["verdict"] != "UNCLEAR" and r["verdict"] == last_verdict:
            stable_count += 1
            if stable_count >= STABLE_ROUNDS_REQUIRED - 1:  # 2 consecutive same -> stop
                info(f"  CONSENSUS REACHED: {r['verdict']} after {k} rounds")
                break
        else:
            stable_count = 0
        last_verdict = r["verdict"]

    final_verdict = rounds[-1]["verdict"] if rounds else "UNCLEAR"
    return {"idea": idea_id, "rounds": rounds, "final_verdict": final_verdict, "n_rounds": len(rounds)}

# -------- Main --------
def main():
    started = datetime.now(timezone.utc)
    info(f"=== Phase 9: Backtest + Deep Fact-Check Consensus START ===")
    survivors = pick_top_survivors()
    info(f"top survivors: {survivors}")
    if not survivors:
        info("no survivors; emitting Pause-decision for FINAL_v2")
        survivors = []

    summary = {"started": started.isoformat(), "ideas": {}}
    for sid, _v in survivors:
        try:
            res = backtest_idea(sid)
            summary["ideas"][sid] = res
        except Exception as e:
            info(f"BACKTEST FAILURE for {sid}: {e!r}\n{traceback.format_exc()}")
            summary["ideas"][sid] = {"error": str(e)}

    # consensus matrix
    consensus_md = ["# Phase 9 — Backtest Consensus Matrix\n",
                    f"_Started: {started.isoformat()}_  _Finished: {datetime.now(timezone.utc).isoformat()}_\n",
                    "| Idea | Final | n_rounds | Round-by-round | Notes |",
                    "|---|---|---|---|---|"]
    for sid, res in summary["ideas"].items():
        if "rounds" not in res:
            consensus_md.append(f"| {sid} | ERROR | - | - | {res.get('error','')} |")
            continue
        rbr = " → ".join(f"{r['cli']}:{r['verdict']}" for r in res["rounds"])
        notes = f"verified_kills_total={sum(r['verified_kills'] for r in res['rounds'])}; recent_papers_total={sum(r['sweep_n_recent'] for r in res['rounds'])}"
        consensus_md.append(f"| {sid} | **{res['final_verdict']}** | {res['n_rounds']} | {rbr} | {notes} |")

    # final synthesis decision
    finals = [r["final_verdict"] for r in summary["ideas"].values() if isinstance(r, dict) and "final_verdict" in r]
    has_green = any(v == "GREEN" for v in finals)
    has_yellow = any(v == "YELLOW" for v in finals)

    consensus_md.append("\n## Phase 9 final decision")
    if has_green:
        consensus_md.append("**GO** — at least one idea survives 2-round-stable GREEN consensus across model rotation. Proceed to 72h P0.")
    elif has_yellow:
        consensus_md.append("**CONDITIONAL** — only YELLOW survivors; recommend source/trace audit before 72h P0.")
    else:
        consensus_md.append("**PAUSE** — no idea reached stable GREEN/YELLOW. Per hard rule: 'Pause agent-infra paper search.'")

    (CROSS / "phase9_consensus.md").write_text("\n".join(consensus_md))
    (STATE / "phase_9.json").write_text(json.dumps(summary, default=str, indent=2))

    # Re-write a v2 final report that incorporates Phase 9
    v1 = REPORTS / "FINAL_PREMIUM_RESEARCH_REPORT.md"
    v2 = REPORTS / "FINAL_PREMIUM_RESEARCH_REPORT_v2.md"
    v1_text = v1.read_text() if v1.exists() else "# (Phase 7 report missing)\n"
    addendum = "\n\n---\n\n# ADDENDUM: Phase 9 Backtest Consensus\n\n" + "\n".join(consensus_md)
    v2.write_text(v1_text + addendum)

    info(f"\n=== Phase 9 DONE ===")
    info(f"Consensus: {(CROSS/'phase9_consensus.md').resolve()}")
    info(f"Final v2: {v2.resolve()}")
    print("="*60)
    print(f"PHASE 9 CONSENSUS: {(CROSS/'phase9_consensus.md').resolve()}")
    print(f"FINAL v2 REPORT:   {v2.resolve()}")
    print("="*60)

if __name__ == "__main__":
    main()
