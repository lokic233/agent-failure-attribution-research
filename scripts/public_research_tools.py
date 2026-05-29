#!/usr/bin/env python3
"""
public_research_tools.py
Public research tooling for the agent-infra premium engagement.

All sources are public. No paid APIs. Conservative rate limiting on Semantic Scholar.
"""
from __future__ import annotations
import os, json, time, csv, hashlib, urllib.parse
from pathlib import Path
from typing import Any
import requests
import feedparser

ROOT = Path(__file__).resolve().parent.parent  # repo dir
RAW = ROOT / "raw"
SOURCES = ROOT / "sources"
LOGS = ROOT / "logs"
RAW.mkdir(parents=True, exist_ok=True)
SOURCES.mkdir(parents=True, exist_ok=True)
LOGS.mkdir(parents=True, exist_ok=True)

UA = "agent-infra-research/0.1 (public_research_tools)"
DEFAULT_TIMEOUT = 60

def _log(line: str):
    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with (LOGS / "public_tools.log").open("a") as f:
        f.write(f"[{ts}] {line}\n")

def _save_raw(name: str, payload: Any):
    h = hashlib.sha1(name.encode()).hexdigest()[:10]
    p = RAW / f"{name}__{h}.json"
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    return p

def search_semantic_scholar(query: str, limit: int = 20, retries: int = 4):
    """S2 graph API. Conservative backoff on 429."""
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    fields = "title,year,authors,venue,externalIds,abstract,referenceCount,citationCount,url,openAccessPdf"
    params = {"query": query, "limit": min(limit, 100), "fields": fields}
    backoff = 4.0
    for attempt in range(retries):
        try:
            r = requests.get(url, params=params, headers={"User-Agent": UA}, timeout=DEFAULT_TIMEOUT)
            if r.status_code == 200:
                data = r.json()
                _save_raw(f"s2__{query[:60].replace(' ','_')}", {"query": query, "data": data})
                _log(f"S2 OK '{query}' n={len(data.get('data',[]))}")
                return data.get("data", [])
            elif r.status_code in (429, 503):
                _log(f"S2 {r.status_code} '{query}' attempt={attempt} sleep={backoff}")
                time.sleep(backoff)
                backoff *= 1.8
                continue
            else:
                _log(f"S2 ERR {r.status_code} '{query}' body={r.text[:200]}")
                return []
        except Exception as e:
            _log(f"S2 EXC '{query}' {e!r}")
            time.sleep(backoff); backoff *= 1.6
    _log(f"S2 GIVEUP '{query}'")
    return []

def search_openalex(query: str, limit: int = 20):
    url = "https://api.openalex.org/works"
    params = {"search": query, "per-page": min(limit, 50), "mailto": "research+navi@example.com"}
    try:
        r = requests.get(url, params=params, headers={"User-Agent": UA}, timeout=DEFAULT_TIMEOUT)
        if r.status_code != 200:
            _log(f"OA ERR {r.status_code} '{query}'")
            return []
        data = r.json()
        _save_raw(f"openalex__{query[:60].replace(' ','_')}", {"query": query, "data": data})
        _log(f"OA OK '{query}' n={len(data.get('results',[]))}")
        return data.get("results", [])
    except Exception as e:
        _log(f"OA EXC '{query}' {e!r}")
        return []

def search_arxiv(query: str, limit: int = 20):
    base = "http://export.arxiv.org/api/query"
    q = f"search_query=all:{urllib.parse.quote(query)}&start=0&max_results={limit}&sortBy=submittedDate&sortOrder=descending"
    url = f"{base}?{q}"
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=DEFAULT_TIMEOUT)
        if r.status_code != 200:
            _log(f"AR ERR {r.status_code} '{query}'")
            return []
        feed = feedparser.parse(r.text)
        out = []
        for e in feed.entries:
            out.append({
                "title": e.get("title","").strip().replace("\n"," "),
                "summary": e.get("summary","").strip().replace("\n"," ")[:1200],
                "authors": [a.get("name","") for a in e.get("authors",[])],
                "published": e.get("published",""),
                "id": e.get("id",""),
                "link": e.get("link",""),
                "primary_category": (e.get("arxiv_primary_category") or {}).get("term","") if hasattr(e,"arxiv_primary_category") else "",
            })
        _save_raw(f"arxiv__{query[:60].replace(' ','_')}", {"query": query, "data": out})
        _log(f"AR OK '{query}' n={len(out)}")
        return out
    except Exception as e:
        _log(f"AR EXC '{query}' {e!r}")
        return []

