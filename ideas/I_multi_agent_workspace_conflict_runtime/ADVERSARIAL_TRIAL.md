# Adversarial Trial: Idea I — Multi-Agent Workspace Conflict Runtime

## 1. The Sharp Claim (one sentence)

When N coding agents edit the same repository concurrently, a provenance-tracking runtime that detects conflicts at the AST/semantic level and validates candidate merges via targeted test execution resolves 2–3× more merge conflicts correctly than branch-per-agent + git-textual-merge, while cutting human-in-the-loop merge intervention by ≥50%.

## 2. Mechanism (specific, implementable)

**Architecture: three layers.**

**Layer 1 — Provenance-Tagged Edit Journal.** Each agent operates on a CoW (copy-on-write) overlay of the shared workspace. Every file write records: `(agent_id, task_id, timestamp, file, hunk_range, AST_node_ids_touched, read_set)`. The read-set captures which files/symbols the agent read before writing (i.e., its causal dependencies). The journal is append-only, CRDT-timestamped (Lamport clock per agent).

**Layer 2 — Conflict Detector (continuous).** A merger daemon watches the journal. When two agents' write-sets overlap (same file) or an agent's write-set intersects another agent's read-set (read-write conflict), the daemon triggers conflict analysis:
1. **Textual check:** run `git merge-file` on the overlapping hunks against the common base. If clean, accept tentatively.
2. **AST check:** parse both versions with tree-sitter, diff AST nodes. Flag semantic conflicts that textual merge missed: same function modified structurally, conflicting import additions, type signature changes that break a symbol the other agent referenced.
3. **Symbol-graph check:** build a lightweight call-graph / reference-graph over the affected symbols. Detect transitive conflicts — Agent A renames a function, Agent B adds a call to the old name in a different file.

