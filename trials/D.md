# Trial D: Deterministic Agent Replay

_proponent=claude hostile=codex time=2026-05-29T08:34:56.902990Z_

## 1. The Sharp Claim (one sentence)

A coding-agent run can be replayed deterministically enough to reproduce final patch, test outcomes, and tool-visible state by recording model responses, shell/tool I/O, filesystem dependencies, environment, and network responses at agent-step granularity.

## 2. Mechanism (specific, implementable)

Build an OpenAI-compatible agent replay harness around SWE-agent or OpenHands:

- Model proxy: intercept every LLM request/response; store request hash, model name, parameters, prompt/messages, response bytes, tool-call JSON, timestamps, token counts; replay returns exact recorded response.
- Tool wrapper: run every shell/browser/file tool through a launcher that records argv, cwd, env allowlist, stdin/stdout/stderr, exit code, duration, resource stats, and step id.
- Filesystem state: start from a Git commit/container image; after every tool call record changed files, deleted files, file digests, stat metadata, and a dependency list from `strace -f -e trace=file,process,network` or eBPF later.
- Network: P0 blocks network except package-index/GitHub allowlist; record URL, method, request hash, response body hash/body for small responses, status, headers needed for replay.
- Replay mode: restore repo/container, enforce env, feed recorded model outputs, re-execute tool calls or substitute recorded outputs depending on policy, compare file digests, stdout/stderr hashes, patch, and test result.
- Determinism metric: `replay_equivalence = final_patch_equal && test_result_equal && touched_file_digests_equal && per-step divergence_index == none`.

## 3. Public Prior Art (>=4 entries; cite title, URL or repo, year, exact mechanism overlap, surviving delta)

- **rr: lightweight recording & deterministic debugging**, https://rr-project.org/ and https://github.com/rr-debugger/rr, 2017.  
  Overlap: deterministic process record/replay for Linux user-space execution, syscalls, scheduling-sensitive behavior, debugger replay.  
  Surviving delta: agent-level semantic replay across LLM calls, tool APIs, repo patches, and test outcomes; rr is lower-level and not designed around stochastic model/tool trajectories.

- **ReVirt: Enabling Intrusion Analysis Through Virtual-Machine Logging and Replay**, https://www.usenix.org/conference/osdi-02/revirt-enabling-intrusion-analysis-through-virtual-machine-logging-and-replay, 2002.  
  Overlap: VM-level logging and replay of whole-system execution.  
  Surviving delta: far heavier mechanism than needed for coding agents; does not capture prompt/model/tool semantics or provide minimal causal replay.

- **CDE: Using System Call Interposition to Automatically Create Portable Software Packages**, https://pg.ucsd.edu/publications/CDE-create-portable-Linux-packages-short-paper_USENIX-2011.pdf, 2011.  
  Overlap: syscall interposition to capture files, binaries, and environment needed to rerun a command elsewhere.  
  Surviving delta: CDE packages command executions, not multi-step LLM agent trajectories with model-output replay and step-level divergence attribution.

- **CDE: A Tool for Creating Portable Experimental Software Packages**, https://pg.ucsd.edu/publications/CDE-create-portable-Linux-packages-overview_CiSE-2012.pdf, 2012.  
  Overlap: portable Linux experiment packaging from observed runtime dependencies.  
  Surviving delta: same dependency-capture core, but no coding-agent control loop, no LLM proxy, no trajectory replay contract.

- **ReproZip: Computational Reproducibility With Ease**, https://fchirigati.com/publication/2016-reprozip-computational-reproducibility and https://www.reprozip.org/, 2016.  
  Overlap: records provenance of computational experiments and bundles dependencies for reproducible reruns.  
  Surviving delta: strong overlap on reproducibility; surviving novelty must be agent-specific replay semantics and not generic reproducible packaging.

- **Sciunits: Reusable Research Objects**, https://arxiv.org/abs/1707.05731, 2017.  
  Overlap: reusable containers for computational research artifacts, provenance, dependencies, and execution context.  
  Surviving delta: agents introduce stochastic LLM outputs, interactive tool decisions, incremental repo mutation, and flaky tests; Sciunits does not address those as first-class replay objects.

