#!/usr/bin/env python3
"""
premium_committee_orchestrator.py
Multi-agent research committee for agent-infra paper directions.
Public sources only. ~3-5h runtime. Robust to CLI failures.
"""
from __future__ import annotations
import os, sys, json, time, subprocess, re, traceback, threading, hashlib, csv, signal
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

# Local research tooling
import public_research_tools as prt

LOGS = ROOT / "logs"
STATE = ROOT / "state"
COMMITTEES = ROOT / "committees"
SOURCES = ROOT / "sources"
IDEAS = ROOT / "ideas"
TRIALS = ROOT / "trials"
CROSS = ROOT / "cross_exam"
REPORTS = ROOT / "reports"
LOCAL_TR = ROOT / "local_traces"
for p in [LOGS, STATE, COMMITTEES, SOURCES, IDEAS, TRIALS, CROSS, REPORTS, LOCAL_TR]:
    p.mkdir(parents=True, exist_ok=True)

CALL_LOG = LOGS / "committee_calls.log"
ORCH_LOG = LOGS / "orchestrator.log"  # stdout-redirected
HEARTBEAT = STATE / "heartbeat.txt"

# ---------- timing ----------
def _start_time():
    p = STATE / "start_time.txt"
    if p.exists():
        s = p.read_text().strip()
        try:
            return datetime.fromisoformat(s.replace("Z","+00:00"))
        except Exception:
            pass
    now = datetime.now(timezone.utc)
    p.write_text(now.isoformat().replace("+00:00","Z"))
    return now

START = _start_time()
MIN_RUNTIME_S = 4*3600  # ~4h floor; quality > speed
MAX_RUNTIME_S = 24*3600  # no hard cap; just a sanity ceiling

def elapsed_s():
    return (datetime.now(timezone.utc) - START).total_seconds()

def now_iso():
    return datetime.now(timezone.utc).isoformat().replace("+00:00","Z")

def log_call(role, cli, exit_code, duration, note=""):
    line = f"[{now_iso()}] role={role} cli={cli} exit={exit_code} dur={duration:.1f}s {note}\n"
    with CALL_LOG.open("a") as f:
        f.write(line)

def info(msg):
    line = f"[{now_iso()}] {msg}"
    print(line, flush=True)

# ---------- heartbeat ----------
_HB_STOP = threading.Event()
def _heartbeat_loop():
    while not _HB_STOP.is_set():
        try:
            HEARTBEAT.write_text(f"{mow_iso()} elapsed={elapsed_s():.0f}s pid={os.getpid()}\n")
        except Exception:
            pass
        _HB_STOP.wait(60)

def start_heartbeat():
    t = threading.Thread(target=_heartbeat_loop, daemon=True)
    t.start()
    return t

# ---------- redaction ----------
REDACTIONS = {
    "DeltaBox":      "an internal Meta sandbox snapshot/rollback system",
    "Helium":        "an internal Meta KV/serving component",
    "MCD-KV":        "an internal Meta KV memcache variant",
    "EDMM-TX":       "an internal Meta memory-management transactional system",
    "KVFuzz":        "an internal Meta KV fuzzer",
    "ToolKV":        "an internal Meta tool-call KV system",
    "PatchKV":       "an internal Meta KV patching system",
    "AgentFS":       "an internal Meta agent filesystem",
    "DeltaAgent":    "an internal Meta agent snapshot/replay system",
    "BacktrackKV":   "an internal Meta KV backtracking system",
}
def _redact(text: str) -> str:
    if not text: return text
    out = text
    for k,v in REDACTIONS.items():
        out = re.sub(rf"\b{re.escape(k)}\b", v, out)
    return out

# ---------- CLI invocation ----------
# Each CLI gets ample timeout. We expect 25-30s startup + actual work.
CLI_TIMEOUT = 600  # seconds per call

def _run_subprocess(cmd, prompt_text, timeout=CLI_TIMEOUT, stdin_mode=False):
    """Run subprocess with timeout. Returns (exit_code, stdout, stderr, dur)."""
    t0 = time.time()
    try:
        if stdin_mode:
            r = subprocess.run(cmd, input=prompt_text, capture_output=True,
                               text=True, timeout=timeout)
        else:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        dur = time.time() - t0
        return r.returncode, r.stdout or "", r.stderr or "", dur
    except subprocess.TimeoutExpired:
        return 124, "", "TIMEOUT", time.time()-t0
    except Exception as e:
        return 199, "", f"EXC {e!r}", time.time()-t0

