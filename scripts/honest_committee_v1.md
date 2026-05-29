# Honest Committee v1 — Design Doc

## Purpose
Validate (or kill) the 5 reframed YELLOW→GREEN candidates with a stricter verifier
that doesn't repeat the v1 mistakes (loose regex, single-model verdict).

## Inputs (per idea)
- `idea_id`: e.g. REFRAMED_1
- `idea_text`: the full reframed proposal
- `must_clear_prior_art`: hand-curated list of {name, year, arxiv_id_or_url, claim_to_distinguish_from}
- `mechanism_keywords`: what to GitHub-Code-Search for
- `target_venue`: OSDI/SOSP/ASPLOS/etc.

## Per-idea pipeline (sequential)
1. **Prior-art lookup**: for each entry in `must_clear_prior_art`, fetch full ar5iv
   text via `arxiv-reader`, extract abstract + introduction + related-work section.
2. **Mechanism overlap test**: run GitHub Code Search for each keyword, capture top-10
   repo names + README excerpts. Filter out anything older than 2023.
3. **3-reviewer adversarial pass** (parallel CLI calls):
   - codex (gpt-5.5): hostile prior-art killer
   - claude: mechanism-vs-substrate critic
   - gemini: workload reality / measurement-feasibility critic
   Each reviewer gets: idea text + full prior-art reads + GitHub findings.
   Each must output structured JSON: `{verdict, fatal_overlaps, partial_overlaps,
   surviving_delta, would_change_with}`.
4. **Verdict combination rule** (strict):
   - GREEN iff all 3 say SURVIVE/GREEN with cited specific deltas
   - YELLOW iff 2+ say SURVIVE/GREEN OR all 3 say YELLOW
   - RED iff any 2 say KILL with verified-overlap citations
   - UNCLEAR iff no 2 reviewers agree on any verdict
5. **Per-idea output**: `committees_v2/<idea_id>/{verdict.json, codex.md, claude.md,
   gemini.md, prior_art_reads.md, github_findings.md, combined_verdict.md}`

## What this fixes vs Phase 9/10
| Phase 9/10 flaw | v2 fix |
|---|---|
| Regex extracted "Google, 2015" as a citation | Hand-curated seeds, no regex |
| Bad citations spammed S2 with garbage queries | No Phase-9-style citation verify; we *start* with verified seeds |
| 1 reviewer per round, sequential | 3 reviewers, all required to agree |
| Verdict could flip round-to-round on noise | One pass per idea, but with full reads + GH evidence |
| Only paper search | Add GitHub Code Search for mechanism overlap |
| Hostile reviewer might miss obvious recent prior art | Recency sweep is part of the pre-prepared seed list |

## Cost estimate
- 5 ideas × (3 reviewers × ~3 min/review + ~5 min prior-art reads + 30s GitHub) = ~70 min total
- Safe to run end-to-end without rate-limiting because we're not hammering S2 with
  bad regex queries — we go straight to hand-known IDs.
