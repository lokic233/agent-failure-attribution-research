Claude Code at Meta (https://fburl.com/claude.code.users)
Using AI Gateway (Vertex upstream)
# Branchable Replay at ASPLOS: Hostile Review Analysis

## 1. ASPLOS-Specific Framing

**Pick: (a) GPU-state CoW — but sharpened beyond KV-cache management.**

The raw "(a) KV-cache page-table aliasing" framing as stated will die. vAttention (ASPLOS'25) already uses CUDA VMM for dynamic KV-cache page management. SGLang RadixAttention already shares prefix pages across requests. A reviewer will write "this is PagedAttention + fork(), reject" before finishing the abstract.

The **sharpened** version: **Causal-State Copy-on-Write for GPU Agent Execution.** The contribution isn't just KV-cache aliasing — it's that an agent fork must CoW the *complete causal state*: KV-cache pages, sampler RNG position, cuBLAS workspace determinism flags, tool-call replay log, and retrieval index snapshot. The architectural insight is that these five state domains have *different CoW granularities and coherence requirements*, and the runtime must co-design with the GPU memory system to alias them efficiently.

This fits ASPLOS because:
- **vAttention (ASPLOS'25)** proved KV-cache + GPU VMM is ASPLOS territory. We extend the co-design from single-request dynamic allocation to multi-branch aliased state.
- **ChunkAttention (ASPLOS'24)** showed prefix-aware attention kernel design is ASPLOS territory. We extend from passive prefix sharing to active fork-and-diverge with CoW materialization.
- **NeuPIMs (ASPLOS'24)** showed that rethinking the attention compute path for efficiency is on-topic. Our fork-aware batching is the same class of insight.
- **Splitwise (ISCA'24)** and the prefill/decode disaggregation line show ASPLOS/ISCA care about the scheduling boundary between shared and private LLM state — which is exactly what fork creates.

Why not the other options:
- **(b) Speculation rebound** — too narrow, and SpecInfer/Medusa/Eagle already crowd the speculative decoding space. ASPLOS reviewers will say "this is speculative decoding with extra steps."
- **(c) Memory-tiered checkpoint** — this is a FAST paper. Mooncake (FAST'25) already does KV disaggregation across tiers. No architectural mechanism.
- **(d) ISA extensions** — without RTL or gem5 simulation, ASPLOS reviewers will reject on evaluation grounds. You'd need 6 months for a credible ISA paper.

---

## 2. The Architectural Contribution

The architectural insight is that **agent forking exposes a heterogeneous copy-on-write problem across the GPU memory hierarchy that existing systems cannot solve because they treat KV-cache as the only shareable state.** When an agent forks at step *t*, five state domains must be aliased: (1) KV-cache pages in HBM, where existing page-table aliasing (vAttention-style cuMemMap) handles the mechanism but not the *policy* of when to materialize CoW pages during divergent decode; (2) sampler RNG state, which is trivially small but must be forked with causal fidelity — a wrong RNG fork silently corrupts the replay's causal attribution; (3) cuBLAS/cuDNN workspace buffers, whose floating-point reduction order is nondeterministic and must be either pinned (deterministic mode, ~15% perf penalty on H100) or recorded per-kernel for faithful replay; (4) tool-call replay logs, which are CPU-side but must be causally ordered against GPU-side token generation; and (5) retrieval index snapshots (FAISS/HNSW state in GPU memory), which can be tens of GB and have update-heavy access patterns incompatible with naive page-level CoW. The architectural mechanism we contribute is a **per-domain CoW policy engine** co-designed with the attention kernel: it decides, at each decode step, which domains to alias, which to materialize, and which to record-and-replay, based on the hardware's page-fault cost, the L2 residency of shared pages, and the branch's divergence distance from its parent. This is not "we built a system" — it is the observation that GPU virtual memory's CoW granularity (64KB pages on CUDA VMM) is the wrong abstraction for four of the five state domains, and that the runtime must interpose between the hardware page table and the application-visible fork primitive to provide domain-appropriate CoW semantics.

---

## 3. Workload Characterization

ASPLOS demands hardware-level evidence that the problem exists and matters. You need these measurements on H100-SXM5 80GB (HBM3, 3.35 TB/s):

| Metric | What it shows | How to measure | Target number |
|--------|--------------|----------------|---------------|
| **HBM bandwidth consumed: CoW fork vs. full clone** | Cost of forking agent state | `nsys profile` + HBM read/write counters via `ncu --metrics dram__bytes_read,dram__bytes_write` | CoW < 5% of full-clone bandwidth; full clone saturates HBM for >8K context |
| **Fork latency (μs)** | Wall-clock cost of `Fork()` primitive | `cudaEventElapsedTime` around fork operation | < 100μs for CoW (page-table alias only), vs. 5-50ms for memcpy of 2-16 GB KV |
| **Memory footprint: N branches** | CoW sharing ratio | `cudaMemGetInfo` before/after N forks, vary N ∈ {2, 4, 8, 16, 32} | At N=16 branches from 8K prefix: < 2× base memory (vs. 16× for full clone) |
| **GPU SM utilization during multi-branch decode** | Whether forked branches keep GPU busy | `ncu --metrics sm__throughput.avg.pct_of_peak_sustained` | ≥ 70% with 8+ branches (vs. < 30% for sequential single-branch decode) |
| **L2 cache hit rate on shared KV prefix** | Whether batched forked-branch attention benefits from prefix locality | `ncu --metrics lts__t_sector_hit_rate` during attention kernel | > 60% hit rate when N branches access same prefix (showing structural sharing works) |
| **CoW page-fault rate during divergent decode** | Cost of lazy materialization | Custom instrumentation on `cuMemMap` callbacks, or `nsys` trace of page-fault handling | < 0.1 faults per decode step per branch (most divergence is append-only, not overwrite) |
| **Deterministic vs. nondeterministic kernel overhead** | Cost of causal fidelity | Time attention kernel with `CUBLAS_WORKSPACE_CONFIG=:4096:8` vs. default | Deterministic mode: 10-18% slowdown (this motivates the record-and-replay alternative) |
| **Energy per branch (J)** | Efficiency argument | `nvidia-smi --query-gpu=power.draw` integrated over branch lifetime | CoW branch < 20% energy of full re-run branch |

**Critical measurement the reviewers will specifically demand:** Plot memory footprint vs. number of branches for context lengths {2K, 8K, 32K, 128K}, comparing (1) full clone, (2) PagedAttention prefix sharing (vLLM-style), (3) your CoW. If your CoW doesn't beat PagedAttention prefix sharing, you have no paper. The delta must come from the non-KV state domains (RNG, workspace, retrieval index) where PagedAttention doesn't help.

---

## 4. Prior Art a Hostile Reviewer Will Weaponize

### 4.1 vLLM PagedAttention (SOSP'23)

- **Attack:** "This is PagedAttention with a fork() wrapper. PagedAttention already shares prefix pages across requests via reference-counted page tables. Your 'CoW' is literally what they do."
- **Mechanism delta:** PagedAttention shares prefix pages across *independent requests* that happen to share a prefix. We share across *causally linked branches* where the fork point, divergence tracking, and branch lifecycle are first-class primitives. PagedAttention has no concept of "branch A diverged from branch B at step t" — it has reference-counted pages, period.
- **Why reviewer won't buy it:** "Causal tracking is application-level metadata. The memory management mechanism is identical."
- **Defense:** The mechanism is NOT identical. PagedAttention never materializes a CoW page because requests don't modify shared prefix pages — they only append. In Branchable Replay, a branch can *re-execute from an earlier point with a different RNG seed*, which DOES modify KV-cache entries at positions < fork point. This requires true CoW fault handling, not just reference counting. Show the experiment: replay-from-midpoint with RNG perturbation generates new KV entries at existing positions, triggering CoW faults that PagedAttention cannot handle.

### 4.2 vAttention (ASPLOS'25)

- **Attack:** "vAttention already co-designs KV-cache management with CUDA VMM. You're using the same cuMemCreate/cuMemMap APIs. What's the architectural novelty beyond their work?"
- **Mechanism delta:** vAttention solves dynamic *single-request* KV growth without pre-allocation waste. We solve *multi-branch state aliasing* with selective CoW across heterogeneous state domains. vAttention's page table is per-request; ours is per-branch with parent pointers and divergence-aware materialization.
- **Why reviewer won't buy it:** "This is an incremental extension of vAttention to the multi-branch case."
- **Defense:** vAttention explicitly does not handle shared state across requests. Their page tables are independent. We introduce *aliased page tables* — multiple branches mapping the same physical pages with CoW semantics — which requires a new invalidation protocol when a branch writes to a shared page. This is architecturally distinct: vAttention = dynamic single-owner allocation; ours = multi-owner aliased allocation with fault-driven materialization.

### 4.3 SGLang RadixAttention (NeurIPS'24)

- **Attack:** "RadixAttention already implements a radix tree for prefix sharing with automatic reuse. Your fork() is just a radix tree insertion."
- **Mechanism delta:** RadixAttention is a *cache eviction and lookup* policy — it discovers sharing after the fact. Our fork is an *explicit runtime primitive* that guarantees sharing and controls divergence. RadixAttention cannot fork an agent's non-KV state (RNG, tool log, retrieval index). It also cannot *replay* — it only *reuses*.
- **Why reviewer won't buy it:** "The KV-sharing mechanism is the same radix-tree prefix match. The rest is application-level."
- **Defense:** Replay under controlled nondeterminism is fundamentally different from cache reuse. RadixAttention says "I've seen this prefix before, reuse the KV." We say "Fork this execution, perturb source X of nondeterminism, re-execute, and compare." The memory mechanism must support *live divergence tracking*, not just prefix matching. Plot: show a failure-attribution experiment where RadixAttention cannot distinguish between "the failure was caused by a bad tool response" vs. "the failure was caused by sampling variance" because it has no replay-with-perturbation primitive.

### 4.4 ChunkAttention (ASPLOS'24)

- **Attack:** "ChunkAttention's two-phase partition already handles shared vs. unique attention computation. Your fork-aware kernel is a special case."
- **Mechanism delta:** ChunkAttention partitions a *single attention computation* into shared-prefix and unique-suffix phases for throughput. Our fork-aware kernel must handle *N divergent branches with a common prefix and individually growing suffixes*, with dynamic CoW boundaries that shift as branches diverge.
- **Defense:** ChunkAttention's partition is static per-batch. Our partition is *dynamic per-branch-per-step* because the CoW boundary moves as branches accumulate divergent tokens. The kernel must check page ownership before every write, which ChunkAttention does not do.

### 4.5 rr (Record and Replay, ATC'17) / CRIU

- **Attack:** "Process-level record-replay (rr) and checkpoint-restore (CRIU) already solve this for CPU processes. You're just extending it to GPU. That's an engineering contribution, not an architectural one."
- **Mechanism delta:** rr records syscall results and nondeterministic instructions (rdtsc, futex) for single-threaded replay. GPU nondeterminism comes from fundamentally different sources: warp-level floating-point reduction order, memory coalescing patterns, and asynchronous kernel completion order. rr's recording mechanism (ptrace + seccomp) cannot observe GPU-side nondeterminism at all. CRIU cannot snapshot GPU memory (it punts on device memory entirely).
- **Defense:** The architectural gap is real and measurable. Benchmark CRIU on an LLM serving process: it will either (a) fail to capture GPU state, (b) require a full GPU memory dump (~80GB, ~25ms on H100), or (c) lose GPU-side nondeterminism state. Show that rr + CRIU cannot replay an LLM agent execution with causal fidelity — the replayed output diverges from the original because GPU nondeterminism is untracked.

### 4.6 Mooncake (FAST'25) / LMCache

- **Attack:** "Disaggregated KV-cache already handles multi-tier storage of attention state."
- **Defense:** Mooncake is about *where* to store KV; we're about *how to alias and fork* KV (and non-KV state). Orthogonal. We could use Mooncake as a storage backend for our snapshots. Not competing contributions.

### 4.7 ServerlessLLM (OSDI'24)

- **Attack:** "Model checkpointing for fast cold-start is solved."
- **Defense:** We checkpoint *agent execution state* (KV-cache + causal metadata), not model weights. Different granularity, different lifecycle, different access pattern.

---

## 5. The 72-Hour P0 Experiment

**Hardware:** 1× H100-SXM5 80GB. Single node is sufficient. Cross-vendor (MI300X) is nice-to-have but not P0.

**Workload:** 10 SWE-Bench-Verified trajectories, selected for length (>20 agent steps, >8K total context). Run a ReAct-style agent (Llama-3.1-70B or Qwen-2.5-72B) that makes tool calls (bash, file read/write, search). At each of 5 pre-selected decision points per trajectory, fork N ∈ {2, 4, 8, 16} branches with perturbed sampler temperature.

**Baselines:**
1. **Full re-run:** Re-execute from scratch to each fork point (no sharing)
2. **vLLM prefix sharing:** Use vLLM's PagedAttention to share prefix KV; clone non-KV state manually via CPU memcpy
3. **CRIU checkpoint:** Checkpoint the entire process at fork point, restore N times
4. **Your system:** Causal-state CoW with fork-aware attention

**Plots (4 figures, this is your §6 evaluation):**

1. **Fork latency vs. context length** (line chart, 4 baselines, x-axis: context tokens {2K, 4K, 8K, 16K, 32K}, y-axis: μs on log scale). Strong: your system < 200μs flat; full re-run scales linearly to 50ms+.

2. **Memory footprint vs. branch count** (line chart, x-axis: N branches, y-axis: GB). Strong: your system grows sub-linearly (< 1.5× base at N=16 from 8K prefix); full clone is 16×.

3. **GPU utilization during multi-branch decode** (bar chart, x-axis: N, y-axis: SM utilization %). Strong: > 75% at N=8 with batched fork-aware decode. Baseline: sequential single-branch < 30%.

4. **Failure attribution accuracy** (the §5 evaluation — but ASPLOS reviewers need ONE architecture-flavored version). Plot: % of injected failures correctly attributed, with and without deterministic replay, as a function of nondeterminism sources controlled. This shows the *causal fidelity* argument: if you don't control GPU nondeterminism, attribution accuracy drops.

**Strong numbers:** Fork < 100μs, memory < 2× at N=16, GPU util > 70%, attribution accuracy > 90% with all nondeterminism controlled.

**Weak numbers:** Fork > 1ms (reviewer says "just use memcpy"), memory > 5× at N=16 (reviewer says "CoW isn't working"), GPU util < 50% (reviewer says "batching doesn't help"), attribution < 70% (reviewer says "nondeterminism control doesn't matter").

---

## 6. The Strongest Hostile ASPLOS Attack

> *"The authors present Branchable Replay as a hardware-software co-design contribution, but I struggle to identify the architectural insight. The KV-cache CoW mechanism is a straightforward application of CUDA VMM APIs (cuMemCreate, cuMemMap, cuMemUnmap) that vAttention [ASPLOS'25] already demonstrated. The 'fork-aware attention kernel' is FlashAttention with a page-table indirection that ChunkAttention [ASPLOS'24] already explored for shared prefixes. The 'causal nondeterminism tracking' is interesting but is implemented entirely in the CUDA runtime wrapper — it requires no hardware support, no ISA changes, no microarchitectural modifications. Remove the agent motivation and what remains is: (1) page aliasing that CUDA already supports, (2) an attention kernel variant, and (3) a runtime nondeterminism logger. These are systems contributions, appropriate for OSDI or SOSP, but below the architectural novelty bar for ASPLOS. I recommend reject."*

**Defense:** The contribution is not any single mechanism but the **cross-domain CoW policy** that co-designs with the GPU memory hierarchy. We show (§4) that CUDA VMM's 64KB page granularity is wrong for 3 of 5 state domains (RNG state is 48 bytes; tool logs are variable-length strings; retrieval index pages are 2MB HNSW nodes). The policy engine must map heterogeneous application-state domains onto fixed-granularity hardware pages with domain-specific CoW semantics — aliasing RNG is a register-level copy, aliasing KV is page-level CoW, aliasing retrieval indexes is segment-level snapshot. This cross-domain mapping problem is exactly the kind of hardware-software abstraction mismatch that ASPLOS exists to address. Furthermore, our evaluation (§6) shows that the naive "use CUDA VMM for everything" approach wastes 3.2× memory due to internal fragmentation on small-state domains, while our policy engine reduces this to 1.1× — a result that depends on understanding the hardware's page-table structure, not just calling APIs.

*Is this defense strong enough? Honestly, it's shaky.* A determined reviewer will respond: "Internal fragmentation of small objects in 64KB pages is a known problem with trivial solutions (pack small objects into a single page, use a slab allocator). This is not an architectural insight." You need the nondeterminism-control angle to be genuinely novel, and you need hardware measurements showing that existing deterministic-CUDA modes are insufficient (too slow) while your selective recording is both fast and causally faithful.

---

## 7. Honest Verdict

**Probability: 25–30%.**

This is a strong *systems* paper trying to dress as an *architecture* paper. The core challenge: every individual mechanism (KV-page aliasing, prefix-aware attention, checkpoint/restore, nondeterminism recording) exists in isolation. The novelty is the *composition* — but ASPLOS reviewers notoriously undervalue composition. They want one sharp architectural insight, not five composed mechanisms.

**Top 2 things that must be true for it to clear bar:**

1. **The cross-domain CoW policy must demonstrably require hardware-awareness that isn't trivially achievable with existing APIs.** If a reviewer can write the same policy using only public CUDA VMM calls with a slab allocator for small objects, the paper is dead. You need to show a case where the hardware's page-table behavior creates a non-obvious interaction — e.g., TLB pressure from aliased pages causing performance cliffs, or L2 cache contention between branches reading shared prefix pages that requires branch-scheduling awareness. The defense must be "you can't write this policy without understanding the hardware," not "we wrote a clever runtime."

2. **The GPU nondeterminism tracking must expose a real, previously uncharacterized hardware behavior.** If you can show that (a) GPU attention kernel nondeterminism follows a *structured* pattern (e.g., the divergence is bounded, or it's deterministic per warp-schedule), and (b) this structure enables efficient recording (e.g., you only need to record O(1) bits per kernel launch, not the full output), that's an architectural characterization result that ASPLOS values. If the recording is just "save the output tensor and diff it," there's no architecture insight.

**Without both of these, the paper goes to OSDI/SOSP (where it'd be competitive at 40-50%) or NSDI/EuroSys (where it'd be strong at 55-65%).** ASPLOS is the wrong venue unless you can nail the hardware-awareness angle. The safest landing would be to target OSDI'26 and call it a runtime/systems paper, or to invest 4-6 months in gem5/RTL simulation of actual ISA extensions (option (d)) and target ASPLOS with a genuinely architectural paper.
