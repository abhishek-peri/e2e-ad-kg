---
id: blog/kesai-opengigaflow
type: blog
title: "KE:SAI Engineering: OpenGigaflow & OpenGigaflow C++ — Scaling Zero-Shot Self-Play RL to 41M Steps/s"
date: "2026-12-03"
url: "https://kesai.eu/blog/2026-12-03-opengigaflow/"
authors: ["Valentin Charraut", "Bernhard Jaeger", "Victor Bares", "Waël Doulazmi", "Aditya Gupta", "Riccardo Savorgnan", "Yvonne Wu", "Pragnay Mandavilli", "Thibault Buhet", "Andreas Geiger", "Eugene Vinitsky"]
stage: [post-training, full-stack]
paradigm: [rl-e2e]
eng_area: [simulation, training-infra, eval-harness]
read_status: deep-read
tags: [opengigaflow, self-play, cuda-kernels, cpp-rl, muon-optimizer, fp8, zero-shot-planning, gigaflow, rtx-5090]
summary: "Releases OpenGigaflow and its pure C++/CUDA successor OpenGigaflow C++, reaching 41.3M agent steps/s on 8 Blackwell GPUs (100x faster than GIGAFLOW) and training zero-shot near-SOTA self-play driving policies in 2h 13m on 8 GPUs or 22h 34m on a single consumer RTX 5090."
edges:
  builds_on: [paper/kesai-carl, paper/gigapixel-self-play]
  uses_technique: [technique/closed-loop-rl-post-training, technique/agentic-self-improvement-harness, technique/real-synthetic-data-mixing]
  documents_practice: [practice/agentic-closed-loop-flywheel, practice/closed-loop-eval-harness]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity, failure_mode/causal-confusion, failure_mode/open-loop-closed-loop-gap, failure_mode/inference-latency-bottleneck]
  authored_by_org: [org/kesai]
  related_to: [paper/kesai-123d, paper/axe-alpasim-challenge]
---

## Problem & Production Context
Apple's `GIGAFLOW` proved that trillion-step synthetic self-play reinforcement learning yields zero-shot generalist planners without any human demonstrations, yet neither `GIGAFLOW` nor closed reproductions (`TerraZero`, `DriveZero`) released open-source code or weights matching its zero-shot transfer. Meanwhile, running 1T-step self-play in Python/PyTorch still took ~10 days on 8x A100 GPUs (or 25.5 hours on 8x RTX PRO 6000 Blackwell GPUs), locking self-play research behind cluster-scale budgets. **KE:SAI**, **Valeo**, and NYU's **EMERGE lab** built **OpenGigaflow** (and its Dec 11, 2026 pure C++/CUDA rewrite **OpenGigaflow C++**) to democratize trillion-step self-play down to a single consumer desktop GPU.

## System / Engineering Pattern
- **Pure Synthetic Multi-Agent Self-Play at 1T Steps**: Trains a compact **3.8M-parameter memoryless permutation-invariant neural network** entirely inside synthetic CARLA town maps where every vehicle runs the same policy (50-150 concurrent agents). At scale, the trained agents drive ~3 simulated years (~680,000 km) between infractions in self-play and generalize **zero-shot** to unseen real-world benchmarks (`nuPlan Val14`, `AlpaSim`) and `CARLA longest6 v1/v2`.
- **OpenGigaflow C++ (Zero-Python Custom CUDA RL Stack)**: Eliminates Python and PyTorch entirely during training—C simulator plus custom C++/CUDA kernels for rollouts, forward/backward passes, PPO updates, and optimizers. Layered engineering speedups on 8x RTX PRO 6000 Blackwell GPUs cut wall-clock training from **25 h 30 min -> 2 h 13 min (~12x faster than Python OpenGigaflow, ~100x faster than GIGAFLOW)**:
  1. Pure C++/CUDA rewrite alone: `10.5M -> 14.4M` steps/s (`19 h 20 min`, x1.32, unchanged return `5.91` vs `5.90`).
  2. `ReLU + RMSNorm` replacing `GELU + LayerNorm`: `15.9M` steps/s (`17 h 30 min`, x1.10, -4% return).
  3. `bf16` output heads: `16.8M` steps/s (`16 h 34 min`, x1.06).
  4. Shared actor-critic backbone: `23.0M` steps/s (`12 h 07 min`, x1.37).
  5. Blackwell **FP8 tensor-core** matrix products: `26.5M` steps/s (`10 h 31 min`, x1.15).
  6. Faster custom kernels & simulator optimizations: **`41.3M` agent steps/s** (`6 h 47 min`, x1.55).
  7. **Muon + AdamW optimizer** with 300B-step LR schedule: reaches AdamW's 1T-step return (`5.68` vs `5.67`) in **3.3x fewer samples** (and achieves +10% higher return `6.27` at 1T), finishing in **2 h 13 min** at `38.0M` steps/s.
- **Single-GPU Consumer Accessibility & Real-Data Hybrid Mixing**:
  - On one desktop **RTX 5090 + Ryzen 9 9950X**, OpenGigaflow C++ trains on 300B samples in **22 h 34 min** (`3.7M` steps/s), matching the 8-GPU node's final return (`5.69` vs `5.66`).
  - Mixing **300B self-play + 75B replayed real-world drives** (90% nuPlan + 10% NuRec) raises zero-shot scores across every benchmark: `nuPlan Val14` reactive `91.8 -> 93.8`, non-reactive `87.5 -> 93.1`, `CARLA longest6 v2` `61 -> 66`, and `AlpaSim` `86.3 -> 93.4`.

## Trade-offs & Gotchas
- **Box-World Abstraction Ceiling**: OpenGigaflow agents operate on post-perceptual vectorized box-world states without raw camera rendering; reaching full sensor-to-action E2E driving requires distilling these self-play teachers into vision policies (e.g., via `Pisco Sour` or `Scaling Self-Play for E2E Driving`).
- **Self-Play Metric Illusion vs. Zero-Shot Reality**: Driving 680,000 km between infractions against clones of oneself does not automatically guarantee transfer to human traffic—zero-shot `nuPlan` non-reactive (`87.5`) still lags reactive (`91.8`) until a small 20% slice of replayed real logs (`+5.6` NR CLS) calibrates human driving conventions.
- **Framework-Free Maintenance Trade-off**: Dropping PyTorch for hand-written C++/CUDA backward kernels delivers huge throughput gains (`4x` raw steps/s) at the cost of higher engineering effort whenever modifying network architectures or losses.

## Graph Links
- Organization: [[kesai]]
- Builds on: [[kesai-carl]], [[gigapixel-self-play]]
- Techniques: [[closed-loop-rl-post-training]], [[agentic-self-improvement-harness]], [[real-synthetic-data-mixing]]
- Practices: [[agentic-closed-loop-flywheel]], [[closed-loop-eval-harness]]
- Addresses: [[long-tail-data-scarcity]], [[causal-confusion]], [[open-loop-closed-loop-gap]], [[inference-latency-bottleneck]]
- Related: [[kesai-123d]], [[axe-alpasim-challenge]]