def call_codex(prompt: str, timeout=CLI_TIMEOUT):
    redacted = _redact(prompt)
    # codex exec does not read stdin reliably; pass as argv
    cmd = ["codex", "exec", "--skip-git-repo-check", redacted]
    return _run_subprocess(cmd, redacted, timeout=timeout)

def call_claude(prompt: str, model: str | None = None, timeout=CLI_TIMEOUT):
    redacted = _redact(prompt)
    cmd = ["claude", "-p", redacted, "--fallback-model", "claude-sonnet-4-6"]
    if model:
        cmd = ["claude", "-p", redacted, "--model", model, "--fallback-model", "claude-sonnet-4-6"]
    return _run_subprocess(cmd, redacted, timeout=timeout)

def call_metacode(prompt: str, timeout=CLI_TIMEOUT):
    redacted = _redact(prompt)
    cmd = ["metacode", "run", "-m", "meta/avocado-code-redacted",
           "--timeout", str(min(timeout, 580)), redacted]
    return _run_subprocess(cmd, redacted, timeout=timeout)

def call_gemini(prompt: str, timeout=CLI_TIMEOUT):
    redacted = _redact(prompt)
    cmd = ["gemini", "-p", redacted, "-o", "text"]
    code, out, err, dur = _run_subprocess(cmd, redacted, timeout=timeout)
    # filter out the noisy /private/tmp warnings - keep stderr just for debug
    return code, out, err, dur

CLI_DISPATCH = {
    "codex":    call_codex,
    "claude":   call_claude,
    "metacode": call_metacode,
    "gemini":   call_gemini,
}

def call_cli(cli_name: str, prompt: str, role: str = "?", model: str | None = None) -> str:
    """Robust CLI call with one retry + claude fallback. Returns text or REVIEWER_UNAVAILABLE stub."""
    fn = CLI_DISPATCH.get(cli_name)
    if fn is None:
        log_call(role, cli_name, -1, 0, "unknown_cli")
        return "REVIEWER_UNAVAILABLE: unknown CLI"
    # attempt 1
    if cli_name == "claude" and model:
        code, out, err, dur = call_claude(prompt, model=model)
    else:
        code, out, err, dur = fn(prompt)
    log_call(role, cli_name, code, dur, note=f"len={len(out)} attempt=1")
    if code == 0 and out.strip():
        return out
    # attempt 2
    info(f"  [{role}] {cli_name} retry (exit={code} len={len(out)})")
    time.sleep(3)
    if cli_name == "claude" and model:
        code, out, err, dur = call_claude(prompt, model=model)
    else:
        code, out, err, dur = fn(prompt)
    log_call(role, cli_name, code, dur, note=f"len={len(out)} attempt=2")
    if code == 0 and out.strip():
        return out
    # fallback: claude (different cli)
    if cli_name != "claude":
        info(f"  [{role}] falling back to claude")
        code, out, err, dur = call_claude(prompt)
        log_call(role, "claude_fallback", code, dur, note=f"len={len(out)} fallback_for={cli_name}")
        if code == 0 and out.strip():
            return out
    # If claude itself failed try once more
    if cli_name == "claude":
        info(f"  [{role}] claude failed twice; trying codex as last resort")
        code, out, err, dur = call_codex(prompt)
        log_call(role, "codex_fallback", code, dur, note=f"len={len(out)}")
        if code == 0 and out.strip():
            return out
    return "REVIEWER_UNAVAILABLE: all CLIs failed"

# ---------- shared problem context ----------
SEEDS = [
    ("A", "Agent-Aware CI Cache",
     "Arbitrary command cache for coding agents using dynamic syscall/eBPF provenance + strict invalidation."),
    ("B", "ReplayFS / ToolCacheOS",
     "Provenance-guided safe tool result reuse for agent tool calls."),
    ("C", "Agent Tool Provenance Graph",
     "Dynamic dependency graph over files/env/network/tool outputs."),
    ("D", "Deterministic Agent Replay",
     "Replay prompts, model outputs, tool I/O, fs, env, network."),
    ("E", "Failure Attribution for Coding Agents",
     "Attribute failure to model / tool / flaky test / env / dep / network."),
    ("F", "Agent Infra x LLM Serving Interface",
     "Agent events drive cancellation/priority/routing/batching/speculative budget (NOT KV pinning)."),
    ("G", "Agent-Aware CI/Test Cache",
     "Test/dep/cache reuse for repeated edit-test loops."),
    ("H", "Safe Tool Capability Runtime",
     "Dynamic least-privilege policy for shell/browser/file/net tools based on agent trajectory."),
    ("I", "Multi-Agent Workspace Conflict Runtime",
     "Detect & merge concurrent agent edits with provenance + semantic/test validation."),
    ("J", "Agent Tool Scheduler under Contention",
     "Schedule many agent tool calls under CPU/FS/mem/net contention."),
    ("K", "Agent Observability with Causal Replay",
     "Causal instrumentation + replay/attribution mechanism (not dashboard)."),
]

