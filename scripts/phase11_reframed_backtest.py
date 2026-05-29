#!/usr/bin/env python3
"""
phase11_reframed_backtest.py

Take all "fresh direction" ideas (from ideas/fresh_directions/*.md) and run them
through the same backtest+consensus pipeline as Phase 9. This way the user gets
NOT just adversarial filtering of the 11 seeds, but adversarial filtering of the
20+ fresh ideas the parent session generated.

Outputs:
  cross_exam/phase11_fresh_<idea_id>_round<k>.md
  cross_exam/phase11_reframed_consensus.md
  reports/FINAL_PREMIUM_RESEARCH_REPORT_v4.md  (v2 + Phase 11 addendum)
"""
from __future__ import annotations
import os, sys, json, time, subprocess, re, traceback
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

# Import phase9 to reuse all its primitives
import phase9_backtest_consensus as p9
import public_research_tools as prt

LOGS = ROOT / "logs"
STATE = ROOT / "state"
CROSS = ROOT / "cross_exam"
REPORTS = ROOT / "reports"
IDEAS = ROOT / "ideas"
FRESH = IDEAS / "fresh_directions"
for p in [LOGS, STATE, CROSS, REPORTS, FRESH]:
    p.mkdir(parents=True, exist_ok=True)

P10_LOG = LOGS / "phase11.log"

def info(msg):
    ts = datetime.now(timezone.utc).isoformat().replace("+00:00","Z")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with P10_LOG.open("a") as f: f.write(line+"\n")

# --- Parse fresh-direction files ---
IDEA_HEADER_RE = re.compile(r"^## (IDEA_[A-Z]+_\d+):?\s*(.*)$", re.MULTILINE)

def parse_fresh_ideas() -> list[dict]:
    """Each idea is a markdown section starting with '## IDEA_XXX_N: title'."""
    ideas = []
    for md_file in sorted(FRESH.glob("*.md")):
        if md_file.name == "README.md": continue
        text = md_file.read_text()
        positions = [(m.start(), m.group(1), m.group(2).strip()) for m in IDEA_HEADER_RE.finditer(text)]
        for i, (start, idea_id, title) in enumerate(positions):
            end = positions[i+1][0] if i+1 < len(positions) else len(text)
            body = text[start:end]
            ideas.append({
                "id": idea_id,
                "title": title,
                "body": body,
                "source_file": md_file.name,
            })
    return ideas