**Layer 3 — Test-Validated Merge.** For every candidate merge (whether auto-resolved or human-escalated):
1. Compute the minimal affected test set from the provenance graph (files in the union of both agents' write-sets → tests that import/exercise those files).
2. Run the targeted test suite against the merged workspace.
3. If tests pass → commit the merge with provenance metadata (which agents, which resolution strategy). If tests fail → attribute failure: did the merge introduce the failure (base + A passes, base + B passes, merge fails), or was one agent's edit already broken?

**Agent interaction model.** Agents do NOT share a live filesystem. Each gets a CoW overlay (OverlayFS on Linux, or equivalent). The runtime materializes merges into the shared base asynchronously. An agent can optionally subscribe to "your file was modified by another agent" notifications to rebase its in-progress work, similar to LSP file-change events.

**Key data structures:**
- Edit Journal: append-only log with vector clock entries.
- Provenance DAG: directed acyclic graph of agent edits with read/write set edges.
- Conflict Matrix: N×N sparse matrix of agent-pair conflict status, updated incrementally.
- Merge Queue: priority queue of pending merges, ordered by (conflict severity, time waiting).

## 3. Public Prior Art (≥4 entries)

### 3.1 JDime — Structured Merge with Auto-Tuning
- **Ref:** Apel et al., ASE 2012; JASE 2014.
- **URL:** https://www.se.cs.uni-saarland.de/projects/jdime/
- **Mechanism overlap:** AST-level three-way merge for Java. Switches between structured and unstructured merge based on cost heuristic.
- **Surviving delta:** JDime is a batch merge tool for human developers — no provenance tracking, no multi-agent runtime, no test-based validation, no continuous conflict detection, Java-only. The proposed system uses structured merge as one *component* inside a live multi-agent coordinator.

### 3.2 IntelliMerge — Refactoring-Aware Software Merging
- **Ref:** Shen et al., OOPSLA 2019.
- **URL:** https://github.com/Symbolk/IntelliMerge
- **Mechanism overlap:** Graph-based (Program Element Graph) three-way merge that understands refactoring operations (rename, move, extract method). Correctly merges cases where one branch refactored and another modified the same code.
- **Surviving delta:** IntelliMerge is an offline merge tool for a single pair of branches. No multi-agent runtime, no provenance, no test validation, no incremental/streaming conflict detection, Java-only. Proposed system adds the provenance layer that records *why* each edit was made (agent task context), which IntelliMerge lacks.

### 3.3 MergeBERT — Neural Merge Conflict Resolution
- **Ref:** Svyatkovskiy et al., Microsoft Research, 2021.
- **URL:** https://arxiv.org/abs/2109.00084
- **Mechanism overlap:** Transformer-based model trained on real merge conflict resolutions to predict resolved code token-by-token. Operates on textual merge conflicts that git already identified.
- **Surviving delta:** MergeBERT resolves conflicts *after* git detects them textually — it cannot detect semantic conflicts that textual merge silently mismerges (the "evil merge" problem). No provenance tracking, no test validation, not multi-agent-aware. Proposed system detects conflicts at the semantic/AST level *before* they become textual conflicts, and validates resolution via tests.

### 3.4 GitHub Copilot CLI `/fleet` — Parallel Agent Orchestration
- **Ref:** GitHub Blog, "Run multiple agents at once with fleet in Copilot CLI," 2025.
- **URL:** https://github.blog/ai-and-ml/github-copilot/
- **Mechanism overlap:** Launches multiple Copilot coding agents in parallel, each in its own git worktree/branch. Represents the industry state-of-the-art for concurrent agent coding.
- **Surviving delta:** `/fleet` uses branch isolation as its *entire* conflict strategy — each agent works in a separate worktree, and the human manually merges branches afterward. There is **zero automated conflict detection or resolution**. This is exactly the gap the proposed system fills: what happens when those parallel branches need to be merged, especially when they touch overlapping code or share semantic dependencies.

### 3.5 Automerge — Conflict-Free Replicated JSON Data Type
- **Ref:** Kleppmann & Beresford, IEEE TPDS, 2017.
- **URL:** https://automerge.org/ ; https://arxiv.org/abs/1608.03960
- **Mechanism overlap:** JSON CRDT with causal metadata (Lamport timestamps). Each operation carries a unique ID and causal dependency information. Concurrent edits to the same field are detected and resolved deterministically.
- **Surviving delta:** Automerge operates on JSON documents with generic conflict resolution (last-writer-wins for scalars). It has no understanding of programming language semantics, no AST awareness, no test-based validation, and no concept of agent task provenance. The proposed system needs *domain-specific* (source code) conflict detection and resolution, not generic CRDT semantics.

### 3.6 CONGRA — Benchmarking Automatic Conflict Resolution (2024)
- **Ref:** CONGRA, 2024.
- **URL:** https://arxiv.org/abs/2409.14121
- **Mechanism overlap:** Benchmark for evaluating merge conflict resolution approaches including LLM-based methods. Graph-based representation of conflicts.
- **Surviving delta:** CONGRA is a benchmark, not a runtime. It validates that the problem (automated conflict resolution) is open and active. Its LLM-based resolution results show that current approaches achieve 40–60% exact-match accuracy — leaving significant room for the provenance+test-validation approach proposed here.

## 4. Workload Signal

**Partial public traces exist, but not ideal.**

- **SWE-bench Multimodal / SWE-bench verified:** Hundreds of real GitHub issues with ground-truth patches. Can synthetically construct concurrent-edit scenarios by selecting 2–3 issues from the same repo that touch overlapping files/modules and running agents in parallel. SWE-bench itself is single-issue, but the underlying repos are real.
- **GitHub Copilot `/fleet`:** Public demos show parallel agents on the same repo, but no published trace data or conflict logs.
- **MetaGPT / ChatDev runs:** Publicly available generated repos from multi-agent frameworks, but these avoid concurrency by design, so they do not contain conflict data.
- **Real-world git merge conflict datasets:** The MergeBERT and CONGRA papers curate large-scale merge conflict datasets from open-source repos (thousands of real conflicts). These can serve as ground truth for the merge resolution component, though they are human-developer conflicts, not agent conflicts.
- **Synthetic construction is required:** The most credible P0 experiment would take 10–20 SWE-bench repos, select issue-pairs that touch overlapping modules, run two SWE-agent instances concurrently, and log the resulting conflicts. This is constructible in 72h.

**Verdict: workload must be partly synthesized, but from real repos and real agent outputs — not toy examples.**

## 5. 72h P0 Experiment

### What to build
1. **Minimal provenance-tagged overlay** (~16h): Implement a thin overlay using OverlayFS (Linux) or file-copy snapshots (macOS). Instrument it to log `(agent_id, file, op, timestamp, hunk_range)` for every file write. Two SWE-agent instances run concurrently on the same repo, each tackling a different issue that touches overlapping files.

2. **Conflict detector** (~16h): Post-hoc analysis (not real-time — cut scope for 72h). Ingest both agents' edit journals. For each file touched by both agents:
   - Run `git merge-file` (textual merge).
   - Parse with tree-sitter, diff ASTs, flag semantic conflicts (overlapping function bodies, conflicting import additions, type-signature breaks across read/write set boundaries).
   - Classify: (a) textual conflict, (b) clean textual merge but AST conflict, (c) no conflict.

3. **Test-validated merge** (~8h): For each category, attempt the merge and run the repo's test suite. Record pass/fail.

4. **Baselines** (~8h):
   - **Baseline 1:** Branch-per-agent + `git merge` (textual). The Copilot /fleet approach.
   - **Baseline 2:** Branch-per-agent + `git merge` + manual human resolution of textual conflicts.
   - **Experimental:** Provenance-aware AST merge + test validation.

### What to measure
- **Conflict detection recall:** What fraction of test-failing merges did each approach detect as conflicts *before* running tests? (Baseline 1 only catches textual conflicts; proposed system also catches semantic conflicts.)
- **Merge correctness rate:** What fraction of auto-resolved merges pass the test suite? (Proposed system should dominate because it validates with tests.)
- **Silent mismerge rate:** Fraction of "clean" textual merges that actually fail tests — these are the semantic conflicts that textual merge misses. This is the core novelty metric.
- **Human escalation rate:** Fraction of conflicts that require human intervention.

### What counts as a positive signal
- ≥3 instances of "silent mismerge" (textual merge clean, tests fail) detected by the AST/semantic layer across 20 repo-issue-pairs. This proves the semantic conflict detection layer adds value over textual merge.
- ≥50% of detected conflicts auto-resolved correctly by the provenance-aware merge + test validation, vs. ≤30% by textual merge alone.
- Provenance read-write dependency tracking catches at least 1 cross-file semantic conflict (Agent A modifies a function, Agent B calls it in a different file under the old signature) that no existing tool detects.

## 6. Strongest Hostile Attack

**"This is a merge tool paper wearing an agent-infra costume."**

The attack: 20 years of structured merge research (JDime, Spork, IntelliMerge, SemanticMerge, MergeBERT, CONGRA) has produced increasingly sophisticated code merge tools. The provenance layer is thin instrumentation glue. The test-validation layer is just "run tests after merge" — any CI system does this. The remaining "agent-aware" contribution is: (a) CoW overlays (OverlayFS, trivial), (b) read-set tracking (inotify/eBPF, well-understood), and (c) a scheduler for when to attempt merges. None of (a)–(c) is a research contribution. The paper would be rejected as "integration engineering" — combining known techniques (structured merge + provenance + tests) without a novel algorithm or fundamental insight.

**Compounding attack:** The multi-agent-concurrent-editing workload may be artificial. In practice, Copilot `/fleet` and similar systems assign agents to *different* issues that rarely touch overlapping code. If agents are well-orchestrated (task-graph decomposition, file-level locking), conflicts are rare by design. The paper may be solving a problem that good orchestration eliminates.

## 7. Proponent Rebuttal

**On "merge tool in agent costume":**

The contribution is NOT the merge algorithm — it is the **runtime system** that combines continuous conflict detection, provenance-aware resolution, and test-validated commit into a closed loop. No existing merge tool operates as a live runtime for autonomous agents. The analogy: an operating system's page fault handler is not "just a memory allocator wearing an OS costume" — the contribution is the integration into a continuous, event-driven system with specific correctness and performance invariants. Similarly, the proposed system defines new correctness invariants (provenance-respecting merge must preserve both agents' causal read-sets) and performance invariants (merge latency must be << agent task duration to avoid becoming the bottleneck).