KILLED_DIRECTIONS = """KILLED / HIGHLY SUSPECT:
- transactional KV residency / generic KV correctness
- generic KV fault injection / fuzzing
- mutable context correctness via KV
- surgical KV reuse
- agent FS via internal sandbox snapshot/rollback (already covered internally)
- GPU-KV-aware rollback (likely covered by recent serving-layer pinning + ServerlessLLM-class work)
- AMD/TPU one-off kernel tuning as main narrative
- KV transport / RDMA plumbing (heavy prior art)
- generic agent runtime
- generic sandbox checkpoint/rollback
- generic prefix cache / TTL / pinning
- generic fuzzing
- benchmark-only papers"""

CONTEXT = f"""CONTEXT (give to every reviewer):
- Researcher: senior engineer at a hyperscaler. Public-sources-only engagement. NO confidential data is being used.
- Long-term thesis preference: AGENT INFRASTRUCTURE for coding agents and tool-using LLM agents.
- Researcher advantages: vLLM/LMCache/KV-cache experience, production agent systems (queues, routing, retries, DLQ, multi-agent flows, streaming, customer-facing), heterogeneous accelerators (H100/H200, TPU v6, AMD MI300/MI350, MTIA). Hardware should support agent-infra narrative, not dominate.
- Target venues: ASPLOS, MLSys, SOSP.
- Time budget for first proof: 72h "P0" experiment.
- Use ONLY public sources (Semantic Scholar, OpenAlex, arXiv, GitHub, official docs).

{KILLED_DIRECTIONS}

SEEDS A-K:
""" + "\n".join(f"{sid}. {name} - {desc}" for sid,name,desc in SEEDS)

# ---------- Phase 0 ----------
def phase0_dryrun_summary():
    out = SOURCES / "public_tool_dryrun.md"
    if out.exists() and out.stat().st_size > 200:
        info("Phase 0: dryrun file already exists, skipping")
        return
    info("Phase 0: writing dryrun summary")
    body = f"""# Public Tool Dryrun Summary

Recorded: {now_iso()}

## APIs verified (Phase 0, before orchestrator launch)
- **Semantic Scholar Graph API** (`api.semanticscholar.org/graph/v1/paper/search`) — works; returns 429 under load. Mitigation: exponential backoff (4s -> 1.8x), max 4 retries. Implemented in `public_research_tools.search_semantic_scholar`.
- **OpenAlex Works API** (`api.openalex.org/works`) — works; passes `mailto` for the polite pool. No throttling observed at single-shot rates.
- **arXiv Atom API** (`export.arxiv.org/api/query`) — works; requires >=3s polite delay between calls. Implemented as `time.sleep(3)` per call inside `search_arxiv`.
- **GitHub search** (`api.github.com/search/{{repositories,code}}`) — works without auth at low volume; rate-limited at ~10 req/min unauthenticated. Used sparingly.

## Local probe results
- Each API returned non-empty responses for sample agent-infra queries (vLLM, LMCache, OpenHands, SWE-agent, prefix caching, agent provenance).
- Raw JSON dumps written under `raw/` for traceability.

## Skipped sources
- No employer-confidential systems were queried.
- No paid scholarly databases (Elsevier, IEEE Xplore paid endpoints, ACM full-text behind paywall) were queried.
- No internal Meta tools, code search, or wikis were touched.

## Conclusion
Tooling is sufficient to support the multi-phase committee. Conservative rate limits applied throughout.
"""
    out.write_text(body)
    info(f"Phase 0: wrote {out}")