# --- One round (reuses p9.run_round logic, but feeds fresh idea body instead of trial.md) ---
def fresh_run_round(idea: dict, history: list[str], k: int) -> dict:
    info(f"  === FRESH {idea['id']} ROUND {k} ===")
    cli = p9.ROUND_ROTATION[(k-1) % len(p9.ROUND_ROTATION)]

    # 1. recency sweep using keywords from idea title + body
    body = idea["body"]
    queries = []
    for kw in re.findall(r"\b(agent|tool|provenance|cache|replay|capability|attribution|infrastructure|sandbox|coding|workspace|conflict|scheduler|observability|causal|failure|consistency|determinism|memory|speculation|bisect|JIT|prefetch|admission|coordination|trust|reputation|federation|auction|pricing|edit|merge|fleet|placement|batching|dataflow|multi-modal|feedback|prompt|bisimulation|attention|attribution|LSM)\b", body.lower()):
        queries.append(kw)
    base = " ".join(sorted(set(queries))[:6]) or "agent infrastructure"
    sweep = p9.recency_sweep(idea["id"], base, since_year=2025)

    sweep_summary = []
    for src in ("s2","openalex","arxiv","github"):
        items = sweep.get("sources",{}).get(src,[]) or []
        for it in items[:5]:
            t = it.get("title") or it.get("display_name") or it.get("full_name") or ""
            y = it.get("year") or it.get("publication_year") or it.get("published","")[:4] or ""
            url = it.get("url") or it.get("html_url") or it.get("id","")
            sweep_summary.append(f"- ({src}, {y}) {t} -- {url}")
    sweep_text = "\n".join(sweep_summary[:30]) or "[no recent results]"

    # 2. citation extraction from idea body
    citations = p9.extract_citations(body)
    info(f"  extracted {len(citations)} citations")
    verifications = []
    for c in citations[:12]:
        v = p9.verify_citation(c)
        verifications.append(v)
    verified = [v for v in verifications if v["verified"]]
    unverified = [v for v in verifications if not v["verified"]]
    info(f"  verified={len(verified)} unverified={len(unverified)}")

    # 3. fetch full text of top-3 verified arxiv citations
    full_papers = []
    for v in verified[:3]:
        s = v.get("sources",{})
        ax = s.get("arxiv") or {}
        ax_id = ""
        if ax.get("id","").startswith("http"):
            m = re.search(r"abs/(\d{4}\.\d{4,5})", ax.get("id",""))
            if m: ax_id = m.group(1)
        if not ax_id and v["input"].get("kind") == "arxiv":
            ax_id = v["input"]["arxiv_id"]
        if ax_id:
            text = p9.fetch_full_paper(ax_id)
            full_papers.append({"arxiv_id": ax_id, "excerpt": text[:5000]})

    # 4. hostile pass
    hostile_prompt = f"""You are a hostile reviewer for ASPLOS/MLSys/SOSP. This is a FRESH-DIRECTION backtest, ROUND {k}/{p9.MAX_ROUNDS}.

IDEA UNDER REVIEW: {idea['id']} - {idea['title']}
{body[:6000]}

PRIOR ROUNDS' VERDICTS (most recent first):
{(chr(10)+chr(10)).join(history) if history else '[none]'}

FRESH RECENCY SWEEP (since 2025):
{sweep_text}

CITATIONS — VERIFICATION:
- VERIFIED in >=2 public sources: {len(verified)}
- UNVERIFIED (cannot hard-kill): {len(unverified)}

TOP-3 VERIFIED CLOSEST PAPERS:
{chr(10).join(['### '+p['arxiv_id']+chr(10)+p['excerpt'][:1800] for p in full_papers]) if full_papers else '[none]'}

YOUR TASK:
1. New prior art from recency sweep that the idea text MISSED. Cite name+year+URL. Be specific about MECHANISM OVERLAP.
2. For each verified citation, judge mechanism overlap as FATAL or PARTIAL.
3. Ignore unverified (they cannot kill).
4. What changed vs prior rounds?
5. ROUND {k} VERDICT: KILL | DOWNGRADE | SURVIVE

FORMAT (strict):
## Round {k} verdict
**LABEL:** [GREEN|YELLOW|RED]
**Rationale:** 2-4 sentences citing verified papers
**New prior art found:** bullet list
**Mechanism delta still standing:** 1-2 sentences
"""
    review = p9.call_with_fallback(cli, hostile_prompt, role=f"phase11_r{k}_{idea['id']}")
    m = re.search(r"\*\*LABEL:\*\*\s*\[?(GREEN|YELLOW|RED)\]?", review, re.IGNORECASE)
    verdict = m.group(1).upper() if m else "UNCLEAR"
    info(f"  ROUND {k} verdict for {idea['id']}: {verdict}")

    out_path = CROSS / f"phase11_fresh_{idea['id']}_r{k}.md"
    out_path.write_text(
        f"# Phase 11 Fresh-Direction Backtest -- {idea['id']} Round {k}\n\n"
        f"_Reviewer CLI: {cli}_\n_Time: {datetime.now(timezone.utc).isoformat()}_\n_Source: {idea['source_file']}_\n\n"
        f"## Idea title\n{idea['title']}\n\n"
        f"## Recency sweep\n{sweep_text}\n\n"
        f"## Citation verification\n- verified: {len(verified)} -- {[v['input'].get('title') or v['input'].get('query') or v['input'].get('arxiv_id') for v in verified]}\n"
        f"- unverified: {len(unverified)}\n\n"
        f"## Hostile review\n{review}\n"
    )
    return {"round": k, "cli": cli, "verdict": verdict, "summary": review[:500],
            "verified": len(verified), "unverified": len(unverified),
            "n_recent": sum(len(sweep["sources"].get(s,[])) for s in ("s2","openalex","arxiv","github"))}

def backtest_fresh(idea: dict) -> dict:
    info(f"\n========== FRESH BACKTEST {idea['id']} ({idea['title'][:60]}) ==========")
    history = []; rounds = []; stable = 0; last = None
    for k in range(1, p9.MAX_ROUNDS+1):
        try:
            r = fresh_run_round(idea, history, k)
        except Exception as e:
            info(f"  ROUND {k} EXC: {e!r}\n{traceback.format_exc()[:500]}")
            r = {"round":k,"cli":"?","verdict":"UNCLEAR","summary":f"exc: {e!r}","verified":0,"unverified":0,"n_recent":0}
        rounds.append(r)
        history.append(f"R{k} ({r['cli']}): {r['verdict']} - {r['summary']}")
        if r["verdict"] != "UNCLEAR" and r["verdict"] == last:
            stable += 1
            if stable >= p9.STABLE_ROUNDS_REQUIRED - 1:
                info(f"  CONSENSUS: {r['verdict']} after {k} rounds")
                break
        else:
            stable = 0
        last = r["verdict"]
    final = rounds[-1]["verdict"] if rounds else "UNCLEAR"
    return {"id": idea["id"], "title": idea["title"], "final": final, "n_rounds": len(rounds), "rounds": rounds}