- **LangSmith tracing / observability**, https://docs.langchain.com/langsmith/observability-quickstart, public docs.  
  Overlap: traces LLM application runs with inputs, outputs, intermediate steps, and debugging views.  
  Surviving delta: observability/tracing is not hermetic deterministic replay of shell/files/env/network.

- **Langfuse open-source LLM engineering platform**, https://github.com/langfuse/langfuse, public repo.  
  Overlap: prompt/response tracing, spans, evaluations, observability for LLM apps.  
  Surviving delta: does not solve OS/tool replay or prove repeated coding-agent runs reproduce patches/tests.

## 4. Workload Signal (does the workload exist publicly? if no public traces, say "no public traces")

Public workload exists, but complete deterministic traces mostly do not.

Useful public workloads:

- **SWE-bench**, https://arxiv.org/abs/2310.06770 and https://www.swebench.com/SWE-bench/guides/datasets/: real GitHub issues, repos, tests.
- **SWE-agent**, https://arxiv.org/abs/2405.15793 and https://github.com/SWE-agent/SWE-agent: open coding-agent framework suitable for instrumentation.
- **OpenHands**, https://github.com/OpenHands/OpenHands: open coding-agent runtime.
- **OpenHands trajectories on Hugging Face**, https://huggingface.co/datasets/nebius/SWE-rebench-openhands-trajectories: public agent trajectories, but not full fs/env/network replay capsules.
- **Terminal-Bench**, https://www.tbench.ai/ and https://huggingface.co/datasets/harborframework/terminal-bench-2.0: public terminal-agent tasks.

The missing public artifact is production-like, complete, per-step traces with filesystem, env, network, model outputs, and test state sufficient for deterministic replay.

## 5. 72h P0 Experiment (what to build, what to measure, what counts as a positive signal)

Build:

- Instrument SWE-agent on 20 SWE-bench Lite tasks.
- Add an LLM proxy that records and replays exact model responses.
- Run each task in Docker from a fixed image and repo commit.
- Wrap shell tools with `strace` plus file-digest snapshots before/after each command.
- Block or record network; prefer blocked network for P0.
- Store a JSONL trace and content-addressed blobs for stdout/stderr/files/model responses.
- Replay each successful and failed trajectory from scratch without calling the model.

Measure:

- Patch equality: exact `git diff` match.
- Test equality: same pass/fail and same failing test names.
- Step equality: same tool commands, exit codes, stdout/stderr hashes where deterministic.
- Replay overhead: trace size, runtime overhead, replay runtime.
- Divergence attribution: first step where file digest, command output, or test result differs.

Positive signal:

- At least 15/20 trajectories replay to identical patch and test result.
- Median trace overhead below 2x runtime and below 500MB per task.
- For non-identical cases, the harness identifies a concrete first divergence source: env var, time/randomness, network, package version, flaky test, or nondeterministic command output.

## 6. Strongest Hostile Attack (the most damaging mechanism-overlap or 'not a paper' attack)

This is not a paper; it is ReproZip/CDE/rr plus LangSmith logs.

Once model outputs are recorded, the LLM part becomes byte replay. Once shell/files/env/network are captured, the systems contribution collapses into 15-25 years of record/replay and reproducible-execution work. The agent wrapper is an integration boundary, not a new mechanism. Reviewers will ask: what property is impossible or inefficient in rr/ReproZip/CDE plus existing LLM tracing?

## 7. Proponent Rebuttal (specific, no hand-waving)

The defensible version is not “deterministic replay exists for agents.” It is “agent-step replay can be much cheaper and more useful than whole-process replay because the agent control loop creates natural semantic checkpoints.”

Specific surviving claim:

- Record at agent action boundaries, not every instruction or syscall.
- Treat model output, tool invocation, file diff, and test result as replay objects.
- Use dependency capture only to validate/substitute tool effects, not to fully emulate the machine.
- Produce causal divergence reports: “same model output, same command, different test because dependency file X/package Y/network response Z changed.”
- Show that this captures coding-agent failures with materially lower overhead and better diagnosis than rr/ReproZip-style generic replay.