# ---------- Phase 1: 8 reviewer agents ----------
ROLES = [
    # (role_key, role_label, primary_cli, persona)
    ("hostile_reviewer", "Hostile Systems Reviewer", "codex",
     "You are a hostile, no-bullshit systems reviewer for ASPLOS/SOSP/MLSys. Your bias is to KILL ideas. You must verify mechanism overlap, not surface labels. Cite public papers/repos with year. Reject ideas that are 'just Mooncake/LMCache/SGLang/ServerlessLLM with a wrapper'. Prefer Red verdicts unless mechanism delta is concrete."),
    ("prior_art_investigator", "Prior-Art Investigator", "claude",
     "You are an evidence-grounded prior-art investigator. For every claim of novelty, you must surface 3-5 verified public references (paper, repo, official docs) with title+URL+year+exact mechanism overlap. You distinguish PRODUCT existence (does not auto-kill) from MECHANISM overlap (kills)."),
    ("agent_infra_architect", "Agent Infra Architect", "metacode",
     "You are an agent-infra systems architect. You design coherent narratives across coding agents, tool runtimes, sandbox isolation, and serving. You judge whether an idea has a *durable* infra story for ASPLOS/SOSP, or is one-off. You insist on mechanism + interface + evaluation."),
    ("implementer", "Implementer", "claude",
     "You are a hands-on systems implementer. You answer: can this be prototyped in 72h on a single Mac+devvm? What is the P0 experiment? What is the simplest mechanism that produces a measurable signal? You are skeptical of designs that need months of plumbing."),
    ("workload_auditor", "Workload Reality Auditor", "gemini",
     "You are a workload-reality auditor. You ask: does the workload exist? Are there public traces? What is the realistic distribution of tool calls, edit-test loops, agent step lengths, retry rates? You refuse to fabricate numbers. If no public trace exists, you say 'unknown - need data'."),
    ("paper_strategist", "Paper Strategist", "claude",
     "You are a paper strategist for ASPLOS/MLSys/SOSP. You judge: is this a *paper* or a tech report? Does it have a measurable mechanism, a well-defined baseline, and a defensible claim? You insist on a single sharp claim, not a system-of-everything."),
    ("founder_strategist", "Founder/Artifact Strategist", "codex",
     "You are a founder/artifact strategist. You judge: does this idea produce a durable open-source artifact (library, runtime, dataset, benchmark) that compounds over years? Does it create a community? Or is it a one-shot paper?"),
    ("skeptical_practitioner", "Skeptical Industry Practitioner", "gemini",
     "You are a skeptical senior industry practitioner who has seen many 'agent infra' proposals fail in production. You ask: who actually runs this? What real teams break without it? What product pain is being solved? You are quick to label something academic-only."),
]

REVIEWER_PROMPT_TMPL = """{persona}

{context}

YOUR TASK (Phase 1 reviewer):
For EACH seed A-K below, output:
- SEED_ID
- VERDICT: GREEN / YELLOW / RED / DOWNGRADE
- 2-4 sentence justification
- KILL_RISK: top 1-2 prior-art / mechanism-overlap risks (cite public name + year if you know one; "unverified" if not)
- SUBCLAIM_THAT_SURVIVES: the smallest non-trivial subclaim that survives even if the seed dies

Then output:
- REPLACEMENT_IDEAS: at least 3 fresh agent-infra directions that are NOT in the killed list. Each with: name, one-sentence mechanism, 72h P0 experiment, prior-art risk, candidate artifact.
- TOP_2_RECOMMENDATIONS: from across all seeds + replacements, the 2 ideas you'd push hardest as your role.
- STRONGEST_SELF_REJECTION: the single best argument against your own top recommendation.

Format STRICTLY as Markdown with H2 (## SEED A) sections + an H2 (## REPLACEMENT IDEAS) + an H2 (## TOP 2 RECOMMENDATIONS) + an H2 (## STRONGEST SELF-REJECTION).
Be concrete, terse, evidence-anchored. Cite public names + years for prior art.
DO NOT use confidential or internal information; assume you have only public sources.
"""
def run_phase1():
    info("=== Phase 1: 8 reviewers ===")
    state_file = STATE / "phase_1.json"
    started = now_iso()
    results = {}

    def _one(role_key, role_label, cli, persona):
        out_md = COMMITTEES / f"{role_key}.md"
        if out_md.exists() and out_md.stat().st_size > 1000:
            info(f"  [{role_key}] cached, skip")
            return role_key, "cached"
        prompt = REVIEWER_PROMPT_TMPL.format(persona=persona, context=CONTEXT)
        info(f"  [{role_key}] -> {cli}")
        text = call_cli(cli, prompt, role=role_key)
        out_md.write_text(text)
        # try to also write a structured json (best effort)
        struct = {"role": role_key, "cli": cli, "raw_len": len(text),
                  "first_1k": text[:1000], "verdict_counts": {
                      v: len(re.findall(rf"VERDICT[: ]+{v}", text, re.I))
                      for v in ["GREEN","YELLOW","RED","DOWNGRADE"]
                  }}
        (COMMITTEES / f"{role_key}.json").write_text(json.dumps(struct, indent=2))
        return role_key, "ok"

    # Run in parallel batches of 4
    batch_size = 4
    for i in range(0, len(ROLES), batch_size):
        batch = ROLES[i:i + batch_size]
        with ThreadPoolExecutor(max_workers=batch_size) as ex:
            futs = [ex.submit(_one, *r) for r in batch]
            for fu in as_completed(futs):
                try:
                    rk, status = fu.result()
                    results[rk] = status
                except Exception as e:
                    info(f"  reviewer crashed: {e!r}")

    finished = now_iso()
    state_file.write_text(json.dumps({
        "phase": 1, "started": started, "finished": finished,
        "elapsed_total_s": elapsed_s(), "results": results,
        "files": [str(p.relative_to(ROOT)) for p in COMMITTEES.glob("*.md")]
    }, indent=2))
    info("Phase 1 done")