**Specific novel contributions beyond merge:**
1. **Read-set provenance as a first-class conflict signal.** No structured merge tool tracks *what the editor read before writing*. When Agent A reads `foo.py:bar()` and Agent B renames `bar→baz`, textual merge in `foo.py` is clean but the code is broken. The read-set provenance graph catches this — it is a new conflict class ("phantom dependency conflict") not modeled by any existing merge tool.
2. **Merge failure attribution.** After a merged workspace fails tests, existing systems say "tests failed." The provenance DAG enables attribution: the failure is due to the *interaction* between Agent A's edit and Agent B's edit, not either in isolation. This is a causal inference problem specific to the multi-agent setting.
3. **Adaptive merge scheduling.** The runtime decides *when* to merge (immediately on conflict, or batch after agents quiesce), balancing merge latency against interruption cost. This scheduling problem does not exist in batch merge tools.

**On "conflicts are rare by design":**

This is empirically falsifiable, and early evidence suggests otherwise. As agent parallelism scales (Copilot `/fleet` running 5–10 agents), task decomposition becomes coarser and overlap increases. More importantly, *semantic* conflicts (no textual overlap, but functional interaction) increase superlinearly with agent count because each agent reads shared code (imports, shared utilities, type definitions). Even if only 5–10% of parallel agent runs produce conflicts, at hyperscale CI volumes (thousands of agent runs/day), that is hundreds of conflicts daily.