def main():
    started = datetime.now(timezone.utc)
    info(f"=== Phase 11: Fresh-Direction Backtest ===")
    ideas = parse_fresh_ideas()
    info(f"parsed {len(ideas)} fresh ideas")
    if not ideas:
        info("no fresh ideas; skip")
        return

    # Phase 11: only run the 5 reframed candidates (IDEA_RF_*)
    rf_ideas = [i for i in ideas if i["id"].startswith("IDEA_RF_")]
    if rf_ideas:
        ideas = rf_ideas
        info(f"Phase 11: running ONLY {len(ideas)} reframed ideas: {[i['id'] for i in ideas]}")
    else:
        # fallback to old behavior if no RF ideas found
        if len(ideas) > 12:
            flagged = [i for i in ideas if "TOP PICK" in i["body"] or "HotOS-class" in i["body"]]
            rest = [i for i in ideas if i not in flagged]
            ideas = (flagged + rest)[:12]
            info(f"capped to top {len(ideas)}: {[i['id'] for i in ideas]}")

    summary = {"started": started.isoformat(), "ideas": {}}
    for idea in ideas:
        try:
            res = backtest_fresh(idea)
            summary["ideas"][idea["id"]] = res
        except Exception as e:
            info(f"FAIL {idea['id']}: {e!r}")
            summary["ideas"][idea["id"]] = {"error": str(e)}

    md = ["# Phase 11 -- Fresh-Direction Backtest Consensus\n",
          f"_Started: {started.isoformat()}_  _Finished: {datetime.now(timezone.utc).isoformat()}_\n",
          f"Total fresh ideas backtested: {len(summary['ideas'])}\n",
          "| Idea | Title | Final | n_rounds | Verdict trajectory | verif/recent |",
          "|---|---|---|---|---|---|"]
    finals = []
    for sid, res in summary["ideas"].items():
        if "rounds" not in res:
            md.append(f"| {sid} | -- | ERROR | - | - | {res.get('error','')[:80]} |")
            continue
        rbr = " -> ".join(f"{r['cli']}:{r['verdict']}" for r in res["rounds"])
        notes = f"verif={sum(r['verified'] for r in res['rounds'])} recent={sum(r['n_recent'] for r in res['rounds'])}"
        md.append(f"| {sid} | {res['title'][:60]} | **{res['final']}** | {res['n_rounds']} | {rbr} | {notes} |")
        finals.append(res['final'])

    has_green = any(v == "GREEN" for v in finals)
    has_yellow = any(v == "YELLOW" for v in finals)
    md.append("\n## Phase 11 final decision")
    green_ideas = [sid for sid, res in summary["ideas"].items() if isinstance(res, dict) and res.get("final") == "GREEN"]
    yellow_ideas = [sid for sid, res in summary["ideas"].items() if isinstance(res, dict) and res.get("final") == "YELLOW"]
    md.append(f"- GREEN survivors: {green_ideas}")
    md.append(f"- YELLOW survivors: {yellow_ideas}")
    if has_green:
        md.append("\n**FRESH GREEN IDEAS FOUND** — at least one fresh direction survives stable consensus. Combine with Phase 9 survivors for final ranking.")
    elif has_yellow:
        md.append("\n**FRESH YELLOW SURVIVORS** — these need source/trace audit before P0.")
    else:
        md.append("\n**NO FRESH GREEN** — main agent-infra search must rely on Phase 9 outcomes only.")

    (CROSS / "phase11_reframed_consensus.md").write_text("\n".join(md))
    (STATE / "phase_10.json").write_text(json.dumps(summary, default=str, indent=2))

    # Append to v2 → v3 final report
    v2 = REPORTS / "FINAL_PREMIUM_RESEARCH_REPORT_v3.md"
    v3 = REPORTS / "FINAL_PREMIUM_RESEARCH_REPORT_v4.md"
    v2_text = v2.read_text() if v2.exists() else (REPORTS / "FINAL_PREMIUM_RESEARCH_REPORT.md").read_text() if (REPORTS / "FINAL_PREMIUM_RESEARCH_REPORT.md").exists() else "# (no prior report)\n"
    addendum = "\n\n---\n\n# ADDENDUM: Phase 11 Fresh-Direction Backtest\n\n" + "\n".join(md)
    v3.write_text(v2_text + addendum)

    info(f"=== Phase 11 DONE ===")
    print("="*60)
    print(f"PHASE 10 CONSENSUS: {(CROSS/'phase11_reframed_consensus.md').resolve()}")
    print(f"FINAL v3 REPORT:    {v3.resolve()}")
    print(f"GREEN: {green_ideas}")
    print(f"YELLOW: {yellow_ideas}")
    print("="*60)

if __name__ == "__main__":
    main()