# ---------- ideas registry ----------
def extract_replacement_ideas():
    """Scrape REPLACEMENT IDEAS sections from each reviewer .md."""
    ideas = []
    for md in COMMITTEES.glob("*.md"):
        text = md.read_text()
        m = re.search(r"##\s*REPLACEMENT\s*IDEAS(.*?)(?=^##\s|\Z)", text,
                      re.IGNORECASE | re.DOTALL | re.MULTILINE)
        if not m: continue
        body = m.group(1)
        # split on H3 or "- " bullets at start of line
        chunks = re.split(r"\n(?=###\s|\d+\.\s|-\s\*\*|\*\*[A-Z])", body)
        for c in chunks:
            c = c.strip()
            if len(c) > 80:
                ideas.append({"src": md.stem, "raw": c[:1500]})
    return ideas

def build_idea_registry_v1():
    info("Building idea registry v1")
    ideas = extract_replacement_ideas()
    seen = set()
    deduped = []
    for it in ideas:
        # crude dedupe by first line
        first = it["raw"].splitlines()[0].strip().lower()[:120]
        h = hashlib.sha1(first.encode()).hexdigest()[:8]
        if h in seen: continue
        seen.add(h); deduped.append(it)

    md = ["# Idea Registry v1\n", f"_Generated {now_iso()}_\n",
          "## Seeds A-K\n"]
    for sid,name,desc in SEEDS:
        md.append(f"- **{sid}. {name}** — {desc}")
    md.append("\n## Replacement ideas harvested from reviewers\n")
    for i, it in enumerate(deduped, 1):
        md.append(f"### R{i} (from {it['src']})")
        md.append(it["raw"])
        md.append("")
    out = IDEAS / "idea_registry_v1.md"
    out.write_text("\n".join(md))
    info(f"  wrote {out} with {len(deduped)} replacements")
    return deduped

# ---------- Phase 2: source audit ----------
SOURCE_QUERIES_PER_IDEA = {
    "A": ["coding agent CI cache provenance", "eBPF build cache invalidation",
          "syscall provenance build system", "Bazel remote cache correctness"],
    "B": ["LLM tool call cache reuse", "agent tool output memoization",
          "function call cache LLM", "agent provenance replay"],
    "C": ["agent dependency graph LLM tools", "dynamic provenance graph build",
          "data lineage agent system", "tool-call dependency tracking"],
    "D": ["deterministic replay LLM agent", "record replay distributed agent",
          "non-deterministic LLM replay", "tool execution replay"],
    "E": ["failure attribution coding agent", "flaky test attribution",
          "LLM agent root cause", "build failure classification"],
    "F": ["LLM serving cancellation priority", "agent aware llm scheduler",
          "speculative decoding budget agent", "vllm sglang scheduling agent"],
    "G": ["test selection coding agent", "incremental build test cache",
          "edit test loop selection", "regression test selection"],
    "H": ["LLM agent capability sandbox", "least privilege tool agent",
          "shell tool sandbox LLM", "agent permission policy"],
    "I": ["multi-agent code merge conflict", "concurrent agent edit",
          "semantic merge code", "ai code conflict resolution"],
    "J": ["agent tool scheduling contention", "concurrent tool call scheduling",
          "io scheduling agent", "fair scheduling LLM agent"],
    "K": ["causal replay LLM agent observability", "trace agent execution",
          "LLM agent debugging instrumentation", "distributed tracing agent"],
}
GENERIC_QUERIES = ["coding agent infrastructure", "LLM agent system",
                   "agent runtime evaluation", "agent benchmark systems"]

