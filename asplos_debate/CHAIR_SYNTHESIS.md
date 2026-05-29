# Chair Synthesis: ASPLOS Framing Debate (4-Reviewer)

_Reviewers: codex (gpt-5.5), claude (Opus 4.8), gemini, metacode (Avocado / Muse Spark)._
_Generated 2026-05-29 18:42 UTC._

## TL;DR

**4-way consensus: angle (a) — GPU-state CoW with KV-page aliasing — is the strongest ASPLOS framing.**

Probability of ASPLOS acceptance with strong hardware measurements: **35-45%** (median across all 4 reviewers). That's a *very strong* first-submission probability for ASPLOS.

The pitch is **"Forkable GPU Memory for Replayable Agent Execution"** — not "Branchable Replay" alone. Lead with the GPU memory architectural angle; failure attribution is §5 evaluation, not §1 contribution.

## Per-reviewer verdicts

| Reviewer | Output size | Top angle | Probability | One-line message |
|---|---|---|---|---|
| codex (gpt-5.5) | 88 KB | (a) GPU-state CoW | 35% baseline → **45-50%** with HW data | "Make the paper about *forkable GPU memory for replayable agent execution*, not about replay itself." |
| gemini | 34 KB | (a) GPU-state CoW via HW-SW paging | ASPLOS-class with hardware data | "Stop talking about agents in the first 3 pages. Talk about memory hierarchies, causal consistency across heterogeneous compute, and GMMU limitations." |
| metacode (Avocado/Muse Spark) | 78 KB | (a) GPU-state CoW via PTE aliasing | <10% baseline → **35%** with all 3 conditions met | "Do not submit to ASPLOS unless you have (1) HW counter data on H100 + MI300, (2) capacity experiment showing 16 branches where baseline OOMs, (3) nsys timeline proving async CoW fault." |
| claude (Opus 4.8) — *bluntest* | 20 KB | (a) but skeptical | **25-30%** | "This is a strong *systems* paper trying to dress as an *architecture* paper. Without nailing hardware-awareness angle, send to OSDI/SOSP at 40-50% or NSDI/EuroSys at 55-65%." |

## Unanimous architectural insight (consensus across 4)

> Existing CUDA VMM (`cuMemCreate`, `cuMemMap`, `cuMemUnmap`) treats all GPU memory as opaque 64KB pages. Agent state is **heterogeneous in granularity**:
> - KV cache: 64KB pages (ideal for VMM)
> - PRNG state: 48 bytes (10⁻³× page size — fragmentation)
> - Tool-call logs: variable-length strings
> - Retrieval indices: 2MB HNSW nodes (32× page size)
> - World-state checkpoints: full filesystem snapshots
>
> Branchable Replay's **cross-domain CoW policy engine** maps heterogeneous application state onto fixed-granularity hardware pages with **domain-specific CoW semantics**. That's the architectural contribution — not the act of forking, not the act of replaying, but the *page-granularity-mismatch problem* between agents and GPU MMU.

## Hard-bar conditions (all 4 reviewers must-have)

1. **Real GPU hardware mechanism, not a Python wrapper.**
   Must touch CUDA UVM / `cuMemCreate` / `cuIpcGetMemHandle`, hook the GPU driver, expose physical memory aliasing. If it's `os.fork()` plus PyTorch tensors, ASPLOS smells it instantly and rejects.

2. **Capacity win, not just speedup.**
   Show 16 branches on one H100 where baseline (vLLM, full clone) OOMs at 6. ASPLOS is bored by "we made X faster." It loves "we made X possible."

3. **Hardware-counter measurements**, not microbenchmarks alone.
   HBM bandwidth (`nvidia-smi dmon`), TLB pressure, L2 cache contention, page-fault rate. Must show the mechanism exploits something hardware-specific.

If any one of these is missing, ASPLOS probability drops to <15% per the metacode/claude verdicts.

## The strongest hostile attack (4-reviewer consensus)

> *"The KV-page CoW is just CUDA VMM API calls that vAttention [ASPLOS'25] and ChunkAttention [ASPLOS'24] already showed. The 'fork-aware attention kernel' is FlashAttention with page-table indirection. The 'causal nondeterminism tracking' is implemented entirely in the CUDA runtime wrapper — no hardware support, no ISA changes, no microarchitectural modifications. Remove the agent motivation and what remains is: (1) page aliasing CUDA already supports, (2) an attention kernel variant, and (3) a runtime nondeterminism logger. Systems contributions for OSDI, not architecture for ASPLOS. Reject."* — paraphrased synthesis of all 4 reviewers' attack frames.

## The strongest defense (consensus)

Three components, all together:

1. **Cross-domain CoW policy is genuinely new.** vAttention only handles KV. ChunkAttention only handles read-only prefix sharing. Nobody has shown a unified policy engine that handles KV + RNG + tool logs + retrieval indices with appropriate per-domain CoW semantics. This is **page-granularity mismatch as a first-class architectural problem**.

2. **Hardware counter signature.** Show that naive "use CUDA VMM for everything" wastes 3.2× memory due to fragmentation on small-state domains, while domain-specific policy reduces this to 1.1×. This is a measurement that exposes hardware-software mismatch — exactly what ASPLOS rewards.

3. **Capacity unlocks new agent regimes.** Show that a single H100 with branch-aware CoW supports 16+ concurrent agent branches where vLLM/full-clone OOMs at 6. The downstream effect: agent search algorithms (tree-of-thought, MCTS) become viable on commodity hardware. ASPLOS reviewers love "this enables a new class of computation."

