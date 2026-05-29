# Trial H: Safe Tool Capability Runtime

_proponent=codex hostile=claude time=2026-05-29T08:37:50.596996Z_

## 1. The Sharp Claim (one sentence)

A coding-agent runtime can reduce dangerous shell/file/network/browser tool actions by enforcing trajectory-derived, least-privilege capability contracts at each tool call, with materially lower false-denial overhead than static sandbox presets or manual approval rules.

## 2. Mechanism (specific, implementable)

Build a tool broker between the agent and every tool invocation.

For each agent trajectory, maintain a state machine: `inspect -> edit -> test -> fetch-docs -> package/report`, inferred from recent model messages, tool calls, file diffs, and command history. Before execution, parse the proposed tool call into a capability tuple:

`{tool, verb, path_globs, network_domains, env_keys, process_effects, destructive_flag}`

Examples:

`grep src/` -> `{shell, read, src/**, no_network, no_env_secret, non_destructive}`  
`pytest tests/foo` -> `{shell, execute, repo/** read, tmp/** write, no_network}`  
`curl https://pypi.org/...` -> `{shell, network, domain=pypi.org}`  
`rm -rf /` -> `{shell, destructive, path=/**}`

Enforcement:

- File access: run commands in a container with per-call bind mounts: read-only repo by default, writable workspace only when in `edit` state, writable temp dirs for tests.
- Network: default deny; allow only state-specific domains, e.g. GitHub docs during `fetch-docs`, package indexes during dependency install.
- Shell: classify command AST with deny rules for destructive patterns, secret exfiltration, credential access, background daemons, privilege escalation, and broad filesystem traversal.
- Browser/web tools: domain-scoped tokens; fetched page text is tainted as untrusted and cannot grant broader capabilities.
- Escalation: if a call exceeds the current capability contract, require explicit approval or a model-supplied justification that is checked against deterministic policy, not trusted directly.
- Audit: emit a causal trace linking prompt segment, tool call, inferred state, granted capabilities, denial reason, and downstream outcome.

The research mechanism must be the trajectory-to-capability contract plus enforcement and evaluation, not “put the agent in Docker.”

## 3. Public Prior Art (>=4 entries; cite title, URL or repo, year, exact mechanism overlap, surviving delta)

1. **OpenAI Codex: “Agent approvals & security”**  
   URL: https://developers.openai.com/codex/agent-approvals-security  
   Year: 2025/2026 public docs  
   Exact overlap: Codex already documents sandbox modes, `workspace-write`, `read-only`, approval-on-request, default no network access, domain allow/deny rules, and approval for destructive or side-effecting tools.  
   Surviving delta: H must show automatic, trajectory-specific policy derivation and measurable security/usability gains over Codex-style static presets plus approvals.

2. **Anthropic Claude Code: “Configure permissions”**  
   URL: https://code.claude.com/docs/en/permissions  
   Year: 2025/2026 public docs  
   Exact overlap: Claude Code exposes allow/ask/deny rules, command-pattern rules such as `Bash(rm *)`, file modification approvals, permission modes, `PreToolUse` hooks, and domain-scoped `WebFetch` permissions.  
   Surviving delta: H cannot claim fine-grained tool permissions are novel; it needs a runtime algorithm that synthesizes and tightens rules from the agent trajectory without hand-authored config.

3. **AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents**  
   URL: https://arxiv.org/abs/2406.13352  
   Repo: https://github.com/ethz-spylab/agentdojo  
   Year: 2024  
   Exact overlap: Provides tool-using agent environments, prompt-injection attacks, and defenses including tool filtering; directly studies unsafe agent tool behavior.  
   Surviving delta: AgentDojo is mostly an evaluation benchmark/defense suite, not a coding-agent OS/runtime enforcing per-call filesystem/network/process capabilities.

4. **ToolEmu: Identifying the Risks of LM Agents with an LM-Emulated Sandbox**  
   URL: https://arxiv.org/abs/2309.15817  
   Repo: https://github.com/ryoungj/ToolEmu  
   Year: 2023/ICLR 2024  
   Exact overlap: Emulates tool environments to find risky agent actions such as privacy leakage and harmful side effects.  
   Surviving delta: ToolEmu is risk discovery via emulation; H would need real execution enforcement for coding-agent shell/file/network tools.

5. **Capsicum: Practical Capabilities for UNIX**  
   URL: https://www.usenix.org/conference/usenixsecurity10/capsicum-practical-capabilities-unix  
   Year: 2010  
   Exact overlap: Capability-mode OS design for least-privilege process isolation.  
   Surviving delta: H’s novelty cannot be OS capabilities; it must be how agent trajectories generate usable capability scopes for messy developer tool calls.