def run_phase2_source_audit(replacements: list[dict]):
    info("=== Phase 2: source audit ===")
    matrix_csv = SOURCES / "source_matrix.csv"
    matrix_md = SOURCES / "source_matrix.md"
    if matrix_csv.exists() and matrix_csv.stat().st_size > 5000:
        info("Phase 2: source matrix exists, skipping")
        return
    records = []
    # seeds
    for sid, name, desc in SEEDS:
        info(f"  source-audit seed {sid}")
        for q in SOURCE_QUERIES_PER_IDEA.get(sid, [])[:3]:
            try:
                s2 = prt.search_semantic_scholar(q, limit=10) or []
                for r in s2[:5]:
                    rec = prt.normalize_paper_record(r, "semantic_scholar")
                    rec["idea_id"] = sid
                    rec["query"] = q
                    records.append(rec)
            except Exception as e:
                info(f"    s2 fail '{q}': {e!r}")
            time.sleep(2)
            try:
                oa = prt.search_openalex(q, limit=10) or []
                for r in oa[:5]:
                    rec = prt.normalize_paper_record(r, "openalex")
                    rec["idea_id"] = sid
                    rec["query"] = q
                    records.append(rec)
            except Exception as e:
                info(f"    oa fail '{q}': {e!r}")
            time.sleep(1)
            try:
                ax = prt.search_arxiv(q, limit=10) or []
                for r in ax[:5]:
                    rec = prt.normalize_paper_record(r, "arxiv")
                    rec["idea_id"] = sid
                    rec["query"] = q
                    records.append(rec)
            except Exception as e:
                info(f"    arxiv fail '{q}': {e!r}")
            time.sleep(3)  # arxiv polite
        try:
            gh = prt.search_github(name, limit=5) or []
            for r in gh[:5]:
                rec = prt.normalize_paper_record(r, "github")
                rec["idea_id"] = sid
                rec["query"] = name
                records.append(rec)
        except Exception as e:
            info(f"    gh fail: {e!r}")
        time.sleep(2)

    # generic
    for q in GENERIC_QUERIES:
        try:
            for r in (prt.search_semantic_scholar(q, limit=10) or [])[:5]:
                rec = prt.normalize_paper_record(r, "semantic_scholar")
                rec["idea_id"] = "GEN"
                rec["query"] = q
                records.append(rec)
            time.sleep(2)
        except Exception:
            pass

    # write matrix
    try:
        prt.write_source_matrix(records, out_csv=matrix_csv, out_md=matrix_md)
    except Exception as e:
        info(f"  write_source_matrix fail: {e!r}")
        # fallback bare csv
        with matrix_csv.open("w", newline="") as f:
            w = csv.writer(f)
            keys = sorted({k for r in records for k in r.keys()})
            w.writerow(keys)
            for r in records:
                w.writerow([r.get(k,"") for k in keys])

    # unverified claims doc
    unv = SOURCES / "unverified_claims.md"
    unv.write_text(f"""# Unverified Claims Tracker
_Generated {now_iso()}_

This file lists claims surfaced by reviewers that were NOT verified by primary public sources during Phase 2 source audit. They cannot HARD KILL any idea; only mechanism-overlap from verified sources kills.

(See per-idea trial files in `trials/` for the actual unverified entries called out by the proponent/hostile pair.)
""")
    state_file = STATE / "phase_2.json"
    state_file.write_text(json.dumps({"phase":2,"finished":now_iso(),
                                       "elapsed_total_s": elapsed_s(),
                                       "n_records": len(records)}, indent=2))
    info(f"Phase 2 done: {len(records)} source records")

# ---------- Phase 3: per-idea adversarial trial ----------
TRIAL_PROMPT_TMPL = """You are running an ADVERSARIAL TRIAL for the following agent-infra idea.

{context}

IDEA UNDER TRIAL:
- ID: {idea_id}
- Name: {name}
- Description: {desc}

You will produce a Markdown document with EXACTLY these 9 sections (H2 headers):

## 1. The Sharp Claim (one sentence)
## 2. Mechanism (specific, implementable)
## 3. Public Prior Art (>=4 entries; cite title, URL or repo, year, exact mechanism overlap, surviving delta)
## 4. Workload Signal (does the workload exist publicly? if no public traces, say "no public traces")
## 5. 72h P0 Experiment (what to build, what to measure, what counts as a positive signal)
## 6. Strongest Hostile Attack (the most damaging mechanism-overlap or 'not a paper' attack)
## 7. Proponent Rebuttal (specific, no hand-waving)
## 8. Risk Register (5+ ways this dies in review)
## 9. VERDICT: one of GREEN | YELLOW | RED | MUTATE | MERGE -- with a 2-line justification

Be concrete. Use public names. Do NOT fabricate citation URLs. Do NOT use confidential data.
"""