The paper has to be about semantic replay and divergence localization for coding agents, not generic deterministic execution.

## 8. Risk Register (5+ ways this dies in review)

- Mechanism novelty is too thin versus rr, ReproZip, CDE, Sciunits, and VM replay.
- “Deterministic” is oversold because many tools are not replayed, only their outputs are substituted.
- Public traces are incomplete; generating traces yourself risks looking like a benchmark-only artifact.
- Network/package-manager nondeterminism dominates, making the result a container-lockfile story.
- If replay disables the model by returning recorded outputs, reviewers may say the LLM is outside the system.
- If replay re-executes tools, nondeterministic tests and timestamps cause frequent divergence.
- If replay substitutes tool outputs, reviewers may say it is log playback, not replay.
- The P0 may only work on easy SWE-bench cases with simple shell/file behavior.
- Security/privacy questions around recording prompts, env, filesystem, and network payloads could distract even in public-only experiments.
- Venue fit is awkward: ASPLOS/SOSP want a deeper systems mechanism; MLSys may see this as infrastructure plumbing without ML insight.

## 9. VERDICT: MUTATE

As stated, Deterministic Agent Replay is too overlapped with classic record/replay plus modern LLM tracing, so it is unlikely to survive as a standalone ASPLOS/SOSP/MLSys paper.

Mutate into **causal semantic replay for coding-agent failure attribution**: cheap agent-step replay, first-divergence localization, and proof that this diagnoses real SWE-agent/OpenHands failures better than generic reproducibility tooling.


---

## Hostile Counter-Attack

This is not a new replay mechanism; it is a stitching together of already-known replay layers with an LLM trace bolted on top. The hard parts named here have strong public antecedents: **rr** (2017, https://rr-project.org/, https://github.com/rr-debugger/rr) records Linux user-space execution tightly enough to replay syscall-visible behavior and scheduling-sensitive bugs; **ReVirt** (2002, https://www.usenix.org/conference/osdi-02/revirt-enabling-intrusion-analysis-through-virtual-machine-logging-and-replay) logs whole-VM execution for replay; **CDE** (2011/2012, https://pg.ucsd.edu/publications/CDE-create-portable-Linux-packages-short-paper_USENIX-2011.pdf) and **ReproZip** (2016, https://www.reprozip.org/) already capture runtime dependencies, files, binaries, environment, and provenance for rerunnable computational artifacts. The proposed “agent-step granularity” is mostly a product boundary, not a technical breakthrough.

The claimed determinism also quietly weakens itself into trace playback. If replay returns exact recorded LLM responses and optionally substitutes recorded tool outputs, then the system is not proving coding-agent runs are reproducible under realistic execution; it is proving a log can be played back. If it re-executes tools, the proposal inherits every old nondeterminism problem: flaky tests, package index drift, GitHub rate limits, time, process scheduling, kernel and libc differences, randomized temp paths, CPU/GPU variance, and undeclared dependencies missed by `strace`/eBPF. The metric `final_patch_equal && test_result_equal` is useful operationally, but it is not a scientific novelty unless the system can separate causal dependencies from incidental trace noise and replay across meaningfully different hosts without falling back to output substitution.

The surviving idea is an engineering artifact: a practical trace/replay harness for SWE-agent/OpenHands that combines LLM observability systems like **LangSmith** and **Langfuse** with OS-level provenance/replay ideas from CDE/ReproZip/rr. That may be valuable infrastructure, but the trial oversells it as a determinism claim. The sharper framing is not “coding-agent runs can be replayed deterministically enough”; it is “we can build a debugging capsule format for coding-agent runs, with explicit replay modes ranging from transcript playback to hermetic re-execution, and measure where divergence first appears.”

## Hostile Verdict

MUTATE

Kill the determinism claim; keep the infrastructure claim. Reframe as agent-run provenance and divergence localization, not novel deterministic replay.