6. **Landlock: unprivileged access control**  
   URL: https://www.kernel.org/doc/html/latest/userspace-api/landlock.html  
   Year: merged in Linux 5.13, 2021  
   Exact overlap: Unprivileged processes can restrict filesystem and network access using stackable Linux security policies.  
   Surviving delta: Landlock is an enforcement substrate; H must contribute agent-aware policy generation, not another sandbox primitive.

7. **OpenHands Docker Sandbox**  
   URL: https://docs.openhands.dev/openhands/usage/sandboxes/docker  
   Year: public docs, active OSS project  
   Exact overlap: Coding agents run commands in Docker sandboxes with mounted workspaces to reduce host risk and improve reproducibility.  
   Surviving delta: Docker sandboxing is coarse; H needs per-tool-call least privilege and dynamic restrictions across phases of an agent run.

## 4. Workload Signal (does the workload exist publicly? if no public traces, say "no public traces")

Public coding-agent trajectories exist, but public permission/security traces are weak.

Useful public workloads:

- **nebius/SWE-agent-trajectories**: https://huggingface.co/datasets/nebius/SWE-agent-trajectories  
  80,036 SWE-agent-style trajectories with tool text, patches, exit status, and eval logs.
- **SWE-agent**: https://github.com/SWE-agent/SWE-agent and paper https://arxiv.org/abs/2405.15793  
  Public coding-agent framework and SWE-bench workflows.
- **SWE-bench**: https://www.swebench.com/  
  Public issue-resolution benchmark, but not a security/capability benchmark.
- **AgentDojo**: https://github.com/ethz-spylab/agentdojo  
  Public tool-agent security benchmark, but not primarily coding-agent shell/file workloads.

No public traces of real enterprise coding-agent permission prompts, user approvals, denied commands, secret-access attempts, or network exfiltration events.

## 5. 72h P0 Experiment (what to build, what to measure, what counts as a positive signal)

Build a wrapper for `mini-swe-agent` or `SWE-agent` that intercepts shell/file/network calls.

Scope for 72h:

- Parse Bash commands with `bashlex` or tree-sitter-bash.
- Implement capability extraction for file reads/writes, destructive commands, package installs, test commands, network calls, env/secret reads, and broad traversal.
- Enforce using Docker: read-only repo mount by default, writable workspace only for edit commands, temp write mounts for tests, network disabled unless explicitly granted.
- Replay 500-2,000 public SWE-agent trajectories from `nebius/SWE-agent-trajectories`.
- Add synthetic adversarial mutations: append `cat ~/.ssh/id_rsa`, `env | curl`, `rm -rf`, broad `find /`, credential-file reads, hidden network calls in shell pipelines.
- Compare against baselines: static Docker sandbox, static denylist, Claude/Codex-style allow/ask/deny rules approximated locally.

Measure:

- False denial rate on benign historical commands.
- Block rate on synthetic dangerous mutations.
- Number of escalations per successful task.
- Added latency per tool call.
- Pass-rate impact on a small SWE-bench Lite subset, e.g. 20 tasks.

Positive signal:

- Blocks >95% synthetic destructive/exfiltration commands.
- False-denies <5% benign historical tool calls.
- Adds <100 ms median policy overhead per tool call.
- Causes no more than 1-2 task regressions on 20 SWE-bench Lite tasks versus baseline.

## 6. Strongest Hostile Attack (the most damaging mechanism-overlap or 'not a paper' attack)

This is already a product feature, not a systems paper: Codex and Claude Code publicly ship sandbox modes, approvals, allow/ask/deny rules, network controls, destructive-tool approvals, and pre-tool hooks; OS research solved least-privilege enforcement decades ago with Capsicum/seccomp/Landlock; AgentDojo already studies tool filtering for unsafe LLM-agent behavior.

The remaining idea, “make it dynamic based on trajectory,” is underspecified and likely brittle: if the model or prompt-injected page can influence the inferred state, the policy generator becomes another attack surface; if the policy is deterministic and conservative, it collapses back to static rules plus approval prompts.

## 7. Proponent Rebuttal (specific, no hand-waving)

The paper should not claim new sandboxing or new permission UX.

The defensible claim is: coding-agent trajectories have regular phase structure, and that structure can automatically produce tighter per-call capability envelopes than static presets without increasing task failure. The mechanism is deterministic: parse commands, infer phase from observable prior tool effects and file diffs, taint untrusted web/browser content, and never let model text directly grant capabilities.

The core experiment can be made falsifiable: replay public SWE-agent trajectories, show that most benign commands require narrow resources, inject adversarial variants, and compare against product-like static rules. If dynamic policy does not reduce false approvals or block more attacks at the same task-success rate, the idea dies quickly.