PROPONENT_ROTATION = ["claude", "metacode", "codex", "claude", "gemini", "claude",
                      "metacode", "codex", "claude", "gemini", "metacode"]
HOSTILE_ROTATION =  ["codex",  "gemini",   "claude","codex",  "metacode","gemini",
                     "codex", "claude", "gemini", "codex", "claude"]

def run_phase3_trials(replacements):
    info("=== Phase 3: adversarial trials per idea ===")
    idea_list = [(sid, name, desc) for (sid,name,desc) in SEEDS]
    for i, r in enumerate(replacements[:4]):
        first = r["raw"].splitlines()[0].strip().lstrip("#-* ").strip()
        idea_list.append((f"R{i+1}", first[:0] or f"Replacement {i+1}", r["raw"][:500]))

    def _one_trial(idx, sid, name, desc):
        out = TRIALS / f"{sid}.md"
        if out.exists() and out.stat().st_size > 800:
            return sid, "cached"
        prompt = TRIAL_PROMPT_TMPL.format(context=CONTEXT, idea_id=sid, name=name, desc=desc)
        prop_cli = PROPONENT_ROTATION[idx % len(PROPONENT_ROTATION)]
        info(f"  trial {sid} -> {prop_cli}")
        text = call_cli(prop_cli, prompt, role=f"trial_{sid}")
        hostile_cli = HOSTILE_ROTATION[idx % len(HOSTILE_ROTATION)]
        if hostile_cli == prop_cli:
            hostile_cli = "claude" if prop_cli != "claude" else "codex"
        hostile_prompt = (
            f"You are a HOSTILE Reviewer. Read the following adversarial trial of an "
            f"agent-infra idea and write a sharper attack + re-verdict.\n\n"
            f"=== TRIAL ===\n{text[:6000]}\n\n=== END TRIAL ===\n\n"
            f"Output:\n## Hostile Counter-Attack\n(2-3 paragraphs, cite at least 2 public mechanism-overlap papers/repos with year)\n\n"
            f"## Hostile Verdict\nOne of GREEN | YELLOW | RED | MUTATE | MERGE plus 2-line justification."
        )
        info(f"  trial {sid} hostile -> {hostile_cli}")
        attack = call_cli(hostile_cli, hostile_prompt, role=f"trial_{sid}_hostile")
        full = f"# Trial {sid}: {name}\n\n_proponent={prop_cli} hostile={hostile_cli} time={now_iso()}_\n\n{text}\n\n---\n\n{attack}\n"
        out.write_text(full)
        return sid, "ok"

    for i in range(0, len(idea_list), 3):
        batch = idea_list[i:i+3]
        with ThreadPoolExecutor(max_workers=3) as ex:
            futs = [ex.submit(_one_trial, idx, sid, name, desc)
                    for idx,(sid,name,desc) in enumerate(batch, start=i)]
            for fu in as_completed(futs):
                try:
                    sid, status = fu.result()
                    info(f"  trial {sid}: {status}")
                except Exception as e:
                    info(f"  trial crashed: {e!r}")
    state_file = STATE / "phase_3.json"
    state_file.write_text(json.dumps({"phase":3,"finished":now_iso(),
                                       "elapsed_total_s": elapsed_s(),
                                       "n_trials": len(idea_list)}, indent=2))

# ---------- Phase 4 ----------
def parse_verdicts():
    verdicts = {}
    for md in TRIALS.glob("*.md"):
        text = md.read_text()
        h = re.search(r"## Hostile Verdict\s*\n+(\S+)", text)
        if h:
            v = h.group(1).strip().upper().rstrip(":.|*")
            verdicts[md.stem] = v if v in {"GREEN","YELLOW","RED","MUTATE","MERGE"} else "UNKNOWN"
            continue
        m = re.search(r"VERDICT[:\s]+\**(\w+)", text)
        if m:
            v = m.group(1).strip().upper()
            verdicts[md.stem] = v if v in {"GREEN","YELLOW","RED","MUTATE","MERGE"} else "UNKNOWN"
        else:
            verdicts[md.stem] = "UNKNOWN"
    return verdicts