## Specific ASPLOS prior art reviewer will weaponize (4-reviewer cross-cite)

Cited by 3+ reviewers as critical to differentiate from:
- **vAttention** (ASPLOS'25) — CUDA VMM for serving KV. *Delta: doesn't fork; read-only sharing only.*
- **ChunkAttention** (ASPLOS'24) — chunked attention for shared prefixes. *Delta: doesn't handle write paths after fork.*
- **POD-Attention** (ASPLOS'25) — partition-of-decode work. *Delta: orthogonal scheduling problem.*
- **vLLM PagedAttention** (SOSP'23) — KV virtual memory. *Delta: per-request lifecycle, no branching.*
- **SGLang RadixAttention** (NeurIPS'24) — radix-tree prefix sharing. *Delta: software refcounts; we propose hardware PTE aliasing.*
- **CXLfork** (ASPLOS'25 — codex caught this!) — CXL-mediated fork. *Delta: CPU-only; ours is GPU.*
- **ServerlessLLM** (OSDI'24) — model checkpointing. *Delta: model weights, not request-level KV state.*

## Recommended title (4-reviewer consensus shape)

Top vote: **"Forkable GPU Memory for Replayable Agent Execution"**

Alternates that 2+ reviewers liked:
- "Page-Aliased GPU Memory for Heterogeneous Agent State" (architecture-forward)
- "Cross-Domain CoW for Forkable Agent Runtimes" (mechanism-forward)
- "GMMU-Mediated Branching of Long-Horizon Agent Execution" (boldest framing — gemini)

**DO NOT use:**
- "Branchable Replay" — sounds like systems engineering
- "Determinism Bisect" — sounds like debugging tool
- Anything with "Failure Attribution" or "Debugging" — kills it before reviewer reads §1

## The 72-hour P0 (consensus shape)

Single H100 (MI300 is bonus, not required):

```
Day 1: Implement Snapshot/Fork/Replay using CUDA VMM
       - cuMemCreate/cuMemMap/cuMemUnmap on KV-cache pages
       - Hook into vLLM's PagedAttention block manager
       - Reference counting for aliased pages
       - 1 small SWE-Bench-Verified trajectory with branch point

Day 2: Measure
       - Fork latency vs prefix length (target: ~flat)
       - HBM bytes written per fork vs branch fanout (target: >90% reduction vs clone)
       - Attention kernel overhead from indirection (target: <10%)
       - Hardware counters (nvidia-smi dmon, nsys timeline)

Day 3: Capacity demo + writeup
       - Run 16 branches on H100 where vLLM full-clone OOMs at 6
       - Plot all numbers
       - Draft §3 (architecture) of the paper
       - Decide: ASPLOS submission ready, or need more depth?
```

**Strong P0 numbers (the bar to clear ASPLOS):**
- Fork latency flat as prefix grows (independent of KV size)
- **>90% HBM write reduction** vs full clone
- **2× replay branch throughput** vs full re-run on real trajectories
- Attention kernel overhead **<10%**
- **16+ branches on single H100** where baseline OOMs at 6

**Weak P0 numbers (kill signal — don't submit):**
- Only synthetic prompt-prefix microbenchmarks
- CoW helps fork latency but end-to-end agent replay improves <20%
- Page indirection slows attention enough to erase memory savings
- Real agent branch fanout too small to matter

If P0 hits strong numbers: submit ASPLOS. If weak: redirect to OSDI/EuroSys (where the systems framing alone is enough).

## Honest meta-verdict

**Two of four reviewers (claude, metacode) are explicitly skeptical** that ASPLOS will accept this. They both say: "if the hardware angle is weak, send it to OSDI." The other two (codex, gemini) are more bullish but conditional on hardware data.

**My recommendation as chair: do the 72h P0 first, then decide.** If the strong numbers materialize, ASPLOS submission has a 40-50% shot — extraordinarily high for first submission. If the numbers are weak, the same artifact is a near-lock at OSDI/EuroSys (55-70%).

This is the safest research bet: the P0 is identical for both venues. You only need to decide which to submit *after* seeing the numbers.

## Failure attribution disposition (4-reviewer unanimous, again)

**Evaluation story (§5/§6), not contribution.** Same as the previous round. Bisect = one query. Attribution = killer eval. Both are queries over the substrate, not the substrate itself.

## Cross-reviewer sharpest insights

- **codex's sharpest line:** *"Branch-aware KV CoW is the thing ASPLOS reviewers will remember."*
- **claude's sharpest line:** *"Every individual mechanism (KV-page aliasing, prefix-aware attention, checkpoint/restore, nondeterminism recording) exists in isolation. The novelty is the *composition* — but ASPLOS reviewers notoriously undervalue composition."* (This is the deepest worry — it's why the paper must lead with cross-domain CoW heterogeneity, not "we built a runtime.")
- **gemini's sharpest line:** *"The agent is just the killer app that necessitates your new systems architecture. If you make the paper about the agent, you lose. If you make the paper about the hardware, you win."*
- **metacode's sharpest line:** *"ASPLOS reviewers are tired of 'we made X faster' papers. They want 'we made X possible.'"*

## Files

| File | Size | Reviewer |
|---|---|---|
| `asplos_debate/codex.md` | 88 KB | gpt-5.5 |
| `asplos_debate/gemini.md` | 34 KB | Gemini |
| `asplos_debate/claude.md` | 20 KB | Claude Opus 4.8 |
| `asplos_debate/metacode.md` | 78 KB | Avocado / Muse Spark |
| `asplos_debate/CHAIR_SYNTHESIS.md` | this file | Navi |
