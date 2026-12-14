---
id: paper/rose-drive
type: paper
title: "ROSE-Drive: Runtime Orchestration and System Evolution for Autonomous Driving"
date: "2026-11-23"
venue: "arXiv 2026"
arxiv_id: "2611.30438"
url: "https://arxiv.org/abs/2611.30438"
authors: "Qihang Huang, Zhidong Wang, Zirui Li, YuJie Yan, Jingsong Liang, Shiyu Fang, Collister Chua, Zhan Chen, Chen Lv"
stage: [post-training, full-stack]
paradigm: [dual-system, vla, modular-e2e]
read_status: deep-read
tags: [arxiv-2026, runtime-orchestration, system-evolution, agentic-harness, skill-composition, adaptive-scheduling, bench2drive]
summary: "Model-agnostic runtime orchestration harness coordinating frozen driving models with structured skills, perception tools, and adaptive inference scheduling via persistent tasks, refined offline by coding agents without changing model weights."
edges:
  uses_technique: [technique/agentic-self-improvement-harness, technique/dual-system-async-inference, technique/adaptive-vla-efficiency]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck, failure_mode/long-tail-data-scarcity, failure_mode/open-loop-closed-loop-gap]
  evaluated_on: [benchmark/bench2drive]
  implements_practice: [practice/agentic-closed-loop-flywheel, practice/closed-loop-eval-harness]
  related_to: [paper/agentmot]
---

## Core Idea
Rather than improving closed-loop reliability solely by retraining end-to-end driving weights, **ROSE-Drive** introduces a model-agnostic **runtime orchestration and offline system-evolution harness** that coordinates frozen E2E driving models (AutoMoT, SimLingo, TransFuser++, BridgeDrive) with four reusable skill families, shared physical state, and feedback controllers across separate navigation, lateral, and longitudinal control channels (`{nav, lat, lon}`). A frozen distilled Qwen3-VL-2B VLM proposes driving tasks and scene relations every five control steps, while persistent task state maintains maneuver continuity, channel-level capability composition (e.g., model steering paired with skill speed control), monitored handover trials, and adaptive model-inference scheduling. Offline, coding agents analyze closed-loop execution records to refine skill implementations and orchestration rules across successive inherited system stages while keeping driving-model, perception, and VLM weights completely frozen.

## Pre / Mid / Post-Training Breakdown
- **Pre/Mid-Training (Frozen Models & VLM)**: Reuses frozen driving models via lightweight adapters and frozen PDM-Lite-trained camera-LiDAR perception to construct shared physical state; trains a distilled Qwen3-VL-2B VLM open-loop on PDM-Lite expert contexts and teacher-reviewed scene relation labels, then freezes it permanently.
- **Runtime Orchestration (Inference-Time Harness)**: Separates channel ownership from output source so compatible model steering can coexist with skill longitudinal control, distinguishes task completion from handover readiness via monitored model trials, switches between PID and a frozen learned controller on persistent tracking error, and skips model inference whenever valid cached references, holds, or skill plans suffice.
- **Post-Training / Offline System Evolution**: Across Stages 1 (Bench2Drive v0.0.3), 2 (v0.0.4 + CARLA training routes), and 3 (Fail2Drive), coding agents inspect execution records to revise reusable DP/QP skill solvers and coordination rules through a stable task contract, accumulating capabilities that transfer zero-shot to new benchmarks and models.

## Engineering Takeaways & Limitations
- **Major Closed-Loop Gains Without Retraining**: Boosts frozen AutoMoT to 97.71 DS / 92.73% SR on Bench2Drive v0.0.3 and 97.66 DS / 93.18% SR on v0.0.4 (surpassing privileged PDM-Lite and LEAD experts), lifts SimLingo and TransFuser++ above 94 DS, and raises held-out Longest6 DS from 25 to 52 (AutoMoT) and 22 to 47 (SimLingo).
- **Channel Composition Beats Whole-Vehicle Takeover**: Combining model and skill outputs across channels achieves 99.77 DS / 96.77% SR on 62 hard Bench2Drive routes versus 84.47 DS / 66.13% SR for whole-vehicle skill takeover and 71.83 DS for rule-based model replacement.
- **Compute Savings vs. Latency Tail**: Adaptive scheduling skips new driving-model inference on 71.5% (AutoMoT) and 71.3% (SimLingo) of Longest6 control steps, cutting SimLingo median latency by 80.2% (521.3 ms to 103.2 ms on RTX 5090), though periodic VLM updates still create a higher p90 latency tail (840 ms for SimLingo, 340 ms for AutoMoT).
- **Limitations**: Evaluated across four models in CARLA simulation only; periodic VLM invocations inflate tail latency and real-world deployment remains untested.

## Graph Links
- Techniques: [[agentic-self-improvement-harness]], [[dual-system-async-inference]], [[adaptive-vla-efficiency]]
- Practices: [[agentic-closed-loop-flywheel]], [[closed-loop-eval-harness]]
- Failure modes: [[inference-latency-bottleneck]], [[long-tail-data-scarcity]], [[open-loop-closed-loop-gap]]
- Benchmarks & peers: [[bench2drive]], [[agentmot]]