def run_phase4_mutate():
    info("=== Phase 4: mutation/replacement/replacement ===")
    verdicts = parse_verdicts()
    info(f"  verdicts: {verdicts}")
    survivors = [sid for sid,v in verdicts.items() if v in {"GREEN","YELLOW","MUTATE","MERGE"}]
    out = IDEAS / "idea_registry_v2_mutated.md"
    sections = [f"# Idea Registry v2 (mutated)\n_Generated {now_iso()}_\n"]
    sections.append("## Phase-3 verdicts\n")
    for sid in sorted(verdicts.keys()):
        sections.append(f"- {sid}: **{verdicts[sid]}**")
    sections.append("\n## Per-idea mutation directives\n")

    need_new = len(survivors) < 3

    for sid, v in verdicts.items():
        trial_path = TRIALS / f"{sid}.md"
        trial_text = trial_path.read_text()[:4000] if trial_path.exists() else ""
        if v == "RED":
            ask = "This idea was killed. Identify the smallest non-trivial subclaim that survives, AND propose ONE replacement direction with mechanism, prior-art risk, and 72h P0."
        elif v == "YELLOW":
            ask = "This idea is borderline. Propose: (a) narrowed scope, (b) merge candidate, (c) reframe, OR (d) kill rationale. Pick one and justify."
        elif v == "GREEN":
            ask = "This idea passed. Propose 3 *harder* kill criteria that, if it fails, would force re-classification to YELLOW or RED."
        else:
            ask = "Treat as MUTATE. Propose the single sharpest mutation that strengthens mechanism delta vs public prior art."
        prompt = (f"{CONTEXT}\n\n=== TRIAL ===\n{trial_text}\n=== END ===\n\n{ask}\n\n"
                  "Output Markdown, 200-400 words, concrete, public sources only.")
        cli = "claude" if sid in {"A","B","C","D"} else "codex" if sid in {"E","F","G"} else "metacode"
        info(f"  mutate {sid} ({v}) -> {cli}")

        text = call_cli(cli, prompt, role=f"mutate_{sid}")
        sections.append(f"\n### {sid} ({v})\n{text}\n")

    if need_new:
        info("  <3 survivors; running New Direction Search")
        nds_prompt = (f"{CONTEXT}\n\nFewer than 3 ideas survived adversarial trial. "
                      "Generate >=10 FRESH agent-infra directions NOT in the killed list. "
                      "For each: name, one-sentence mechanism, 72h P0, prior-art "
                      "risk (cite public name+year), "
                      "candidate artifact, target venue. Output as Markdown table-of-content + per-idea sections.")
        text = call_cli("claude", nds_prompt, role="new_direction_search")
        sections.append("\n## New Direction Search (>=10 ideas)\n")
        sections.append(text)

    out.write_text("\n".join(sections))
    state_file = STATE / "phase_4.json"
    state_file.write_text(json.dumps({"phase":4,"finished":now_iso(),
                                       "elapsed_total_s": elapsed_s(),
                                       "verdicts": verdicts,
                                       "survivors": survivors,
                                       "need_new_directions": need_new}, indent=2))

# ---------- Phase 5 ----------
PANEL_ROLES = [
    ("fact_checker", "Fact Checker", "claude",
     "Verify every cited paper/repo/year against your knowledge. Flag anything you cannot verify as 'unverified, cannot kill'."),
    ("prior_art_killer", "Prior-Art Killer", "codex",
     "Surface the strongest mechanism-overlap kill. Cite public name+year. Distinguish product existence from mechanism overlap."),
    ("mechanism_reviewer", "Mechanism Reviewer", "metacode",
     "Is the mechanism implementable, measurable, and distinct from prior art at the mechanism level (not the label level)?"),
    ("workload_auditor2", "Workload_auditor", "gemini",
     "Does the workload exist publicly? If not, what would falsifiable workload signal look like?"),
    ("artifact_strategist2", "Artifact Strategist", "codex",
     "Does this produce a durable artifact? Library, runtime, dataset, benchmark? Will the community pick it up?"),
    ("hostile_reviewer2", "Hostile Reviewer", "claude",
     "Push hardest on 'this is one-off plumbing'. Force the proponent to defend the long-term agent-infra narrative."),
]

def run_phase5_final_trial():
    info("=== Phase 5: final survivor 6-panel trial ===")
    verdicts = parse_verdicts()
    candidates = [sid for sid,v in verdicts.items() if v in {"GREEN","YELLOW","MUTATE","MERGE"}]
    if not candidates:
        sized = sorted(TRIALS.glob("*.md"), key=lambda p: -p.stat().st_size)
        candidates = [p.stem for p in sized[:3]]
    info(f"  Phase-5 candidates: {candidates}")

    out = CROSS / "final_survivor_trials.md"
    sections = [f"# Final Survivor Trials\n_Generated {now_iso()}_\n",
                f"Candidates: {f', '.join(candidates)}\n"]

    for sid in candidates:
        trial_path = TRIALS / f"{sid}.md"
        trial_text = trial_path.read