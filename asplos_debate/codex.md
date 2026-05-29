Codex CLI at Meta (https://fburl.com/codex.cli.users)
Using Codex Plugboard v2 passthrough
Installing privacylib@claude-templates for preset llm_rules_on (NOT(GK 'claude_code_llm_rules_disabled' failed))
Warning: failed to run agent-market for plugins 'privacylib': No such file or directory (os error 2)

🥑 Start using Avocado/MetaCode today and contribute to Muse Spark 🥑
Help us improve Avocado by using it for your daily workflows for the next 3-4 weeks. Learn more: https://fburl.com/workplace/5v9ba122

Reading additional input from stdin...
OpenAI Codex v0.133.0
--------
workdir: /Users/dengcchi/public_agent_infra_research_engagement/asplos_debate
model: gpt-5.5
provider: responses
approval: never
sandbox: danger-full-access
reasoning effort: none
reasoning summaries: none
session id: 019e74fa-8711-71c0-927a-44e315464f90
--------
user
You are a hostile ASPLOS reviewer. ASPLOS is the top target — more prestigious than MLSys, slightly less brutal than OSDI/SOSP. The bar: architectural support for programming languages and operating systems. Reviewers reward hardware-software co-design, memory/cache architecture, GPU systems, scheduling at the architecture/runtime boundary. They reject pure-systems papers (those go to OSDI) and pure-ML-systems papers (those go to MLSys).

CONTEXT: Our 4-reviewer committee just unanimously ranked Framing B as the best framing for our DET_8 work:

> **Branchable Replay: Controlled Re-Execution for Long-Horizon Autonomous Agents**
>
> A runtime that lets you re-execute arbitrary subsequences of an agent's causal stack (sampler RNG, kernel-batch nondeterminism, tool RPC, retrieval index, world state) under controlled nondeterminism. Three primitives: Snapshot, Fork (CoW), Replay. Failure attribution is the §5 evaluation, not the contribution.

YOUR TASK: Make this paper land at ASPLOS specifically. You must answer:

## 1. ASPLOS-specific framing
What is the SHARPEST ARCHITECTURE/SYSTEMS angle on Branchable Replay that fits ASPLOS culture (not OSDI culture)? Pick ONE of:
   (a) GPU-state CoW: copy-on-write of KV-cache + page-table aliasing as a hardware-software co-design problem; the architectural contribution is a new way to alias attention KV pages between forked agent branches
   (b) Decode-time speculation rebound: every fork creates a new speculative-decoding branch; the architectural contribution is a scheduler that exploits idle decoder slots between agent steps
   (c) Memory-tiered checkpoint: HBM/DRAM/NVMe tiering of agent snapshots with hardware-aware migration policy
   (d) Cross-layer interposition ISA: a small set of architectural primitives (snapshot insn, fork insn, replay insn) that systems above can compose
   (e) Some other angle the user hasn't named

Justify with specific ASPLOS prior art (recent acceptances) — not OSDI/SOSP papers.

## 2. The architectural contribution
ASPLOS reviewers will ask "what's the architectural insight?" Answer this in ONE paragraph. Cannot be "we built a system." Must identify the *hardware/architecture mechanism* that Branchable Replay exposes or exploits.

## 3. Workload characterization (ASPLOS demands this)
What HARDWARE-LEVEL measurements show this matters?
   - Memory bandwidth saved by CoW vs full clone
   - GPU utilization during fork
   - Cache miss rate during cross-branch attention computation
   - Energy/$ per replayed branch
Specify the exact metrics + how to measure them on H100/H200/MI300.

## 4. Specific ASPLOS prior art reviewer will weaponize
List 5+ papers a hostile ASPLOS reviewer will cite as "this is just X". For each:
   - What X is
   - Why our work is different (mechanism delta)
   - Why the reviewer might not buy our delta
   - The strongest defense

Examples to consider:
   - vLLM PagedAttention (SOSP'23) — KV management
   - SGLang RadixAttention (NeurIPS'24) — prefix sharing
   - FlashAttention/FlashAttention-2/3 — kernel design
   - Mooncake (FAST'25) — disaggregated KV
   - LMCache — KV reuse layer
   - ChunkAttention (ASPLOS'24) — chunked attention
   - ServerlessLLM (OSDI'24) — model checkpointing
   - LooPIN (ASPLOS'24) / Helix — agent-related
   - rr (ATC'17) / Mozilla rr — process replay
   - CRIU — checkpoint/restore
   - GPU CoW papers from ASPLOS/MICRO/HPCA last 3 years

## 5. The 72-hour P0 (architecture-flavored)
Specify the experiment that would convince an ASPLOS reviewer the paper is real:
   - What hardware (H100? MI300? both for cross-vendor?)
   - What workload (SWE-Bench-Verified trajectories?)
   - What baseline (full re-run? CRIU? rr? naive checkpoint?)
   - What metric to plot
   - What number would be "strong" vs "weak"

## 6. The strongest hostile ASPLOS attack
Pretend you are the worst possible ASPLOS reviewer. What's the meanest, most likely-to-kill attack? Give it as a single quoted reviewer comment, then provide our defense.

## 7. Honest verdict
Will Framing B + your sharpest ASPLOS angle land at ASPLOS? Give a probability (0-100%) and the top 2 things that must be true for it to clear bar.

OPTIMIZE FOR:
- Specific architecture insight (not just systems engineering)
- Quantifiable hardware-level measurements
- Differentiation from very recent ASPLOS prior art

Be brutally critical. Length: 2500-4000 words structured Markdown.
hook: SessionStart
hook: SessionStart
hook: SessionStart Completed
hook: SessionStart Completed
hook: UserPromptSubmit
hook: UserPromptSubmit Completed
codex
I’ll ground this in actual architecture-adjacent prior art rather than treating ASPLOS as a generic systems venue. I’m going to check recent paper details and then give the hostile framing directly.
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
codex
I’m seeing the likely weaponized comparison set cluster around KV-cache memory virtualization and prefix sharing, not around process replay. That points away from a broad “Snapshot/Fork/Replay runtime” pitch and toward a GPU memory architecture pitch.
mcp: meta_core/knowledge_load started
mcp: meta_core/knowledge_load (failed)
exec
/bin/zsh -lc "python3 - <<'PY'
import urllib.request
urls=['https://www.asplos-conference.org/asplos2024/main-program/abstracts/index.html','https://www.asplos-conference.org/asplos2025/program/']
for u in urls:
    print('URL',u)
    try:
        data=urllib.request.urlopen(u,timeout=10).read(200000).decode('utf-8','ignore')
        print(data[:2000])
    except Exception as e: print('ERR',e)
PY" in /Users/dengcchi/public_agent_infra_research_engagement/asplos_debate
 succeeded in 2561ms:
URL https://www.asplos-conference.org/asplos2024/main-program/abstracts/index.html
<!DOCTYPE html>
<html lang="en-US" class="no-js no-svg">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="profile" href="https://gmpg.org/xfn/11">

<script>(function(html){html.className = html.className.replace(/\bno-js\b/,'js')})(document.documentElement);</script>
<title>Paper Abstracts &#8211; ASPLOS 2024                </title>
<meta name='robots' content='max-image-preview:large' />
<link rel='dns-prefetch' href='https://use.fontawesome.com/' />
<link rel="alternate" type="application/rss+xml" title="ASPLOS 2024                 &raquo; Feed" href="https://www.asplos-conference.org/feed/" />
<link rel="alternate" type="application/rss+xml" title="ASPLOS 2024                 &raquo; Comments Feed" href="https://www.asplos-conference.org/comments/feed/" />
<script>
window._wpemojiSettings = {"baseUrl":"https:\/\/s.w.org\/images\/core\/emoji\/15.0.3\/72x72\/","ext":".png","svgUrl":"https:\/\/s.w.org\/images\/core\/emoji\/15.0.3\/svg\/","svgExt":".svg","source":{"concatemoji":"https:\/\/www.asplos-conference.org\/wp-includes\/js\/wp-emoji-release.min.js?ver=6.5.4"}};
/*! This file is auto-generated */
!function(i,n){var o,s,e;function c(e){try{var t={supportTests:e,timestamp:(new Date).valueOf()};sessionStorage.setItem(o,JSON.stringify(t))}catch(e){}}function p(e,t,n){e.clearRect(0,0,e.canvas.width,e.canvas.height),e.fillText(t,0,0);var t=new Uint32Array(e.getImageData(0,0,e.canvas.width,e.canvas.height).data),r=(e.clearRect(0,0,e.canvas.width,e.canvas.height),e.fillText(n,0,0),new Uint32Array(e.getImageData(0,0,e.canvas.width,e.canvas.height).data));return t.every(function(e,t){return e===r[t]})}function u(e,t,n){switch(t){case"flag":return n(e,"\ud83c\udff3\ufe0f\u200d\u26a7\ufe0f","\ud83c\udff3\ufe0f\u200b\u26a7\ufe0f")?!1:!n(e,"\ud83c\uddfa\ud83c\uddf3","\ud83c\uddfa\u200b\ud83c\uddf3")&&!n(e,"\ud83c\udff4\udb40\udc67\udb40\udc62\udb40\udc65\udb40\udc6e\udb40\udc67\udb40\udc7f","\ud83c\udff4\u200b\udb
URL https://www.asplos-conference.org/asplos2025/program/
<!DOCTYPE html>
<html lang="en-US" class="no-js no-svg">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="profile" href="https://gmpg.org/xfn/11">

<script>(function(html){html.className = html.className.replace(/\bno-js\b/,'js')})(document.documentElement);</script>
<title>Program &#8211; ASPLOS 2026</title>
<meta name='robots' content='max-image-preview:large' />
<link rel='dns-prefetch' href='https://use.fontawesome.com/' />
<link rel="alternate" type="application/rss+xml" title="ASPLOS 2026 &raquo; Feed" href="https://www.asplos-conference.org/feed/" />
<link rel="alternate" type="application/rss+xml" title="ASPLOS 2026 &raquo; Comments Feed" href="https://www.asplos-conference.org/comments/feed/" />
<link rel="alternate" title="oEmbed (JSON)" type="application/json+oembed" href="https://www.asplos-conference.org/wp-json/oembed/1.0/embed?url=https%3A%2F%2Fwww.asplos-conference.org%2Fasplos2026%2Fprogram%2F" />
<link rel="alternate" title="oEmbed (XML)" type="text/xml+oembed" href="https://www.asplos-conference.org/wp-json/oembed/1.0/embed?url=https%3A%2F%2Fwww.asplos-conference.org%2Fasplos2026%2Fprogram%2F&#038;format=xml" />
<style id='wp-img-auto-sizes-contain-inline-css'>
img:is([sizes=auto i],[sizes^="auto," i]){contain-intrinsic-size:3000px 1500px}
/*# sourceURL=wp-img-auto-sizes-contain-inline-css */
</style>
<style id='wp-emoji-styles-inline-css'>

	img.wp-smiley, img.emoji {
		display: inline !important;
		border: none !important;
		box-shadow: none !important;
		height: 1em !important;
		width: 1em !important;
		margin: 0 0.07em !important;
		vertical-align: -0.1em !important;
		background: none !important;
		padding: 0 !important;
	}
/*# sourceURL=wp-emoji-styles-inline-css */
</style>
<link rel='stylesheet' id='wp-block-library-css' href='../../asplos2026/wp-includes/css/dist/block-library/style.min.css%3Fver=6.9.4.css' media='all' />

<style id='wp-block-heading-inline-css'>
h1:where(.wp

hook: PostToolUse
hook: PostToolUse Completed
exec
/bin/zsh -lc "python3 - <<'PY'
import urllib.request, re, html
u='https://www.asplos-conference.org/asplos2024/main-program/abstracts/index.html'
s=urllib.request.urlopen(u,timeout=20).read().decode('utf-8','ignore')
for term in ['ChunkAttention','LooPIN','Helix','GPU','LLM','KV','attention','serverless']:
 print('\\nTERM',term)
 for m in re.finditer(term,s,re.I):
  start=max(0,m.start()-300); end=min(len(s),m.end()+600)
  txt=re.sub('<["'^>]+>'"',' ',s[start:end])
  txt=html.unescape(re.sub('\\s+',' ',txt))
  print(txt[:1000]); break
PY" in /Users/dengcchi/public_agent_infra_research_engagement/asplos_debate
hook: PostToolUse
hook: PostToolUse Completed
 succeeded in 908ms:

TERM ChunkAttention

TERM LooPIN

TERM Helix

TERM GPU
as-inline-color has-primary-color"> Session 1B: Optimizing ML Communication (Location: Grande C) 12:00 PDT – 12:15 PDT TCCL: Discovering Better Communication Paths for PCIe GPU Clusters Heehoon Kim, Junyeol Ryu, and Jaejin Lee (Seoul National University) Abstract: Exploiting parallelism to train deep learning models requires GPUs to cooperate through collective communication primitives. While systems like DGX, equipped with proprietary interconnects, have been extensively studied, the systems where GPUs mainly communicate through PCIe have received limited attention. This paper introduces TCCL, a collective communication library designed explicitly for such s

TERM LLM
span> ;Peng Sun and Xingcheng Zhang (Shanghai AI Lab) ;Chao Yang (Peking University) Abstract: Efficiently training large language models (LLMs) necessitates the adoption of hybrid parallel methods, integrating multiple communications collectives within distributed partitioned graphs. Overcoming communication bottlenecks is crucial and is often achieved through communication and computation overlaps. However, existing overlap methodologies tend to lean towards either fine-grained kernel fusion or limited operation scheduling, constraining performance optimization in heterogeneous training environments. This paper introduces Centauri, an innovative framework that encompasses comprehensive communication partitioning and hierarchical s

TERM KV
nt-style: italic;">(Georgia Tech) ;Jongse Park (KAIST) Abstract: Modern transformer-based Large Language Models (LLMs) are constructed with a series of decoder blocks. Each block comprises three key components: (1) QKV generation, (2) multi-head attention, and (3) feed-forward networks. In batched processing, QKV generation and feed-forward networks involve compute-intensive matrix-matrix multiplications (GEMM), while multi-head attention requires bandwidth-heavy matrix-vector multiplications (GEMV). Machine learning accelerators like TPUs or NPUs are proficient in handling GEMM but are less efficient for GEMV computations. Conversely, Processing-in-Memory (PIM) technology is tailored for efficient GEMV computation, while it lacks the computational power to handle GEMM effectively. Inspired by this insight,

TERM attention
 Exploiting parallelism to train deep learning models requires GPUs to cooperate through collective communication primitives. While systems like DGX, equipped with proprietary interconnects, have been extensively studied, the systems where GPUs mainly communicate through PCIe have received limited attention. This paper introduces TCCL, a collective communication library designed explicitly for such systems. TCCL has three components: a profiler for multi-transfer performance measurement, a pathfinder to discover optimal communication paths, and a modified runtime of NCCL to utilize the identified paths. The focus is on ring-based collective communication algorithms that apply to popular communication operations in deep learning, such as AllReduce and AllGather. The evaluation results of TCCL on three different PCIe-dependent GPU clusters show that TCCL outperforms (up to ×2.07) the state-of-the-

TERM serverless
> Abstract: Software-based fault isolation (SFI) is a longstanding technique that allows isolation of one or more processes from each other with minimal or no use of hardware protection mechanisms. The demand for SFI systems has been increasing due to the advent of cloud and serverless computing, which require systems to run untrusted code with low latency and low context switch times. SFI systems must optimize for a combination of performance, trusted code base (TCB) size, scalability, and implementation complexity. With the rise of ARM64 in both cloud and personal computers, we revisit classic SFI in the context of ARM64 and present a new multi-sandbox SFI scheme that is practical to implement, efficient, and maintains a small TCB. Our technique, called Lightweight Fault Isolation (LFI), supports tens of thousands of 4GiB sandboxes in a single address space and does full 

mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
exec
/bin/zsh -lc "python3 - <<'PY'
import urllib.request,re,html
for year,path in [(2024,'asplos2024/main-program/abstracts/index.html'),(2025,'asplos2025/')]:
 u=f'https://www.asplos-conference.org/{path}'
 try: s=urllib.request.urlopen(u,timeout=20).read().decode('utf-8','ignore')
 except Exception as e: print(year,e); continue
 print('YEAR',year,'len',len(s))
 # strip tags into lines around Abstract title phrases
 text=html.unescape(re.sub('<["'^>]+>'"','\\n',s))
 lines=[re.sub('\\s+',' ',l).strip() for l in text.splitlines()]
 lines=[l for l in lines if l]
 for kw in ['Large Language','LLM','KV','GPU','checkpoint','memory','attention','agent','PIM','CXL','serverless','speculative']:
  hits=[l for l in lines if kw.lower() in l.lower()]
  print('\\n',kw, len(hits))
  for h in hits[:10]: print(' ',h[:220])
PY" in /Users/dengcchi/public_agent_infra_research_engagement/asplos_debate
 succeeded in 1520ms:
YEAR 2024 len 484934

 Large Language 13
  Efficiently training large language models (LLMs) necessitates the adoption of hybrid parallel methods, integrating multiple communications collectives within distributed partitioned graphs. Overcoming communication bott
  Large Language Models increasingly rely on distributed techniques for their training and inference. These techniques require communication across devices which can reduce scaling efficiency as the number of devices incre
  SpecInfer: Accelerating Large Language Model Serving with Tree-based Speculative Inference and Verification
  This paper introduces SpecInfer, a system that accelerates generative large language model (LLM) serving with tree-based speculative inference and verification. The key idea behind SpecInfer is leveraging small speculati
  SpotServe: Serving Generative Large Language Models on Preemptible Instances
  The high computational and memory requirements of generative large language models (LLMs) make it challenging to serve them cheaply. This paper aims to reduce the monetary cost for serving LLMs by leveraging preemptible 
  Recent innovation in large language models (LLMs), and their myriad use cases have rapidly driven up the compute demand for datacenter GPUs. Several cloud providers and other enterprises plan to substantially grow their 
  Generative large language models’ (LLMs) inference suffers from inefficiency because of the token dependency brought by autoregressive decoding. Recently, speculative inference has been proposed to alleviate this problem
  Modern transformer-based Large Language Models (LLMs) are constructed with a series of decoder blocks. Each block comprises three key components: (1) QKV generation, (2) multi-head attention, and (3) feed-forward network
  Large-scale deep neural networks (DNNs), such as large language models (LLMs), have revolutionized the artificial intelligence (AI) field and become increasingly popular. However, training or fine-tuning such models requ

 LLM 15
  Efficiently training large language models (LLMs) necessitates the adoption of hybrid parallel methods, integrating multiple communications collectives within distributed partitioned graphs. Overcoming communication bott
  This paper introduces SpecInfer, a system that accelerates generative large language model (LLM) serving with tree-based speculative inference and verification. The key idea behind SpecInfer is leveraging small speculati
  ExeGPT: Constraint-Aware Resource Scheduling for LLM Inference
  This paper presents ExeGPT, a distributed system designed for constraint-aware LLM inference. ExeGPT finds and runs with an optimal execution schedule to maximize inference throughput while satisfying a given latency con
  The high computational and memory requirements of generative large language models (LLMs) make it challenging to serve them cheaply. This paper aims to reduce the monetary cost for serving LLMs by leveraging preemptible 
  Characterizing Power Management Opportunities for LLMs in the Cloud
  Recent innovation in large language models (LLMs), and their myriad use cases have rapidly driven up the compute demand for datacenter GPUs. Several cloud providers and other enterprises plan to substantially grow their 
  Generative large language models’ (LLMs) inference suffers from inefficiency because of the token dependency brought by autoregressive decoding. Recently, speculative inference has been proposed to alleviate this problem
  NeuPIMs: NPU-PIM Heterogeneous Acceleration for Batched LLM Inferencing
  Modern transformer-based Large Language Models (LLMs) are constructed with a series of decoder blocks. Each block comprises three key components: (1) QKV generation, (2) multi-head attention, and (3) feed-forward network

 KV 2
  Modern transformer-based Large Language Models (LLMs) are constructed with a series of decoder blocks. Each block comprises three key components: (1) QKV generation, (2) multi-head attention, and (3) feed-forward network
  Today’s cloud platforms oﬀer large virtual machine (VM) instances with multiple virtual CPUs (vCPU) on manycore machines. These machines typically have a deep memory hierarchy to enhance communication between cores. Alth

 GPU 52
  TCCL: Discovering Better Communication Paths for PCIe GPU Clusters
  Exploiting parallelism to train deep learning models requires GPUs to cooperate through collective communication primitives. While systems like DGX, equipped with proprietary interconnects, have been extensively studied,
  Large Language Models increasingly rely on distributed techniques for their training and inference. These techniques require communication across devices which can reduce scaling efficiency as the number of devices incre
  A Journey of a 1,000 Kernels Begins with a Single Step: A Retrospective of Deep Learning on GPUs
  The high computational and memory requirements of generative large language models (LLMs) make it challenging to serve them cheaply. This paper aims to reduce the monetary cost for serving LLMs by leveraging preemptible 
  SoC-Cluster, a novel server architecture composed of massive mobile system-on-chips (SoCs), is gaining popularity in industrial edge computing due to its energy efficiency and compatibility with existing mobile applicati
  In-Network Aggregation (INA) offloads the gradient aggregation in distributed training (DT) onto programmable switches, where the switch memory could be allocated to jobs in either synchronous or statistical multiplexing
  RAP: Resource-aware Automated GPU Sharing for Multi-GPU Recommendation Model Training and Input Preprocessing
  Ensuring high-quality recommendations for newly onboarded users requires the continuous retraining of Deep Learning Recommendation Models (DLRMs) with freshly generated data. To serve the online DLRM retraining, existing
  This paper presents GSCore, a hardware acceleration unit that efficiently executes the rendering pipeline of 3D Gaussian Splatting with algorithmic optimizations. GSCore builds on the observations from an in-depth analys

 checkpoint 3
  MemSnap μCheckpoints: A Data Single Level Store for Fearless Persistence
  Single level stores (SLSes) have recently resurfaced as a system for persisting application data. SLSes like EROS, Aurora, and TreeSLS use application checkpointing to replace file-based APIs. These systems checkpoint at
  Recent years have seen an increase in the development of large deep learning (DL) models, which makes training efficiency crucial. Common practice is struggling with the trade-off between usability and performance. On on

 memory 95
  In the RISC-V ecosystem, custom instruction set architecture extensions (ISAX) are an energy-efficient and cost-effective way to accelerate modern embedded workloads. However, exploring different combinations of base cor
  Dataflow architectures are growing in popularity due to their potential to mitigate the challenges posed by the memory wall inherent to the Von Neumann architecture. At the same time, high-level synthesis (HLS) has demon
  Large Language Models increasingly rely on distributed techniques for their training and inference. These techniques require communication across devices which can reduce scaling efficiency as the number of devices incre
  As semiconductor power density is no longer constant with the technology process scaling down, we need different solutions if we are to continue scaling application performance. To this end, modern CPUs are integrating c
  Modern systems mitigate Rowhammer using victim refresh, which refreshes neighbours of an aggressor row when it encounters a specified number of activations. Unfortunately, complex attack patterns like Half-Double break v
  Modern C/C++ applications are susceptible to Non-Control Data Attacks, where an adversary attempts to exploit memory corruption vulnerabilities for security breaches such as privilege escalation, control-flow manipulatio
  With the end of Moore’s Law-based scaling, novel microarchitectural optimizations are being patented, researched, and implemented at an increasing rate. Previous research has examined recently published patents and paper
  Last-level cache side-channel attacks have been mostly demonstrated in highly-controlled, quiescent local environments. Hence, it is unclear whether such attacks are feasible in a production cloud environment. In the clo
  Session 2C: Memory Optimizations
  Most distributed graph analytics systems such as Gemini, Gluon, and SympleGraph support a computational model in which node properties are updated iteratively using properties of adjacent neighbors of those nodes. Howeve

 attention 9
  Exploiting parallelism to train deep learning models requires GPUs to cooperate through collective communication primitives. While systems like DGX, equipped with proprietary interconnects, have been extensively studied,
  Deoxyribonucleic Acid (DNA), with its ultra-high storage density and long durability, is a promising long-term archival storage medium and is attracting much attention today. A DNA storage system encodes and stores digit
  The Transformer-based generative model (TbGM), comprising summarization (Sum) and generation (Gen) stages, has demonstrated unprecedented generative performance across a wide range of applications. However, it also deman
  Modern transformer-based Large Language Models (LLMs) are constructed with a series of decoder blocks. Each block comprises three key components: (1) QKV generation, (2) multi-head attention, and (3) feed-forward network
  Video Transformers (VidTs) have reached the forefront of accuracy in various video understanding tasks. Despite their remarkable achievements, the processing requirements for a large number of video frames still present 
  With the ever increasing prevalence of neural networks and the upheaval from the language models, it is time to rethink neural acceleration. Up to this point, the broader research community, including ourselves, has disp
  This work is motivated by recent developments in Deep Neural Networks, particularly the Transformer architectures underlying applications such as ChatGPT, and the need for performing inference on mobile devices. Focusing
  Zero knowledge Neural Networks draw increasing attention for guaranteeing computation integrity and privacy of neural networks (NNs) based on zero-knowledge Succinct Non-interactive ARgument of Knowledge (zkSNARK) securi
  Accelerating end-to-end inference of transformer-based large language models (LLMs) is a critical component of AI services in datacenters. However, the diverse compute characteristics of LLMs’ end-to-end inference presen

 agent 3
  Simultaneous localization and mapping (SLAM) algorithms track an agent’s movements through an unknown environment. SLAM must be fast and accurate to avoid adverse effects such as motion sickness in AR/VR headsets and nav
  MulBERRY: Enabling Bit-Error Robustness for Energy-Efficient Multi-Agent Autonomous Systems
  The adoption of autonomous swarms, consisting of a multitude of unmanned aerial vehicles (UAVs), operating in a collaborative manner, has become prevalent in mainstream application domains for both military and civilian 

 PIM 13
  Session 6B: Processing-In-Memory (PIM) for ML
  AttAcc! Unleashing the Power of PIM for Batched Transformer-based Generative Model Inference
  The Transformer-based generative model (TbGM), comprising summarization (Sum) and generation (Gen) stages, has demonstrated unprecedented generative performance across a wide range of applications. However, it also deman
  SpecPIM: Accelerating Speculative Inference on PIM-Enabled System via Architecture-Dataflow Co-Exploration
  Generative large language models’ (LLMs) inference suffers from inefficiency because of the token dependency brought by autoregressive decoding. Recently, speculative inference has been proposed to alleviate this problem
  PIM-DL: Expanding the Applicability of Commodity DRAM-PIMs for Deep Learning via Algorithm-System Co-Optimization
  DRAM-based processing-in-memory (DRAM-PIM) has gained commercial prominence in recent years. However, their integration for deep learning acceleration poses inherent challenges. Existing DRAM-PIMs are limited in computat
  NeuPIMs: NPU-PIM Heterogeneous Acceleration for Batched LLM Inferencing
  Modern transformer-based Large Language Models (LLMs) are constructed with a series of decoder blocks. Each block comprises three key components: (1) QKV generation, (2) multi-head attention, and (3) feed-forward network
  IANUS: Integrated Accelerator based on NPU-PIM Unified Memory System

 CXL 1
  TAROT: A CXL SmartNIC-Based Defense Against Multi-bit Errors by Row-Hammer Attacks

 serverless 21
  Software-based fault isolation (SFI) is a longstanding technique that allows isolation of one or more processes from each other with minimal or no use of hardware protection mechanisms. The demand for SFI systems has bee
  Session 4B: Serverless Computing 1
  λFS:: A Scalable and Elastic Distributed File System Metadata Service using Serverless Functions
  FaaSMem: Improving Memory Efficiency of Serverless Computing with Memory Pool Architecture
  In serverless computing, an idle container is not recycled directly, in order to mitigate time-consuming cold container startup. These idle containers still occupy the memory, exasperating the memory shortage of today’s 
  CodeCrunch: Improving Serverless Performance via Function Compression and Cost-Aware Warmup Location Optimization
  Serverless computing has a critical problem of function cold starts. To minimize cold starts, state-of-the-art techniques predict function invocation times to warm them up. Warmed-up functions occupy space in memory and 
  RainbowCake: Mitigating Cold-starts in Serverless with Layer-wise Container Caching and Sharing
  Serverless computing has grown rapidly as a new cloud computing paradigm that promises ease-of-management, cost-efficiency, and auto-scaling by shipping functions via self-contained virtualized containers. Unfortunately,
  Flame: A Centralized Cache Controller for Serverless Computing

 speculative 5
  Recent developments in RDMA networks are leading to the trend of memory disaggregation. However, the performance of each compute node is still limited by the network, especially when it needs to perform a large number of
  SpecInfer: Accelerating Large Language Model Serving with Tree-based Speculative Inference and Verification
  This paper introduces SpecInfer, a system that accelerates generative large language model (LLM) serving with tree-based speculative inference and verification. The key idea behind SpecInfer is leveraging small speculati
  SpecPIM: Accelerating Speculative Inference on PIM-Enabled System via Architecture-Dataflow Co-Exploration
  Generative large language models’ (LLMs) inference suffers from inefficiency because of the token dependency brought by autoregressive decoding. Recently, speculative inference has been proposed to alleviate this problem
YEAR 2025 len 130962

 Large Language 0

 LLM 0

 KV 0

 GPU 0

 checkpoint 0

 memory 0

 attention 0

 agent 0

 PIM 0

 CXL 0

 serverless 0

 speculative 0

hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
exec
/bin/zsh -lc "python3 - <<'PY'
import urllib.request,re,html
for u in ['https://dblp.org/db/conf/asplos/asplos2025-1.html','https://dblp.org/db/conf/asplos/asplos2025-2.html','https://dblp.org/db/conf/asplos/asplos2025-3.html','https://dblp.org/db/conf/asplos/asplos2025-4.html']:
 print('URL',u)
 try: s=urllib.request.urlopen(u,timeout=20).read().decode('utf-8','ignore')
 except Exception as e: print('ERR',e); continue
 text=html.unescape(re.sub('<["'^>]+>'"','\\n',s))
 lines=[re.sub('\\s+',' ',l).strip() for l in text.splitlines()]
 for kw in ['LLM','Language','KV','GPU','PIM','CXL','checkpoint','FlashGen','Serverless','attention','speculative','agent']:
  hits=[l for l in lines if kw.lower() in l.lower()]
  if hits:
   print('\\n',kw)
   for h in hits[:20]: print(' ',h[:250])
PY" in /Users/dengcchi/public_agent_infra_research_engagement/asplos_debate
 succeeded in 17597ms:
URL https://dblp.org/db/conf/asplos/asplos2025-1.html

 LLM
  Fast On-device LLM Inference with NPUs.
  Medusa: Accelerating Serverless LLM Inference with Materialization.
  PipeLLM: Fast and Confidential Large Language Model Services with Speculative Pipelined Encryption.
  vAttention: Dynamic Memory Management for Serving LLMs without PagedAttention.

 Language
  {"@context": "http://schema.org","@type": "WebSite","url": "https://dblp.org","sameAs": ["https://dblp.uni-trier.de","https://dblp.dagstuhl.de","https://www.wikidata.org/entity/Q1224715","https://en.wikipedia.org/wiki/DBLP","https://bsky.app/profile/
  {"@context": "http://schema.org","@type": "Dataset","url": "https://dblp.org/xml/release","sameAs": ["https://dblp.uni-trier.de/xml/release","https://dblp.dagstuhl.de/xml/release"],"name": "dblp XML data dump","description": "The raw dblp metadata in
  Proceedings of the 30th ACM International Conference on Architectural Support for Programming Languages and Operating Systems, Volume 1, ASPLOS 2025, Rotterdam, The Netherlands, 30 March 2025 - 3 April 2025.
  Exo 2: Growing a Scheduling Language.
  Helix: Serving Large Language Models over Heterogeneous GPUs and Network via Max-Flow.
  PipeLLM: Fast and Confidential Large Language Model Services with Speculative Pipelined Encryption.

 GPU
  Accelerating Number Theoretic Transform with Multi-GPU Systems for Efficient Zero Knowledge Proof.
  ARC: Warp-level Adaptive Atomic Reduction in GPUs to Accelerate Differentiable Rendering.
  BatchZK: A Fully Pipelined GPU-Accelerated System for Batch Generation of Zero-Knowledge Proofs.
  Dilu: Enabling GPU Resourcing-on-Demand for Serverless DL Serving via Introspective Elasticity.
  Efficient Lossless Compression of Scientific Floating-Point Data on CPUs and GPUs.
  Forecasting GPU Performance for Deep Learning Training and Inference.
  Frugal: Efficient and Economic Embedding Model Training with Commodity GPUs.
  Helix: Serving Large Language Models over Heterogeneous GPUs and Network via Max-Flow.
  MoE-Lightning: High-Throughput MoE Inference on Memory-constrained GPUs.
  Optimizing Datalog for the GPU.

 CXL
  ByteFS: System Support for (CXL-based) Memory-Semantic Solid-State Drives.

 checkpoint
  PCcheck: Persistent Concurrent Checkpointing for ML.

 Serverless
  Dilu: Enabling GPU Resourcing-on-Demand for Serverless DL Serving via Introspective Elasticity.
  Medusa: Accelerating Serverless LLM Inference with Materialization.

 attention
  vAttention: Dynamic Memory Management for Serving LLMs without PagedAttention.

 speculative
  PipeLLM: Fast and Confidential Large Language Model Services with Speculative Pipelined Encryption.

 agent
  FleetIO: Managing Multi-Tenant Cloud Storage with Multi-Agent Reinforcement Learning.
URL https://dblp.org/db/conf/asplos/asplos2025-2.html

 LLM
  Accelerating LLM Serving for Multi-turn Dialogues with Efficient Resource Management.
  Aqua: Network-Accelerated Memory Offloading for LLMs in Scale-Up GPU Domains.
  COMET: Towards Practical W4A4KV4 LLMs Serving.
  Past-Future Scheduler for LLM Serving under SLA Guarantees.
  PICACHU: Plug-In CGRA Handling Upcoming Nonlinear Operations in LLMs.
  POD-Attention: Unlocking Full Prefill-Decode Overlap for Faster LLM Inference.
  TAPAS: Thermal- and Power-Aware Scheduling for LLM Inference in Cloud Platforms.
  Towards End-to-End Optimization of LLM-based Applications with Ayo.
  Vela: A Virtualized LLM Training System with GPU Direct RoCE.

 Language
  {"@context": "http://schema.org","@type": "WebSite","url": "https://dblp.org","sameAs": ["https://dblp.uni-trier.de","https://dblp.dagstuhl.de","https://www.wikidata.org/entity/Q1224715","https://en.wikipedia.org/wiki/DBLP","https://bsky.app/profile/
  {"@context": "http://schema.org","@type": "Dataset","url": "https://dblp.org/xml/release","sameAs": ["https://dblp.uni-trier.de/xml/release","https://dblp.dagstuhl.de/xml/release"],"name": "dblp XML data dump","description": "The raw dblp metadata in
  Proceedings of the 30th ACM International Conference on Architectural Support for Programming Languages and Operating Systems, Volume 2, ASPLOS 2025, Rotterdam, Netherlands, 30 March 2025 - 3 April 2025.
  FlexSP: Accelerating Large Language Model Training via Flexible Sequence Parallelism.
  KernelGPT: Enhanced Kernel Fuzzing via Large Language Models.
  PAPI: Exploiting Dynamic Parallelism in Large Language Model Decoding with a Processing-In-Memory-Enabled Computing System.
  PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference.

 KV
  COMET: Towards Practical W4A4KV4 LLMs Serving.
  HyperHammer: Breaking Free from KVM-Enforced Isolation.

 GPU
  Aqua: Network-Accelerated Memory Offloading for LLMs in Scale-Up GPU Domains.
  BQSim: GPU-accelerated Batch Quantum Circuit Simulation using Decision Diagram.
  OS2G: A High-Performance DPU Offloading Architecture for GPU-based Deep Learning with Object Storage.
  PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference.
  Treelet Accelerated Ray Tracing on GPUs.
  Vela: A Virtualized LLM Training System with GPU Direct RoCE.
  Virgo: Cluster-level Matrix Unit Integration in GPUs for Scalability and Energy Efficiency.

 PIM
  PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference.

 CXL
  CTXNL: A Software-Hardware Co-designed Solution for Efficient CXL-Based Transaction Processing.
  CXLfork: Fast Remote Fork over CXL Fabrics.
  Formalising CXL Cache Coherence.
  M5: Mastering Page Migration and Memory Management for CXL-based Tiered Memory Systems.
  PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference.
  Systematic CXL Memory Characterization and Performance Analysis at Scale.

 Serverless
  Concurrency-Informed Orchestration for Serverless Functions.

 attention
  DynaX: Sparse Attention Acceleration with Dynamic X: M Fine-Grained Structured Pruning.
  POD-Attention: Unlocking Full Prefill-Decode Overlap for Faster LLM Inference.

 agent
  ReCA: Integrated Acceleration for Real-Time and Efficient Cooperative Embodied Autonomous Agents.
URL https://dblp.org/db/conf/asplos/asplos2025-3.html

 LLM
  Neuralink: Fast on-Device LLM Inference with Neuron Co-Activation Linking.

 Language
  {"@context": "http://schema.org","@type": "WebSite","url": "https://dblp.org","sameAs": ["https://dblp.uni-trier.de","https://dblp.dagstuhl.de","https://www.wikidata.org/entity/Q1224715","https://en.wikipedia.org/wiki/DBLP","https://bsky.app/profile/
  {"@context": "http://schema.org","@type": "Dataset","url": "https://dblp.org/xml/release","sameAs": ["https://dblp.uni-trier.de/xml/release","https://dblp.dagstuhl.de/xml/release"],"name": "dblp XML data dump","description": "The raw dblp metadata in
  Proceedings of the 30th ACM International Conference on Architectural Support for Programming Languages and Operating Systems, Volume 3, ASPLOS 2025, Rotterdam, The Netherlands, 30 March 2025 - 3 April 2025.

 GPU
  TempGraph: An Efficient Chain-driven Temporal Graph Computing Framework on the GPU.

 PIM
  PUSHtap: PIM-based In-Memory HTAP with Unified Data Storage Format.

 CXL
  HybridTier: an Adaptive and Lightweight CXL-Memory Tiering System.

 Serverless
  λ-trim: Optimizing Function Initialization in Serverless Applications With Cost-driven Debloating.
URL https://dblp.org/db/conf/asplos/asplos2025-4.html
ERR HTTP Error 404: Not Found

hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
codex
The strongest recent ASPLOS support I found includes vAttention, Helix, POD-Attention, Medusa, CXLfork, PIM/LLM papers, and SpecInfer/SpecPIM. That is useful because it shows the venue already accepts LLM serving work when the paper exposes a concrete memory, scheduling, or accelerator mechanism.
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
mcp: meta_core/three_pai_external_web_search started
mcp: meta_core/three_pai_external_web_search (completed)
hook: PostToolUse
hook: PostToolUse Completed
codex
## 1. ASPLOS-Specific Framing

Pick **(a) GPU-state CoW**.

The paper should be framed as:

> **Branchable Replay is virtual memory for agent execution state, specialized for GPU-resident decoder state. Its core architectural contribution is branch-aware copy-on-write aliasing of attention KV pages across replay branches.**

This is the sharpest ASPLOS angle because it turns “agent replay” from a systems/debugging story into a concrete architecture/runtime co-design problem: how do we make branching execution cheap when the dominant live state is not process heap or files, but hundreds of MiB to GiB of GPU KV cache, scheduler metadata, RNG state, tool outputs, and retrieval-visible world state?

The ASPLOS version of this paper should not lead with “debugging agents” or “failure attribution.” That sounds OSDI/SOSP or MLSys. It should lead with:

- Long-horizon agents create **branch-heavy inference workloads**.
- Branching is currently expensive because replay naively clones or recomputes GPU decoder state.
- Existing LLM serving systems optimize batching, prefix reuse, or paging, but do not expose **fork/replay semantics** over causal execution state.
- The architectural opportunity is that most branch state is **logically distinct but physically identical** at fork time.
- Therefore, fork should be implemented as **page-table aliasing of immutable KV regions plus CoW allocation for divergent suffixes**, not as HBM copy or full recomputation.

The recent ASPLOS precedent is favorable if you phrase it this way:

- **vAttention: Dynamic Memory Management for Serving LLMs without PagedAttention**, ASPLOS 2025. This is directly relevant because it treats KV memory management as a virtual-memory problem rather than merely a serving policy.
- **Helix: Serving Large Language Models over Heterogeneous GPUs and Network via Max-Flow**, ASPLOS 2025. This shows ASPLOS accepts LLM serving when the paper has a serious resource-placement/scheduling mechanism across hardware heterogeneity.
- **POD-Attention: Unlocking Full Prefill-Decode Overlap for Faster LLM Inference**, ASPLOS 2025. This is precedent for attention-kernel/runtime co-design around decode-time hardware utilization.
- **Medusa: Accelerating Serverless LLM Inference with Materialization**, ASPLOS 2025. This supports the idea that materialized model/inference state is a legitimate architectural systems object.
- **CXLfork: Fast Remote Fork over CXL Fabrics**, ASPLOS 2025. This is not about GPUs or agents, but it is highly relevant because it validates “fork as an architectural memory-management primitive” at ASPLOS.
- **SpecInfer: Accelerating Large Language Model Serving with Tree-based Speculative Inference and Verification**, ASPLOS 2024. This is useful precedent for tree-shaped decode execution, though it is about speculative inference rather than replayable agent branches.
- **SpecPIM**, **NeuPIMs**, and **AttAcc!**, ASPLOS 2024. These show that ASPLOS is receptive to LLM inference papers when the contribution is tied to memory bandwidth, PIM, GEMV/GEMM asymmetry, or data movement.

Do not pick **(b) decode-time speculation rebound** as the primary framing. It is tempting, but SpecInfer, speculative decoding, and POD-Attention will make reviewers say this is just another scheduler exploiting decode slack. It can be a secondary optimization.

Do not pick **(c) memory-tiered checkpoint** as the primary framing. ASPLOS has CXL and tiering precedent, but this makes the paper sound like a storage/runtime checkpointing system. It also invites comparison to ServerlessLLM, Mooncake, LMCache, and CXL tiering papers without giving you a crisp new primitive.

Do not pick **(d) cross-layer interposition ISA**. Unless you actually have hardware instructions, this will look fake. ASPLOS reviewers are allergic to “ISA” language that is just an API. You can define an architectural abstraction, but do not claim an ISA unless you simulate or prototype real architectural support.

The best title variant for ASPLOS would be something like:

> **BranchKV: Copy-on-Write GPU Memory Virtualization for Replayable Agent Execution**

The current title, **Branchable Replay: Controlled Re-Execution for Long-Horizon Autonomous Agents**, is good for the full paper, but the ASPLOS abstract needs to make the GPU memory mechanism visible in the first three sentences.

## 2. The Architectural Contribution

The architectural insight is that long-horizon agent replay transforms KV cache from a per-request append-only buffer into a **branch-versioned memory object**: after a fork, many replay branches require independent logical histories while sharing the same physical attention state up to a divergence point. Branchable Replay exposes this by adding a branch-aware GPU KV virtual-memory layer in which Snapshot records a root page table over KV pages and nondeterministic state, Fork creates child page tables by aliasing parent pages with refcounts, and Replay appends divergent suffix pages under controlled nondeterminism. The hardware-facing mechanism is not “we built a runtime”; it is **copy-on-write aliasing of GPU-resident attention pages with branch/version metadata that attention kernels can dereference directly**, avoiding HBM-scale cloning and enabling replay branches to be scheduled as first-class architectural memory contexts.

## 3. Workload Characterization ASPLOS Will Demand

You need a hardware-level workload section before the main evaluation. ASPLOS reviewers will not accept only task success rate or replay latency.

### Metric 1: HBM Bandwidth Saved By CoW

Measure:

- `fork_hbm_read_bytes`
- `fork_hbm_write_bytes`
- `snapshot_metadata_bytes`
- `cow_suffix_bytes`
- `full_clone_bytes`
- `bytes_saved = 1 - (cow_bytes / full_clone_bytes)`
- fork latency as `p50/p95/p99`

On **H100/H200**, use:

- Nsight Compute for kernel-level counters:
  - `dram__bytes_read.sum`
  - `dram__bytes_write.sum`
  - `lts__t_bytes.sum`
  - `gpu__time_duration.sum`
- CUPTI if you need automated collection.
- DCGM for coarse job-level memory throughput:
  - `DCGM_FI_PROF_DRAM_ACTIVE`
  - `DCGM_FI_PROF_PIPE_TENSOR_ACTIVE`
  - `DCGM_FI_DEV_FB_USED`

On **MI300**, use:

- `rocprof` / Omniperf.
- HBM/global memory counters through TCC/EA traffic counters, reported as total read/write bytes where available.
- `rocm-smi --showmeminfo vram` for coarse residency.
- Kernel timestamps from ROCm profiling.

What to show:

- X-axis: branch fanout, e.g. 1, 2, 4, 8, 16, 32.
- Series: full clone, recompute, PagedAttention-style block table reuse, BranchKV CoW.
- Y-axis: HBM bytes moved per fork and latency per fork.

Strong result:

- **>90% HBM write reduction** at fork for branches sharing a long prefix.
- **<1-2 ms fork latency** for realistic KV sizes.
- Fork cost scales with page-table metadata, not KV size.

Weak result:

- Only 20-30% bandwidth savings.
- Fork latency still scales with total prefix length.
- Page-table overhead dominates for normal branch fanout.

### Metric 2: GPU Utilization During Fork And Replay

Measure:

- SM active percentage.
- Tensor core active percentage.
- HBM active percentage.
- Kernel launch gaps.
- Decoder occupancy before and after branch scheduling.
- End-to-end replay throughput in branches/sec.

On H100/H200:

- Nsight Systems for timeline gaps.
- Nsight Compute:
  - `sm__throughput.avg.pct_of_peak_sustained_active`
  - `smsp__warps_active.avg.pct_of_peak_sustained_active`
  - `tensor__throughput.avg.pct_of_peak_sustained_active`
  - `dram__throughput.avg.pct_of_peak_sustained_elapsed`
- DCGM:
  - GPU utilization
  - SM active
  - Tensor active
  - DRAM active

On MI300:

- Omniperf:
  - `SQ_WAVES`
  - `GRBM_GUI_ACTIVE`
  - VALU utilization
  - MFMA utilization where available
  - HBM read/write utilization

What to show:

- A replay fork should not create a visible GPU idle valley.
- Branching should keep decode slots occupied between tool waits and environment steps.
- CoW fork should be metadata-heavy and HBM-light.

Strong result:

- GPU utilization improves from agentic baseline, e.g. **25-40% to 55-75% SM active** during replay-heavy windows.
- Fork does not introduce large synchronization stalls.
- Replay throughput improves with branch fanout until memory bandwidth or scheduler overhead saturates.

Weak result:

- CoW saves memory but GPU remains idle because tool/RPC latency dominates.
- Kernel launch overhead or CPU scheduler overhead erases the benefit.

### Metric 3: Cache Behavior During Cross-Branch Attention

Measure:

- L2 hit rate for shared-prefix KV reads.
- L2 traffic per generated token.
- TLB/page-table lookup overhead if implemented in software.
- Attention kernel effective bandwidth.
- Branch-page locality: percentage of attention reads hitting shared prefix pages vs divergent suffix pages.

On H100/H200:

- Nsight Compute:
  - `lts__t_sector_hit_rate.pct`
  - `lts__t_sectors_srcunit_tex_op_read.sum`
  - `l1tex__t_sectors_pipe_lsu_mem_global_op_ld.sum`
  - `dram__sectors_read.sum`
- Compare contiguous KV, PagedAttention block table, vAttention-like virtual allocation, and BranchKV CoW.

On MI300:

- Omniperf L2/TCC hit/miss counters.
- TCP/L1 where applicable.
- Global memory read transactions.
- Effective attention bandwidth.

Strong result:

- Shared-prefix aliasing does not destroy L2 locality.
- Cross-branch attention sees equal or better L2 behavior than full clone because physical pages are shared and repeatedly read.
- Page indirection overhead is below 5-10% versus contiguous KV for common sequence lengths.

Weak result:

- Alias/page-table indirection causes attention kernels to lose coalescing.
- Shared pages exist, but the kernel layout turns them into scattered memory accesses.

### Metric 4: Energy And Cost Per Replayed Branch

Measure:

- Joules per successful replayed branch.
- Dollars per replayed branch.
- Tokens generated per joule.
- Branches per GPU-hour.
- Cost normalized by correctness/debugging outcome, not just tokens.

On H100/H200:

- NVML or DCGM power sampling.
- Integrate power over wall-clock time:
  - `energy_j = integral(power_watts dt)`
- Combine with cloud GPU price or internal amortized cost.

On MI300:

- `rocm-smi --showpower`
- ROCm SMI sampling.
- Integrate at job level.

Strong result:

- **2-5x lower joules/branch** against full re-run.
- **>2x branches/GPU-hour** on realistic agent trajectories.
- Cost reduction remains after including metadata, storage, retrieval snapshots, and tool replay.

Weak result:

- Token savings exist only in synthetic prompts.
- Real workflows spend most time outside GPU decode.

## 4. Prior Art A Hostile Reviewer Will Weaponize

### vLLM PagedAttention, SOSP 2023

What X is: KV cache paging using block tables to avoid fragmentation and support efficient LLM serving.

Why different: vLLM virtualizes KV allocation for serving throughput. Branchable Replay virtualizes KV cache as **versioned causal state**. Fork creates logically separate branches that alias physical KV pages and diverge under replay semantics.

Why reviewer may not buy it: Your mechanism may look like “PagedAttention plus refcounts.”

Strongest defense: Show an operation vLLM does not provide: constant-time fork of an active causal stack, replay under controlled nondeterminism, and branch-local mutation without cloning the prefix. The delta must be visible in API, metadata, kernel path, and measurements.

### vAttention, ASPLOS 2025

What X is: Dynamic KV memory management for LLM serving using virtual-memory ideas, explicitly positioned as an alternative to PagedAttention.

Why different: vAttention is about dynamic allocation and memory management for serving requests. BranchKV is about **multi-version KV address spaces** where branches share parent pages and acquire divergent suffixes.

Why reviewer may not buy it: If your implementation is just another KV virtual-memory manager, vAttention will eat the contribution.

Strongest defense: Make branch/fork semantics the core abstraction. Evaluate branch fanout, replay, divergence depth, and CoW breakpoints, not just throughput under request batching.

### SGLang RadixAttention, NeurIPS 2024

What X is: Prefix sharing through a radix tree over prompt/KV prefixes.

Why different: RadixAttention shares prefixes across requests. Branchable Replay shares **causal execution prefixes** across branches, including RNG, tool RPC results, retrieval snapshots, and world-state versions. KV sharing is one hardware mechanism inside broader replay semantics.

Why reviewer may not buy it: For LLM-heavy agents, replay branches often look exactly like prefix-sharing requests.

Strongest defense: Show branch points inside trajectories after tool calls, retrieval changes, and nondeterministic decode. Demonstrate that replay needs branch-local state mutation and deterministic re-execution, not just prompt-prefix reuse.

### FlashAttention / FlashAttention-2 / FlashAttention-3

What X is: Highly optimized attention kernels that reduce memory traffic and improve IO behavior.

Why different: FlashAttention optimizes attention computation for one sequence/batch layout. Branchable Replay changes the **memory object model**: multiple logical branches can alias the same physical KV pages.

Why reviewer may not buy it: If CoW page indirection slows attention kernels, reviewers will say you lose to well-engineered contiguous layouts.

Strongest defense: Integrate with FlashAttention-compatible paged layouts and report the kernel tax. The paper needs a clear result like: “CoW aliasing reduces fork HBM writes by 95% while adding <7% attention kernel overhead.”

### ChunkAttention, ACL 2024, often misremembered as architecture-adjacent

What X is: Prefix-aware KV cache management through chunks.

Why different: ChunkAttention chunks shared prefixes for efficient self-attention. Branchable Replay makes chunks/pages part of a forkable, replayable address space.

Why reviewer may not buy it: Chunking plus prefix sharing sounds close enough unless your branch semantics are materially different.

Strongest defense: Do not fight on “prefix sharing.” Fight on “forkable replay state.” Show cases where branches share non-prefix causal state or diverge after identical prefixes due to controlled nondeterminism.

### Mooncake, FAST 2025

What X is: Disaggregated KV cache/storage for LLM serving.

Why different: Mooncake is about moving/storing KV across disaggregated infrastructure. Branchable Replay is about aliasing and versioning KV pages across replay branches.

Why reviewer may not buy it: If your snapshots spill to DRAM/NVMe, the paper may look like another KV cache storage hierarchy.

Strongest defense: Keep tiering secondary. The ASPLOS claim should be HBM-resident CoW fork and branch-aware attention. Storage only supports long horizons.

### LMCache

What X is: KV reuse/caching layer for LLM inference.

Why different: LMCache reuses KV across repeated prompts or sessions. Branchable Replay provides structured fork/replay semantics for agent executions.

Why reviewer may not buy it: If your workloads are mostly repeated prompts, LMCache-like systems may be sufficient.

Strongest defense: Evaluate replay branches that require causal consistency across tool calls, retrieval index versions, and nondeterministic sampling. Show LMCache cannot decide what is safe to reuse without the replay graph.

### SpecInfer, ASPLOS 2024

What X is: Tree-based speculative inference and verification.

Why different: SpecInfer speculates within model decoding to accelerate one generation. Branchable Replay branches at the agent/runtime boundary and preserves replayable causal state across model, tools, retrieval, and world state.

Why reviewer may not buy it: Both look like tree-shaped decode execution.

Strongest defense: Separate “speculative decoding tree” from “agent replay tree.” Your branches are semantically meaningful alternate executions, not draft tokens to be accepted/rejected by a target model.

### POD-Attention, ASPLOS 2025

What X is: Prefill/decode overlap to improve LLM inference utilization.

Why different: POD-Attention schedules attention phases. Branchable Replay schedules branchable causal contexts and uses CoW memory to make branch creation cheap.

Why reviewer may not buy it: If your main win is filling idle decoder slots, then POD-Attention-style scheduling is the real contribution.

Strongest defense: Make the primary metric HBM clone avoidance and branch creation cost, not just utilization. Use decode-slot filling only as a downstream benefit.

### CXLfork, ASPLOS 2025

What X is: Fast remote fork over CXL fabrics.

Why different: CXLfork accelerates process/address-space fork in a CXL memory setting. BranchKV accelerates fork of GPU-resident LLM execution state and attention memory.

Why reviewer may not buy it: The intellectual shape is similar: fork by aliasing pages.

Strongest defense: The memory substrate and access pattern are different. GPU KV pages are read by attention kernels under strict bandwidth/coalescing constraints; branch divergence affects kernel locality and scheduler behavior. Show architecture-specific counters.

### ServerlessLLM, OSDI 2024

What X is: Checkpointing and fast startup for serverless LLM inference.

Why different: ServerlessLLM materializes model-serving state for cold starts. Branchable Replay forks active agent execution state at arbitrary causal points.

Why reviewer may not buy it: Both reduce restart/replay cost by saving state.

Strongest defense: Avoid cold-start language. Your primitive is not “restore a model server”; it is “create many causally isolated GPU execution branches from a live trajectory.”

### rr / Mozilla rr, ATC 2017, and CRIU

What X is: Deterministic process replay and checkpoint/restore.

Why different: rr/CRIU operate on CPU process state and OS-visible resources. Branchable Replay targets GPU decoder state, nondeterministic kernels, tool RPCs, retrieval snapshots, and model sampling.

Why reviewer may not buy it: Snapshot/Fork/Replay sounds old.

Strongest defense: Acknowledge they invented the OS-level replay lineage. Your novelty must be the GPU memory/attention mechanism and the causal-stack abstraction for agents, not the word “replay.”

## 5. The 72-Hour P0 Experiment

Use **one H100 or H200 first**. Cross-vendor MI300 is excellent for the final paper but too risky for the P0 unless the infrastructure is already ready.

Workload:

- SWE-Bench-Verified trajectories using a real coding agent.
- Capture trajectories with branch points after:
  - initial repo inspection,
  - failed test,
  - alternative patch strategy,
  - retry after tool error,
  - sampling divergence.
- Model: one realistic open model, e.g. Llama-family 70B or Qwen-class coder model, served through a stack you can instrument.

Baselines:

- Full re-run from prompt.
- Full KV clone at branch.
- vLLM/PagedAttention-style serving without branch CoW.
- SGLang/RadixAttention if available.
- Naive CPU metadata checkpoint plus GPU recompute.
- Do not use CRIU/rr as serious GPU baselines; include them only as “not applicable to GPU KV state” if needed.

Plot:

1. Fork latency vs KV prefix length.
2. HBM bytes written per fork vs branch fanout.
3. Replay branches per GPU-hour.
4. End-to-end time to evaluate N alternate agent continuations.
5. Energy per replayed branch.

Strong P0 number:

- Fork latency roughly flat as prefix grows.
- **>90% reduction in HBM writes** versus full KV clone.
- **2x+ replay branch throughput** versus full re-run on real SWE-Bench trajectories.
- Attention kernel overhead from indirection **<10%**.
- End-to-end wall-clock improvement **>1.5x** even after tool/RPC/retrieval overheads.

Weak P0 number:

- Only synthetic prompt-prefix microbenchmarks.
- CoW helps fork latency but end-to-end agent replay improves <20%.
- Page indirection slows attention enough to erase memory savings.
- Branch fanout in real trajectories is too small to matter.

The minimum convincing 72-hour demo is not a polished system. It is a graph showing that **fork cost scales with metadata rather than KV size** on an H100/H200, plus one real trajectory showing that this changes replay economics.

## 6. Strongest Hostile ASPLOS Attack

> “This paper repackages existing LLM KV-cache prefix sharing and OS checkpoint/replay under agent terminology. The proposed Snapshot/Fork/Replay abstraction is a systems API, not an architectural contribution. The only hardware-relevant part appears to be aliasing KV pages, which is essentially PagedAttention/vAttention with refcounts. The evaluation is likely to show that agent replay is dominated by tool latency and model quality, not by GPU memory architecture. This belongs at OSDI, MLSys, or an agent debugging venue, not ASPLOS.”

Defense:

That attack is correct unless the paper proves the GPU memory mechanism matters. The defense is to narrow the claim: Branchable Replay is not accepted because replay is new; it is accepted because agent workloads create a new **branch-versioned GPU memory access pattern** that existing serving systems do not expose. The paper must show that arbitrary branch points create large live KV states, that naive replay pays HBM clone or recompute costs, and that branch-aware CoW page aliasing removes those costs without breaking attention locality. The ASPLOS contribution is the architecture/runtime contract for forkable GPU attention state. Failure attribution is only the application that consumes the primitive.

## 7. Honest Verdict

Probability: **35%** as currently framed.

With the GPU-state CoW angle and strong H100/H200 measurements: **45-50%**.

Without that angle: **<20%**. The paper will read as an agent systems/debugging paper and get pushed toward OSDI, MLSys, or a software engineering venue.

Top two things that must be true:

1. **The mechanism must be real and hardware-visible.** Fork must be implemented as GPU KV page aliasing/CoW with measured HBM traffic, cache behavior, attention overhead, utilization, and energy. A runtime-level replay API alone will not clear ASPLOS.

2. **Real agent workloads must create enough branch pressure.** SWE-Bench-style trajectories need to show large shared causal prefixes and meaningful branch fanout. If real agents rarely fork, or if tool latency dominates, the architectural story collapses.

My blunt recommendation: make the paper about **forkable GPU memory for replayable agent execution**, not about replay itself. Keep Snapshot/Fork/Replay as the abstraction, but make **branch-aware KV CoW** the thing ASPLOS reviewers remember.
tokens used
73,675
## 1. ASPLOS-Specific Framing

Pick **(a) GPU-state CoW**.

The paper should be framed as:

> **Branchable Replay is virtual memory for agent execution state, specialized for GPU-resident decoder state. Its core architectural contribution is branch-aware copy-on-write aliasing of attention KV pages across replay branches.**

This is the sharpest ASPLOS angle because it turns “agent replay” from a systems/debugging story into a concrete architecture/runtime co-design problem: how do we make branching execution cheap when the dominant live state is not process heap or files, but hundreds of MiB to GiB of GPU KV cache, scheduler metadata, RNG state, tool outputs, and retrieval-visible world state?

The ASPLOS version of this paper should not lead with “debugging agents” or “failure attribution.” That sounds OSDI/SOSP or MLSys. It should lead with:

- Long-horizon agents create **branch-heavy inference workloads**.
- Branching is currently expensive because replay naively clones or recomputes GPU decoder state.
- Existing LLM serving systems optimize batching, prefix reuse, or paging, but do not expose **fork/replay semantics** over causal execution state.
- The architectural opportunity is that most branch state is **logically distinct but physically identical** at fork time.
- Therefore, fork should be implemented as **page-table aliasing of immutable KV regions plus CoW allocation for divergent suffixes**, not as HBM copy or full recomputation.

The recent ASPLOS precedent is favorable if you phrase it this way:

- **vAttention: Dynamic Memory Management for Serving LLMs without PagedAttention**, ASPLOS 2025. This is directly relevant because it treats KV memory management as a virtual-memory problem rather than merely a serving policy.
- **Helix: Serving Large Language Models over Heterogeneous GPUs and Network via Max-Flow**, ASPLOS 2025. This shows ASPLOS accepts LLM serving when the paper has a serious resource-placement/scheduling mechanism across hardware heterogeneity.
- **POD-Attention: Unlocking Full Prefill-Decode Overlap for Faster LLM Inference**, ASPLOS 2025. This is precedent for attention-kernel/runtime co-design around decode-time hardware utilization.
- **Medusa: Accelerating Serverless LLM Inference with Materialization**, ASPLOS 2025. This supports the idea that materialized model/inference state is a legitimate architectural systems object.
- **CXLfork: Fast Remote Fork over CXL Fabrics**, ASPLOS 2025. This is not about GPUs or agents, but it is highly relevant because it validates “fork as an architectural memory-management primitive” at ASPLOS.
- **SpecInfer: Accelerating Large Language Model Serving with Tree-based Speculative Inference and Verification**, ASPLOS 2024. This is useful precedent for tree-shaped decode execution, though it is about speculative inference rather than replayable agent branches.
- **SpecPIM**, **NeuPIMs**, and **AttAcc!**, ASPLOS 2024. These show that ASPLOS is receptive to LLM inference papers when the contribution is tied to memory bandwidth, PIM, GEMV/GEMM asymmetry, or data movement.

Do not pick **(b) decode-time speculation rebound** as the primary framing. It is tempting, but SpecInfer, speculative decoding, and POD-Attention will make reviewers say this is just another scheduler exploiting decode slack. It can be a secondary optimization.

Do not pick **(c) memory-tiered checkpoint** as the primary framing. ASPLOS has CXL and tiering precedent, but this makes the paper sound like a storage/runtime checkpointing system. It also invites comparison to ServerlessLLM, Mooncake, LMCache, and CXL tiering papers without giving you a crisp new primitive.

Do not pick **(d) cross-layer interposition ISA**. Unless you actually have hardware instructions, this will look fake. ASPLOS reviewers are allergic to “ISA” language that is just an API. You can define an architectural abstraction, but do not claim an ISA unless you simulate or prototype real architectural support.

The best title variant for ASPLOS would be something like:

> **BranchKV: Copy-on-Write GPU Memory Virtualization for Replayable Agent Execution**

The current title, **Branchable Replay: Controlled Re-Execution for Long-Horizon Autonomous Agents**, is good for the full paper, but the ASPLOS abstract needs to make the GPU memory mechanism visible in the first three sentences.

## 2. The Architectural Contribution

The architectural insight is that long-horizon agent replay transforms KV cache from a per-request append-only buffer into a **branch-versioned memory object**: after a fork, many replay branches require independent logical histories while sharing the same physical attention state up to a divergence point. Branchable Replay exposes this by adding a branch-aware GPU KV virtual-memory layer in which Snapshot records a root page table over KV pages and nondeterministic state, Fork creates child page tables by aliasing parent pages with refcounts, and Replay appends divergent suffix pages under controlled nondeterminism. The hardware-facing mechanism is not “we built a runtime”; it is **copy-on-write aliasing of GPU-resident attention pages with branch/version metadata that attention kernels can dereference directly**, avoiding HBM-scale cloning and enabling replay branches to be scheduled as first-class architectural memory contexts.

## 3. Workload Characterization ASPLOS Will Demand

You need a hardware-level workload section before the main evaluation. ASPLOS reviewers will not accept only task success rate or replay latency.

### Metric 1: HBM Bandwidth Saved By CoW

Measure:

- `fork_hbm_read_bytes`
- `fork_hbm_write_bytes`
- `snapshot_metadata_bytes`
- `cow_suffix_bytes`
- `full_clone_bytes`
- `bytes_saved = 1 - (cow_bytes / full_clone_bytes)`
- fork latency as `p50/p95/p99`

On **H100/H200**, use:

- Nsight Compute for kernel-level counters:
  - `dram__bytes_read.sum`
  - `dram__bytes_write.sum`
  - `lts__t_bytes.sum`
  - `gpu__time_duration.sum`
- CUPTI if you need automated collection.
- DCGM for coarse job-level memory throughput:
  - `DCGM_FI_PROF_DRAM_ACTIVE`
  - `DCGM_FI_PROF_PIPE_TENSOR_ACTIVE`
  - `DCGM_FI_DEV_FB_USED`

On **MI300**, use:

- `rocprof` / Omniperf.
- HBM/global memory counters through TCC/EA traffic counters, reported as total read/write bytes where available.
- `rocm-smi --showmeminfo vram` for coarse residency.
- Kernel timestamps from ROCm profiling.

What to show:

- X-axis: branch fanout, e.g. 1, 2, 4, 8, 16, 32.
- Series: full clone, recompute, PagedAttention-style block table reuse, BranchKV CoW.
- Y-axis: HBM bytes moved per fork and latency per fork.

Strong result:

- **>90% HBM write reduction** at fork for branches sharing a long prefix.
- **<1-2 ms fork latency** for realistic KV sizes.
- Fork cost scales with page-table metadata, not KV size.

Weak result:

- Only 20-30% bandwidth savings.
- Fork latency still scales with total prefix length.
- Page-table overhead dominates for normal branch fanout.

### Metric 2: GPU Utilization During Fork And Replay

Measure:

- SM active percentage.
- Tensor core active percentage.
- HBM active percentage.
- Kernel launch gaps.
- Decoder occupancy before and after branch scheduling.
- End-to-end replay throughput in branches/sec.

On H100/H200:

- Nsight Systems for timeline gaps.
- Nsight Compute:
  - `sm__throughput.avg.pct_of_peak_sustained_active`
  - `smsp__warps_active.avg.pct_of_peak_sustained_active`
  - `tensor__throughput.avg.pct_of_peak_sustained_active`
  - `dram__throughput.avg.pct_of_peak_sustained_elapsed`
- DCGM:
  - GPU utilization
  - SM active
  - Tensor active
  - DRAM active

On MI300:

- Omniperf:
  - `SQ_WAVES`
  - `GRBM_GUI_ACTIVE`
  - VALU utilization
  - MFMA utilization where available
  - HBM read/write utilization

What to show:

- A replay fork should not create a visible GPU idle valley.
- Branching should keep decode slots occupied between tool waits and environment steps.
- CoW fork should be metadata-heavy and HBM-light.

Strong result:

- GPU utilization improves from agentic baseline, e.g. **25-40% to 55-75% SM active** during replay-heavy windows.
- Fork does not introduce large synchronization stalls.
- Replay throughput improves with branch fanout until memory bandwidth or scheduler overhead saturates.

Weak result:

- CoW saves memory but GPU remains idle because tool/RPC latency dominates.
- Kernel launch overhead or CPU scheduler overhead erases the benefit.

### Metric 3: Cache Behavior During Cross-Branch Attention

Measure:

- L2 hit rate for shared-prefix KV reads.
- L2 traffic per generated token.
- TLB/page-table lookup overhead if implemented in software.
- Attention kernel effective bandwidth.
- Branch-page locality: percentage of attention reads hitting shared prefix pages vs divergent suffix pages.

On H100/H200:

- Nsight Compute:
  - `lts__t_sector_hit_rate.pct`
  - `lts__t_sectors_srcunit_tex_op_read.sum`
  - `l1tex__t_sectors_pipe_lsu_mem_global_op_ld.sum`
  - `dram__sectors_read.sum`
- Compare contiguous KV, PagedAttention block table, vAttention-like virtual allocation, and BranchKV CoW.

On MI300:

- Omniperf L2/TCC hit/miss counters.
- TCP/L1 where applicable.
- Global memory read transactions.
- Effective attention bandwidth.

Strong result:

- Shared-prefix aliasing does not destroy L2 locality.
- Cross-branch attention sees equal or better L2 behavior than full clone because physical pages are shared and repeatedly read.
- Page indirection overhead is below 5-10% versus contiguous KV for common sequence lengths.

Weak result:

- Alias/page-table indirection causes attention kernels to lose coalescing.
- Shared pages exist, but the kernel layout turns them into scattered memory accesses.

### Metric 4: Energy And Cost Per Replayed Branch

Measure:

- Joules per successful replayed branch.
- Dollars per replayed branch.
- Tokens generated per joule.
- Branches per GPU-hour.
- Cost normalized by correctness/debugging outcome, not just tokens.

On H100/H200:

- NVML or DCGM power sampling.
- Integrate power over wall-clock time:
  - `energy_j = integral(power_watts dt)`
- Combine with cloud GPU price or internal amortized cost.

On MI300:

- `rocm-smi --showpower`
- ROCm SMI sampling.
- Integrate at job level.

Strong result:

- **2-5x lower joules/branch** against full re-run.
- **>2x branches/GPU-hour** on realistic agent trajectories.
- Cost reduction remains after including metadata, storage, retrieval snapshots, and tool replay.

Weak result:

- Token savings exist only in synthetic prompts.
- Real workflows spend most time outside GPU decode.

## 4. Prior Art A Hostile Reviewer Will Weaponize

### vLLM PagedAttention, SOSP 2023

What X is: KV cache paging using block tables to avoid fragmentation and support efficient LLM serving.

Why different: vLLM virtualizes KV allocation for serving throughput. Branchable Replay virtualizes KV cache as **versioned causal state**. Fork creates logically separate branches that alias physical KV pages and diverge under replay semantics.

Why reviewer may not buy it: Your mechanism may look like “PagedAttention plus refcounts.”

Strongest defense: Show an operation vLLM does not provide: constant-time fork of an active causal stack, replay under controlled nondeterminism, and branch-local mutation without cloning the prefix. The delta must be visible in API, metadata, kernel path, and measurements.

### vAttention, ASPLOS 2025

What X is: Dynamic KV memory management for LLM serving using virtual-memory ideas, explicitly positioned as an alternative to PagedAttention.

Why different: vAttention is about dynamic allocation and memory management for serving requests. BranchKV is about **multi-version KV address spaces** where branches share parent pages and acquire divergent suffixes.

Why reviewer may not buy it: If your implementation is just another KV virtual-memory manager, vAttention will eat the contribution.

Strongest defense: Make branch/fork semantics the core abstraction. Evaluate branch fanout, replay, divergence depth, and CoW breakpoints, not just throughput under request batching.

### SGLang RadixAttention, NeurIPS 2024

What X is: Prefix sharing through a radix tree over prompt/KV prefixes.

Why different: RadixAttention shares prefixes across requests. Branchable Replay shares **causal execution prefixes** across branches, including RNG, tool RPC results, retrieval snapshots, and world-state versions. KV sharing is one hardware mechanism inside broader replay semantics.

Why reviewer may not buy it: For LLM-heavy agents, replay branches often look exactly like prefix-sharing requests.

Strongest defense: Show branch points inside trajectories after tool calls, retrieval changes, and nondeterministic decode. Demonstrate that replay needs branch-local state mutation and deterministic re-execution, not just prompt-prefix reuse.

### FlashAttention / FlashAttention-2 / FlashAttention-3

What X is: Highly optimized attention kernels that reduce memory traffic and improve IO behavior.

Why different: FlashAttention optimizes attention computation for one sequence/batch layout. Branchable Replay changes the **memory object model**: multiple logical branches can alias the same physical KV pages.

Why reviewer may not buy it: If CoW page indirection slows attention kernels, reviewers will say you lose to well-engineered contiguous layouts.

Strongest defense: Integrate with FlashAttention-compatible paged layouts and report the kernel tax. The paper needs a clear result like: “CoW aliasing reduces fork HBM writes by 95% while adding <7% attention kernel overhead.”

### ChunkAttention, ACL 2024, often misremembered as architecture-adjacent

What X is: Prefix-aware KV cache management through chunks.

Why different: ChunkAttention chunks shared prefixes for efficient self-attention. Branchable Replay makes chunks/pages part of a forkable, replayable address space.

Why reviewer may not buy it: Chunking plus prefix sharing sounds close enough unless your branch semantics are materially different.

Strongest defense: Do not fight on “prefix sharing.” Fight on “forkable replay state.” Show cases where branches share non-prefix causal state or diverge after identical prefixes due to controlled nondeterminism.

### Mooncake, FAST 2025

What X is: Disaggregated KV cache/storage for LLM serving.

Why different: Mooncake is about moving/storing KV across disaggregated infrastructure. Branchable Replay is about aliasing and versioning KV pages across replay branches.

Why reviewer may not buy it: If your snapshots spill to DRAM/NVMe, the paper may look like another KV cache storage hierarchy.

Strongest defense: Keep tiering secondary. The ASPLOS claim should be HBM-resident CoW fork and branch-aware attention. Storage only supports long horizons.

### LMCache

What X is: KV reuse/caching layer for LLM inference.

Why different: LMCache reuses KV across repeated prompts or sessions. Branchable Replay provides structured fork/replay semantics for agent executions.

Why reviewer may not buy it: If your workloads are mostly repeated prompts, LMCache-like systems may be sufficient.

Strongest defense: Evaluate replay branches that require causal consistency across tool calls, retrieval index versions, and nondeterministic sampling. Show LMCache cannot decide what is safe to reuse without the replay graph.

### SpecInfer, ASPLOS 2024

What X is: Tree-based speculative inference and verification.

Why different: SpecInfer speculates within model decoding to accelerate one generation. Branchable Replay branches at the agent/runtime boundary and preserves replayable causal state across model, tools, retrieval, and world state.

Why reviewer may not buy it: Both look like tree-shaped decode execution.

Strongest defense: Separate “speculative decoding tree” from “agent replay tree.” Your branches are semantically meaningful alternate executions, not draft tokens to be accepted/rejected by a target model.

### POD-Attention, ASPLOS 2025

What X is: Prefill/decode overlap to improve LLM inference utilization.

Why different: POD-Attention schedules attention phases. Branchable Replay schedules branchable causal contexts and uses CoW memory to make branch creation cheap.

Why reviewer may not buy it: If your main win is filling idle decoder slots, then POD-Attention-style scheduling is the real contribution.

Strongest defense: Make the primary metric HBM clone avoidance and branch creation cost, not just utilization. Use decode-slot filling only as a downstream benefit.

### CXLfork, ASPLOS 2025

What X is: Fast remote fork over CXL fabrics.

Why different: CXLfork accelerates process/address-space fork in a CXL memory setting. BranchKV accelerates fork of GPU-resident LLM execution state and attention memory.

Why reviewer may not buy it: The intellectual shape is similar: fork by aliasing pages.

Strongest defense: The memory substrate and access pattern are different. GPU KV pages are read by attention kernels under strict bandwidth/coalescing constraints; branch divergence affects kernel locality and scheduler behavior. Show architecture-specific counters.

### ServerlessLLM, OSDI 2024

What X is: Checkpointing and fast startup for serverless LLM inference.

Why different: ServerlessLLM materializes model-serving state for cold starts. Branchable Replay forks active agent execution state at arbitrary causal points.

Why reviewer may not buy it: Both reduce restart/replay cost by saving state.

Strongest defense: Avoid cold-start language. Your primitive is not “restore a model server”; it is “create many causally isolated GPU execution branches from a live trajectory.”

### rr / Mozilla rr, ATC 2017, and CRIU

What X is: Deterministic process replay and checkpoint/restore.

Why different: rr/CRIU operate on CPU process state and OS-visible resources. Branchable Replay targets GPU decoder state, nondeterministic kernels, tool RPCs, retrieval snapshots, and model sampling.

Why reviewer may not buy it: Snapshot/Fork/Replay sounds old.

Strongest defense: Acknowledge they invented the OS-level replay lineage. Your novelty must be the GPU memory/attention mechanism and the causal-stack abstraction for agents, not the word “replay.”

## 5. The 72-Hour P0 Experiment

Use **one H100 or H200 first**. Cross-vendor MI300 is excellent for the final paper but too risky for the P0 unless the infrastructure is already ready.

Workload:

- SWE-Bench-Verified trajectories using a real coding agent.
- Capture trajectories with branch points after:
  - initial repo inspection,
  - failed test,
  - alternative patch strategy,
  - retry after tool error,
  - sampling divergence.
- Model: one realistic open model, e.g. Llama-family 70B or Qwen-class coder model, served through a stack you can instrument.

Baselines:

- Full re-run from prompt.
- Full KV clone at branch.
- vLLM/PagedAttention-style serving without branch CoW.
- SGLang/RadixAttention if available.
- Naive CPU metadata checkpoint plus GPU recompute.
- Do not use CRIU/rr as serious GPU baselines; include them only as “not applicable to GPU KV state” if needed.

Plot:

1. Fork latency vs KV prefix length.
2. HBM bytes written per fork vs branch fanout.
3. Replay branches per GPU-hour.
4. End-to-end time to evaluate N alternate agent continuations.
5. Energy per replayed branch.

Strong P0 number:

- Fork latency roughly flat as prefix grows.
- **>90% reduction in HBM writes** versus full KV clone.
- **2x+ replay branch throughput** versus full re-run on real SWE-Bench trajectories.
- Attention kernel overhead from indirection **<10%**.
- End-to-end wall-clock improvement **>1.5x** even after tool/RPC/retrieval overheads.

Weak P0 number:

- Only synthetic prompt-prefix microbenchmarks.
- CoW helps fork latency but end-to-end agent replay improves <20%.
- Page indirection slows attention enough to erase memory savings.
- Branch fanout in real trajectories is too small to matter.

The minimum convincing 72-hour demo is not a polished system. It is a graph showing that **fork cost scales with metadata rather than KV size** on an H100/H200, plus one real trajectory showing that this changes replay economics.

## 6. Strongest Hostile ASPLOS Attack

> “This paper repackages existing LLM KV-cache prefix sharing and OS checkpoint/replay under agent terminology. The proposed Snapshot/Fork/Replay abstraction is a systems API, not an architectural contribution. The only hardware-relevant part appears to be aliasing KV pages, which is essentially PagedAttention/vAttention with refcounts. The evaluation is likely to show that agent replay is dominated by tool latency and model quality, not by GPU memory architecture. This belongs at OSDI, MLSys, or an agent debugging venue, not ASPLOS.”

Defense:

That attack is correct unless the paper proves the GPU memory mechanism matters. The defense is to narrow the claim: Branchable Replay is not accepted because replay is new; it is accepted because agent workloads create a new **branch-versioned GPU memory access pattern** that existing serving systems do not expose. The paper must show that arbitrary branch points create large live KV states, that naive replay pays HBM clone or recompute costs, and that branch-aware CoW page aliasing removes those costs without breaking attention locality. The ASPLOS contribution is the architecture/runtime contract for forkable GPU attention state. Failure attribution is only the application that consumes the primitive.

## 7. Honest Verdict

Probability: **35%** as currently framed.

With the GPU-state CoW angle and strong H100/H200 measurements: **45-50%**.

Without that angle: **<20%**. The paper will read as an agent systems/debugging paper and get pushed toward OSDI, MLSys, or a software engineering venue.

Top two things that must be true:

1. **The mechanism must be real and hardware-visible.** Fork must be implemented as GPU KV page aliasing/CoW with measured HBM traffic, cache behavior, attention overhead, utilization, and energy. A runtime-level replay API alone will not clear ASPLOS.

2. **Real agent workloads must create enough branch pressure.** SWE-Bench-style trajectories need to show large shared causal prefixes and meaningful branch fanout. If real agents rarely fork, or if tool latency dominates, the architectural story collapses.

My blunt recommendation: make the paper about **forkable GPU memory for replayable agent execution**, not about replay itself. Keep Snapshot/Fork/Replay as the abstraction, but make **branch-aware KV CoW** the thing ASPLOS reviewers remember.