def search_github(query: str, limit: int = 10, kind: str = "repositories"):
    """kind in {repositories, code, issues}"""
    url = f"https://api.github.com/search/{kind}"
    params = {"q": query, "per_page": limit}
    headers = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    try:
        r = requests.get(url, params=params, headers=headers, timeout=DEFAULT_TIMEOUT)
        if r.status_code != 200:
            _log(f"GH ERR {r.status_code} '{query}' kind={kind}")
            return []
        data = r.json()
        _save_raw(f"gh_{kind}__{query[:60].replace(' ','_')}", {"query": query, "data": data})
        items = data.get("items", [])
        _log(f"GH OK '{query}' kind={kind} n={len(items)}")
        return items
    except Exception as e:
        _log(f"GH EXC '{query}' {e!r}")
        return []

def fetch_url(url: str, timeout: int = 20):
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=timeout)
        return {"status": r.status_code, "text": r.text[:200000], "url": url}
    except Exception as e:
        _log(f"FETCH EXC {url} {e!r}")
        return {"status": -1, "error": str(e), "url": url}

def normalize_paper_record(rec: dict, source: str) -> dict:
    """Best-effort normalization across S2/OpenAlex/arXiv records."""
    title = rec.get("title") or rec.get("display_name") or ""
    if isinstance(title, dict):
        title = title.get("value","")
    year = rec.get("year")
    if year is None:
        ymd = rec.get("publication_date") or rec.get("published") or ""
        if ymd[:4].isdigit():
            year = int(ymd[:4])
    venue = rec.get("venue") or (rec.get("host_venue") or {}).get("display_name") or rec.get("primary_category","")
    authors = []
    if "authors" in rec and isinstance(rec["authors"], list):
        for a in rec["authors"]:
            if isinstance(a, dict):
                authors.append(a.get("name") or a.get("author",{}).get("display_name",""))
            else:
                authors.append(str(a))
    if not authors and "authorships" in rec:
        for au in rec["authorships"]:
            authors.append(au.get("author",{}).get("display_name",""))
    url = rec.get("url") or rec.get("link") or rec.get("id") or ""
    abstract = rec.get("abstract") or rec.get("summary") or ""
    if isinstance(abstract, dict):
        abstract = abstract.get("text","")
    return {
        "source": source,
        "title": title.strip()[:500],
        "year": year,
        "venue": venue,
        "authors": authors[:10],
        "url": url,
        "abstract": (abstract or "").replace("\n"," ")[:1500],
    }

def write_source_matrix(records: list[dict], out_csv: Path = None, out_md: Path = None):
    out_csv = out_csv or (SOURCES / "source_matrix.csv")
    out_md = out_md or (SOURCES / "source_matrix.md")
    cols = ["title","url","source_type","year","mechanism","exact_overlap","surviving_delta",
            "verified","primary_source","confidence","candidate_threatened","collision_score"]
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in records:
            w.writerow({c: r.get(c,"") for c in cols})
    with out_md.open("w") as f:
        f.write("# Source matrix\n\n")
        f.write("| " + " | ".join(cols) + " |\n")
        f.write("|" + "|".join(["---"]*len(cols)) + "|\n")
        for r in records:
            row = [str(r.get(c,"")).replace("|","\\|").replace("\n"," ")[:200] for c in cols]
            f.write("| " + " | ".join(row) + " |\n")

if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) or "agent runtime provenance tool execution"
    print("S2:", len(search_semantic_scholar(q, 5)))
    print("OA:", len(search_openalex(q, 5)))
    print("AR:", len(search_arxiv(q, 5)))
    print("GH:", len(search_github(q, 3)))
