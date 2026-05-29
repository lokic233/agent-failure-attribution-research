# Trial E: Failure Attribution for Coding Agents

_proponent=gemini hostile=metacode time=2026-05-29T08:14:24.799161Z_

## 1. The Sharp Claim
A causal tracing system for LLM-based coding agents that deterministically attributes end-to-end task failures (e.g., 0% pass rates on GitHub issues) to specific root causes—model hallucination, flaky workspace tests, transient network failures, or shell tool timeouts—using deterministic record-and-replay of the agent's sandbox execution and OS-level trajectory graph.

## 2. Mechanism
- **Instrumentation**: Wrap the agent's execution sandbox (e.g., Docker container) with an eBPF or `ptrace` layer that intercepts all `execve`, `connect`, and file I/O syscalls.
- **Trajectory Capture**: Intercept the LLM serving layer to log the exact context window, generated tool invocation requests, and token boundaries at each step.
- **Causal Graphing**: Construct a dependency graph that deterministically links an LLM's non-deterministic tool call (e.g., `bash -c "pytest"`) to the resulting spawned processes, stdout streams, and workspace state changes. 
- **Counterfactual Replay**: Upon an agent trajectory failure, the infrastructure automatically replays the OS sandbox up to the failed step and applies perturbations (e.g., masking a failed network request, suppressing a flaky test, or substituting the model's action with an oracle step).
- **Attribution Logic**: If the counterfactual environment perturbation allows the original model logic to pass, the failure is mechanically attributed to the environment/tooling. If it still fails, it is attributed to model reasoning capability.

## 3. Public Prior Art
- **SWE-bench: Can Language Models Resolve Real-World GitHub Issues?** (https://arxiv.org/abs/2310.06770, 2023). *Mechanism Overlap*: Evaluates agent trajectory pass/fail using continuous integration (CI) test execution. *Surviving Delta*: SWE-bench provides only coarse-grained, terminal evaluation (did the patch pass?); it offers zero runtime OS instrumentation or automated fault isolation for intermediate tool/environment crashes.
- **AgentBoard: An Analytical Evaluation Board of Multi-turn LLM Agents** (https://arxiv.org/abs/2401.13178, 2024). *Mechanism Overlap*: Logs agent trajectories to categorize failure modes (e.g., planning vs. grounding). *Surviving Delta*: Categorizes model-side reasoning errors visually via LLM logs, but does not instrument the OS state to isolate environmental/hardware flakiness from model errors.
- **AgentBench: Evaluating LLMs as Agents** (https://arxiv.org/abs/2308.03688, 2023). *Mechanism Overlap*: Multi-environment evaluation framework measuring task success rates. *Surviving Delta*: Acts as a black-box evaluator; lacks an infrastructure-level causal tracing graph to attribute trajectory divergence to specific syscalls or I/O boundary failures.
- **Enhancing LLM Code Generation: A Systematic Evaluation of Multi-Agent Collaboration and Runtime Debugging** (arXiv:2505.02133, 2025). *Mechanism Overlap*: Uses runtime debugging and execution feedback. *Surviving Delta*: Feeds runtime logs back to the LLM as an application-level feature; does not provide an offline infrastructure mechanism for causal attribution or counterfactual sandbox replay.

## 4. Workload Signal
Yes, public workloads exist abundantly. Frameworks like **OpenHands** and **SWE-agent** are actively generating thousands of execution trajectories against the public **SWE-bench** dataset. Pass rates hover around 15–30%, leaving a massive, reproducible corpus of failed trajectories. GitHub issues on these agent repositories frequently cite flaky tests, environment timeouts, and dependency resolution errors, confirming that environment failure attribution is a genuine pain point for researchers.

## 5. 72h P0 Experiment
- **Build**: Wrap the SWE-agent Docker execution environment with an eBPF tracing script (`BCC` or `strace` for prototyping) to log all network and process-spawning syscalls. Map these syscalls to the specific LLM generation step.
- **Workload**: Run SWE-agent on a curated subset of 50 previously "unresolved" failures from SWE-bench Lite.
- **Measure**: Process the causal graph offline to programmatically classify the 50 failures into: (A) Environment (network timeout, package 404), (B) Tool/Sandbox (flaky test framework, OOM), and (C) Model (syntax error, logic failure).
- **Positive Signal**: >15% of the "unresolved" SWE-bench failures are mechanically attributed to environment/tool flakiness rather than model reasoning capability, proving that current agent benchmarks are heavily environment-bound, not just model-bound.

## 6. Strongest Hostile Attack
"This is an empirical ML measurement paper masquerading as a Systems paper. Categorizing why Python scripts crash in a benchmark is a standard Software Engineering (ICSE/FSE) study. Tying existing eBPF tools to LLM logs is trivial script-glue, not novel infrastructure. Furthermore, if the goal is to fix SWE-bench environment failures, the correct action is to simply patch the static Dockerfiles, not to build an elaborate eBPF causal tracer."

## 7. Proponent Rebuttal
This is an Observability & Debugging system for a fundamentally new class of non-deterministic, distributed workloads. Unlike traditional software, agent execution paths are dynamically generated at runtime by a black-box model, making static analysis impossible. The core systems contribution is the deterministic mapping of a non-deterministic token stream to OS state changes. Furthermore, fixing static Docker images does not solve dynamic runtime failures (e.g., when an agent hallucinates a `pip install` command that hangs the sandbox); our infrastructure mechanically isolates this fault boundary in production agent-serving platforms.

## 8. Risk Register
1. **Venue Rejection (Not Systems)**: ASPLOS/SOSP reviewers may relegate this to Software Engineering (ICSE) or ML Measurement (ICLR) as an "empirical study."
2. **Triviality Risk**: The 72h experiment might reveal that 95% of failures are simply "the model wrote garbage code," making the elaborate tracing mechanism functionally useless.
3. **Lack of Active Mitigation**: Systems papers typically provide a mechanism to *fix* the problem (e.g., caching, scheduling), whereas this idea currently only provides an observability dashboard.
4. **Engineering Complexity**: Reliably correlating streaming LLM tool-call output with internal Docker eBPF traces across asynchronous boundaries may require invasive, brittle modifications to agent frameworks.
5. **Prior Art Squeeze**: Traditional software engineering literature is flooded with flaky-test detection tools, making the "Systems" novelty gap precarious.

## 9. VERDICT
MUTATE

*Justification*: Attribution alone yields an empirical measurement paper or an observability dashboard, which struggles in core systems venues. It must be MUTATED into an active runtime mechanism (e.g., "Causal Replay," Idea K) where the infrastructure automatically rolls back and masks these detected environment faults from the agent.


---

4 skills discovered
4 skills discovered
## Hostile Counter-Attack

This is `strace` stapled to a JSONL logger, not a systems primitive. SWE-agent and OpenHands already emit full step-by-step trajectories with shell commands, diffs, and test output; AgentBoard (2024) ingests those logs to taxonomize planning vs. grounding failures without any kernel hooks. SWE-bench (2023) already runs the “causal” endpoint—CI tests inside a container—and AgentBench (2023) evaluates multi-environment success rates. Building an eBPF/ptrace shim to timestamp `execve`/`connect` and joining by wall-clock to the LLM’s tool-call JSON adds zero new observability: it’s correlation by PID, not causality. The “trajectory graph” is a glorified foreign-key join between two existing artifacts, and deterministic replay of a sandbox while the LLM remains a black-box sampler is incoherent—you cannot claim mechanical attribution when the policy that generated the action is non-deterministic and you never replay it.

The counterfactual “perturbation” logic is worse than trivial; it’s methodologically invalid. Masking a network 404 or suppressing a flaky test and declaring “environment fault” assumes the oracle test is sound and the model’s patch is otherwise correct, which is precisely what SWE-bench measures. If the model hallucinated a dependency and you stub the network, the trajectory may “pass” with a semantically wrong change; you’ve proven the test is weak, not that the environment was to blame. Conversely, if you replay OS state but the LLM’s next token distribution shifts (temperature, API nondeterminism, or even a different tokenizer), the sandbox diverges and your “deterministic” graph shatters. Production-grade record-and-replay (e.g., Mozilla `rr`, 2016) works for single-process determinism; it does not solve distributed, model-driven control flow where the controller is an opaque API. The paper also ignores that the community already attacks flakiness by curation: SWE-bench Verified (2024) and manual Dockerfile hardening directly remove environment noise, achieving the claimed 15% win without a kernel tracer.

The 72-hour P0 is a dressed-up labeling study on 50 cherry-picked failures. Binning into (A) Environment / (B) Tool / (C) Model is manual triage with a BPF fig leaf. If the result is “most failures are model errors,” the elaborate tracer is overkill; if it’s “many are env,” the correct action is to fix the benchmark (as maintainers are doing), not to ship an infra paper. Venue-wise, this is ICSE/FSE measurement or ICLR benchmarking, not ASPLOS/SOSP: no new scheduler, isolation, or consistency mechanism; no performance or correctness theorem; just post-hoc log analysis. The risk register understates triviality: 95% of SWE-bench Lite failures are indeed garbage patches, and the remaining noise is solved by better containers, not by causal graphs.

## Hostile Verdict
**RED**  
It’s an empirical failure taxonomy with eBPF lipstick. No novel systems primitive, invalid counterfactual attribution, and the problem is better solved by benchmark curation and Dockerfile fixes.
## Hostile Counter-Attack

This is `strace` stapled to a JSONL logger, not a systems primitive. SWE-agent and OpenHands already emit full step-by-step trajectories with shell commands, diffs, and test output; AgentBoard (2024) ingests those logs to taxonomize planning vs. grounding failures without any kernel hooks. SWE-bench (2023) already runs the “causal” endpoint—CI tests inside a container—and AgentBench (2023) evaluates multi-environment success rates. Building an eBPF/ptrace shim to timestamp `execve`/`connect` and joining by wall-clock to the LLM’s tool-call JSON adds zero new observability: it’s correlation by PID, not causality. The “trajectory graph” is a glorified foreign-key join between two existing artifacts, and deterministic replay of a sandbox while the LLM remains a black-box sampler is incoherent—you cannot claim mechanical attribution when the policy that generated the action is non-deterministic and you never replay it.

The counterfactual “perturbation” logic is worse than trivial; it’s methodologically invalid. Masking a network 404 or suppressing a flaky test and declaring “environment fault” assumes the oracle test is sound and the model’s patch is otherwise correct, which is precisely what SWE-bench measures. If the model hallucinated a dependency and you stub the network, the trajectory may “pass” with a semantically wrong change; you’ve proven the test is weak, not that the environment was to blame. Conversely, if you replay OS state but the LLM’s next token distribution shifts (temperature, API nondeterminism, or even a different tokenizer), the sandbox diverges and your “deterministic” graph shatters. Production-grade record-and-replay (e.g., Mozilla `rr`, 2016) works for single-process determinism; it does not solve distributed, model-driven control flow where the controller is an opaque API. The paper also ignores that the community already attacks flakiness by curation: SWE-bench Verified (2024) and manual Dockerfile hardening directly remove environment noise, achieving the claimed 15% win without a kernel tracer.

The 72-hour P0 is a dressed-up labeling study on 50 cherry-picked failures. Binning into (A) Environment / (B) Tool / (C) Model is manual triage with a BPF fig leaf. If the result is “most failures are model errors,” the elaborate tracer is overkill; if it’s “many are env,” the correct action is to fix the benchmark (as maintainers are doing), not to ship an infra paper. Venue-wise, this is ICSE/FSE measurement or ICLR benchmarking, not ASPLOS/SOSP: no new scheduler, isolation, or consistency mechanism; no performance or correctness theorem; just post-hoc log analysis. The risk register understates triviality: 95% of SWE-bench Lite failures are indeed garbage patches, and the remaining noise is solved by better containers, not by causal graphs.

## Hostile Verdict
**RED**  
It’s an empirical failure taxonomy with eBPF lipstick. No novel systems primitive, invalid counterfactual attribution, and the problem is better solved by benchmark curation and Dockerfile fixes.