## 8. Risk Register

1. **"Integration engineering" rejection.** Reviewers see structured merge + provenance + tests and say "known techniques, no novelty." Mitigation: lead with the *phantom dependency conflict* class and the *merge failure attribution* algorithm as the core intellectual contributions; relegate the merge algorithm to "we use tree-sitter diff" and focus the paper on the provenance graph and its properties.

2. **Workload credibility.** Synthetic concurrent-agent workloads may not convince reviewers that this is a real problem. Mitigation: partner with an open-source multi-agent framework (SWE-agent, OpenDevin/OpenHands) to instrument real multi-agent runs. Even a small-scale user study with 5 developers running parallel agents on the same repo would be compelling.

3. **Semantic conflict detection is language-specific.** Tree-sitter grammars exist for many languages, but the semantic rules (rename detection, type-compatibility checking) must be implemented per-language. Reviewers may object that the system only works for Python+TypeScript. Mitigation: design the conflict detector as a pluggable trait system with language-specific backends, demonstrate on 2–3 languages, and argue this is inherent to all structured merge work (JDime = Java-only, IntelliMerge = Java-only, Spork = Java-only).

4. **Test suite quality dependency.** The test-validation layer is only as good as the test suite. Repos with poor test coverage produce false "clean merge" results. Mitigation: measure and report test-coverage-adjusted conflict detection rates. Alternatively, use LLM-generated regression tests for the specific merge as a fallback.

5. **Scalability.** The provenance DAG and conflict matrix grow quadratically with agent count. With 10 agents and 100 files each, the conflict matrix is 10×10×100 = 10K entries per merge window. Reviewers may question whether this scales to 50+ agents. Mitigation: the conflict matrix is sparse (most agent pairs don't touch the same files), and the detector runs incrementally (only recheck when a new write arrives). Show that runtime overhead is <5% of agent task duration.

6. **OverlayFS / CoW overhead.** File I/O through overlay filesystems adds latency. If agents are disk-I/O-heavy (large builds), the overlay may slow them down noticeably. Mitigation: measure overhead vs. the branch-per-agent approach (git worktree also copies files). Show it's comparable.

7. **Comparison to simple branch-per-agent + PR-based merge.** Copilot `/fleet`'s approach is simple and works today. Reviewers may argue that the complexity of a provenance-tracking runtime is not justified when agents can simply create PRs and humans review merge conflicts. Mitigation: demonstrate that human merge effort scales poorly with agent count and that silent mismerges (clean textual merge, broken semantics) are missed by the branch-per-agent approach.

## 9. VERDICT: YELLOW

**Justification:** The problem is real and timely (Copilot `/fleet`, multi-agent coding is shipping in production), and no existing system addresses provenance-aware conflict detection + test-validated merge for concurrent agents. However, the "integration engineering" attack is serious — the paper must clearly identify novel algorithmic contributions (phantom dependency conflicts, merge failure attribution) beyond stitching together known components. The 72h experiment is feasible but requires careful synthetic workload construction to be credible. Upgrade to GREEN if the P0 experiment surfaces ≥3 silent mismerges and the phantom-dependency-conflict detection proves to be a genuinely new conflict class with measurable impact.