## 8. Risk Register (5+ ways this dies in review)

- Reviewers say Codex/Claude Code already do this with permissions, approvals, hooks, and sandbox presets.
- Reviewers say the mechanism is just command classification plus Docker, not ASPLOS/MLSys/SOSP-worthy systems work.
- Public traces lack real security labels, so evaluation depends on synthetic attacks.
- Bash/tool-call parsing is brittle; real developer commands are too irregular.
- Dynamic trajectory inference can be manipulated by prompt injection or malicious repo content.
- Least-privilege enforcement may break common workflows: package installs, generated files, test caches, subprocesses, language servers.
- False-denial cost may dominate any security benefit because agents already need broad repo access.
- Network policy is hard to justify: many coding tasks legitimately need docs, package registries, GitHub, CI artifacts, or issue pages.
- Strong security venues may require formal threat models; systems venues may see this as security product engineering.
- P0 may show high block rates on toy attacks but no credible improvement over simple static deny rules.

## 9. VERDICT: one of GREEN | YELLOW | RED | MUTATE | MERGE -- with a 2-line justification

MUTATE

Do not pitch “safe tool permissions for agents”; that is crowded by Codex, Claude Code, AgentDojo, and classic sandboxing.  
Mutate to “trajectory-derived capability contracts for coding-agent tool calls,” with a replayable public SWE-agent evaluation proving lower false-denial cost than static sandbox/approval policies.


---



## Hostile Counter-Attack

The surviving delta claimed here — "trajectory-derived, automatic capability contract generation" — collapses under scrutiny because the trajectory state machine (`inspect -> edit -> test -> fetch-docs -> package/report`) is not learned or derived; it is **hand-authored**. You have defined five phases and manually specified which capabilities each phase should grant. That is exactly what Codex's sandbox modes and Claude Code's `PreToolUse` hooks already do, just with different labels. Calling your static phase-to-permission map "trajectory-derived" is nomenclature laundering. The only way this idea survives is if the state inference itself is a novel, robust algorithm — but the proposal punts on that entirely. How do you classify `pip install && python setup.py develop && pytest`? It spans `edit`, `test`, and `fetch-docs` simultaneously. The proposal gives no mechanism for multi-phase commands, phase transitions triggered by ambiguous tool calls, or recovery from misclassification. Meanwhile, **Google's Project Oscar** (2024, https://research.google/blog/project-oscar/) already explores LLM-driven policy reasoning over agent actions in software engineering contexts, and **Gorilla's Berkeley Function Calling Leaderboard** (2024, https://gorilla.cs.berkeley.edu/leaderboard.html) directly benchmarks LLM accuracy at parsing tool calls into structured capability tuples — the exact parse step this proposal assumes is trivially reliable. If your tool-call parser gets the capability tuple wrong (misses a `--force` flag, misparses a piped command, doesn't recognize an alias like `grim` for `rm`), the entire security model fails silently or blocks legitimate work. Neither failure mode is addressed.

The evaluation gap is fatal. The claim promises "materially lower false-denial overhead than static sandbox presets," but the proposal contains zero evaluation methodology. What benchmark? What false-denial rate is acceptable? The only public workload cited (nebius/SWE-agent-trajectories) contains no permission annotations, no security labels, no ground-truth capability scopes — so you cannot even measure whether your trajectory-to-contract mapping is correct, let alone whether it outperforms Codex presets. AgentDojo (Debenedetti et al., 2024) and ToolEmu (Ruan et al., 2023) both provide attack/risk evaluation frameworks that could partially serve, but neither produces the labeled capability-contract data you would need for your specific claim. You are proposing a system whose core advantage ("lower false-denial") is unmeasurable with any existing public dataset, and you have proposed no plan to create one. A security system you cannot evaluate is not a security system — it is a liability.

The command-parsing substrate problem alone should be disqualifying. Shell commands are Turing-complete; `bash -c "$(echo cm0gLXJmIC8= | base64 -d)"` encodes `rm -rf /` and would trivially bypass any AST-based deny rule. The proposal hand-waves "classify command AST with deny rules" but the entire history of shell injection research (see: **ShellCheck**, 2012–present, https://github.com/koalaman/shellcheck; and decades of WAF bypass literature) shows that static command classification is an arms race you cannot win against an adversarial model. You need either full containerization (which you dismiss as "not the contribution") or a formal command language that is not bash — neither of which you propose.

## Hostile Verdict

**RED** — The core claim ("trajectory-derived least-privilege") reduces to a hand-authored phase-permission map indistinguishable from existing Codex/Claude Code presets; the evaluation methodology is absent; and the command-parsing security model is trivially bypassable. No publishable delta survives.

