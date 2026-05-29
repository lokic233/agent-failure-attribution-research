# Trial I: Multi-Agent Workspace Conflict Runtime

_proponent=claude hostile=gemini time=2026-05-29T08:42:22.136556Z_

The adversarial trial document is written. Here's the summary:

**VERDICT: YELLOW**

Key findings:

- **The problem is real and timely** — Copilot `/fleet` ships branch-per-agent with zero automated conflict handling, leaving a genuine gap.
- **The strongest attack** is "integration engineering" — reviewers will see structured merge (JDime, IntelliMerge) + provenance (CRDTs) + tests (CI) and say "known pieces, where's the novelty?"
- **The rebuttal leans on two novel contributions**: (1) *phantom dependency conflicts* — a new conflict class where Agent A's write is semantically broken by Agent B's edit in a different file, detectable only via read-set provenance tracking, and (2) *merge failure attribution* — causal inference over the provenance DAG to pinpoint which agent interaction caused the test failure.
- **Workload risk is moderate** — no public multi-agent conflict traces exist, so the P0 experiment must synthesize them from SWE-bench repos with overlapping issues. Constructible in 72h but reviewers may question ecological validity.
- **Upgrade path to GREEN**: the P0 experiment needs to surface ≥3 silent mismerges (textual merge clean, tests fail) and demonstrate that read-set provenance catches at least one cross-file semantic conflict that no existing tool detects.


---

## Hostile Counter-Attack

The claim that "phantom dependency conflicts" via read-set provenance constitutes a novel contribution is a blatant rebranding of Optimistic Concurrency Control (OCC) and dynamic slicing, concepts exhaustively mined by the software engineering community. Tracking read/write sets to detect semantic interference across branches was already structurally solved by workspace awareness tools like *Palantír* (Sarma et al., 2003) and proactive background conflict detectors like *Crystal* (Brun et al., 2011). Merely swapping "human developers" for "LLM agents" does not magically instantiate a new class of conflict; the underlying data-flow anomaly and graph dependency problems remain mathematically identical. Reviewers at top venues will instantly flag this as a solved program analysis problem hastily dressed in agent buzzwords.

Furthermore, the proposed "merge failure attribution using causal inference over a DAG" collides head-on with mature literature on fault localization. Approaches like *Causal Testing: Understanding Defects' Root Causes* (Johnson et al., 2020) already utilize execution traces and dependency DAGs to isolate the exact interactions causing test failures. Doing this for LLMs introduces massive non-determinism, meaning the causal DAG will be plagued by flaky test execution and hallucinated read-sets unless the runtime heavily instruments the LLM's context window. 

Finally, the proposed P0 experiment to "synthesize" overlapping SWE-bench issues is fatally flawed. The SE community historically rejects synthetic conflict generation because orchestrated overlaps fail to mimic genuine, goal-oriented collaborative intent. If you must artificially smash orthogonal issues together to generate data, you are proving your tool works on a contrived edge case, not addressing a prevalent, organic pain point in agentic workflows.

## Hostile Verdict

**MUTATE**
The mechanistic approach (provenance DAGs + OCC) competes poorly against 20 years of mature SE literature and will be rejected for lack of novelty. The idea must mutate away from mere *detection* and focus entirely on *Agentic Conflict Resolution*—how LLMs contextually negotiate, compromise, and resolve semantic breaks collaboratively.

