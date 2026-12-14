---
id: paper/clear-rl-vla
type: paper
title: "CLEAR: Closed-Loop Reinforcement Learning at Scale for End-to-End Autonomous Driving"
date: "2026-07-03"
venue: "arXiv 2026"
arxiv_id: "2607.02841"
url: "https://arxiv.org/abs/2607.02841"
authors: "Yunxiao Shi, Hong Cai, Mohammad Ghavamzadeh, Fatih Porikli"
stage: [post-training]
paradigm: [vla, rl-e2e]
read_status: deep-read
tags: [arxiv-2026, closed-loop-rl, residual-waypoint-policy, ppo, heterogeneous-infra, vla-post-training, bench2drive]
summary: "Scales closed-loop PPO post-training for vision-language-action driving models to 100M samples via a residual waypoint policy over frozen InternVL3-1B priors and a heterogeneous 64-CARLA / 8-H100 training pipeline."
edges:
  authored_by_org: [org/qualcomm-ai]
  uses_technique: [technique/closed-loop-rl-post-training, technique/agentic-self-improvement-harness, technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap, failure_mode/causal-confusion]
  evaluated_on: [benchmark/bench2drive, benchmark/nuscenes]
  compares_against: [paper/uniad, paper/vad, paper/gero-scenario-rollouts]
  implements_practice: [practice/agentic-closed-loop-flywheel, practice/closed-loop-eval-harness]
---

## Core Idea
Imitation-trained VLA driving models suffer severe open-loop to closed-loop distribution shift (scoring 0% success on CARLA Longest6 v2), while prior closed-loop RL driving systems either require privileged GT perception or fail to scale simulator throughput alongside memory-heavy VLAs. **CLEAR** unlocks large-scale closed-loop RL post-training (100M samples via DD-PPO) for non-privileged vision-based VLAs through two co-designed mechanisms: (1) a **residual waypoint policy** that predicts bounded lateral and target-speed corrections around the interpolated waypoint prior of a frozen open-loop VLA (passed to a deterministic low-level controller treated as part of environment dynamics), and (2) a **heterogeneous compute pipeline** that decouples 64 parallel CARLA simulator instances on older V100 GPUs from the InternVL3-1B VLA learner on an 8x H100 cluster over `autossh` tunnels to eliminate GPU memory contention and Unreal Engine crashes.

## Pre / Mid / Post-Training Breakdown
- **Mid-Training (Open-Loop VLA Pretraining)**: Pretrains a SimLingo-style VLA built on **InternVL3-1B** (InternViT-300M-448px + Qwen2.5-0.5B with LoRA) on ~3.1M driving frames at 4 fps for 14 epochs on 8x H100 GPUs using smooth L1 loss on path/speed waypoints plus VQA language supervision.
- **Post-Training (Residual Waypoint DD-PPO)**: Freezes the vision encoder and LLM and disables autoregressive language decoding during RL; interpolates base lateral offsets at $m=4$ fixed longitudinal anchors plus base speed from pretrained waypoints, learns a lightweight MLP residual policy $\pi_\theta(\Delta y^{1..m}, \Delta v \mid h_t, \hat{u}_t^{\text{wp}})$, clips the corrected plan, and optimizes a simple discounted Route-Completion reward with soft/hard infraction penalties using DD-PPO (total batch 16,384, mini-batch 4,096, 100M samples over ~6 days).
- **Heterogeneous Training Infrastructure**: Runs 64 parallel CARLA environments (2 per GPU across 32x Tesla V100 32GB GPUs with older stable NVIDIA drivers $\le 535$) connected via `autossh` tunnels to the 8x H100 VLA learner cluster.

## Engineering Takeaways & Limitations
- **Breaks the 0% Wall on Longest6 v2**: Whereas all imitation-only baselines (UniAD, VAD, SimLingo InternVL2-1B, InternVL3-1B) and ORION achieve 0.00% SR on CARLA Longest6 v2, CLEAR lifts InternVL3-1B from 18.43 DS / 0.00% SR / 21.17% RC to **39.89 DS / 25.00% SR / 47.24% RC** (and InternVL2-1B from 13.11 to 37.44 DS).
- **Strong Bench2Drive & Zero-Shot nuScenes Transfer**: Reaches **86.8 DS / 69.5% SR / 69.8% mean multi-ability** on Bench2Drive (beating SimLingo's 85.1 DS / 67.3% SR and GeRo's 81.9 DS / 60.1% SR) and achieves **0.49m avg L2 / 0.30% collision rate zero-shot** on nuScenes validation without training on any real-world data.
- **Action Space & RL Batch Scaling Are Critical**: Learning residual corrections in waypoint space beats direct low-level control RL by +5.98 DS and +5.56% SR (39.89 vs. 33.91 DS) by preserving pretrained priors; scaling PPO from 10M samples / 256 mini-batch (12.72 DS, 0% SR, failed convergence) to 100M samples / 4096 mini-batch (39.89 DS, 25% SR) is essential for VLA RL convergence.
- **Limitations**: Freezes the vision encoder and LLM and disables language decoding during RL due to compute limits, remains bounded by CARLA's GPU rendering instability and sim-to-real gap, and relies on a benchmark-aligned RC reward whose optimum coincides with the evaluation metric.

## Graph Links
- Organization: [[qualcomm-ai]]
- Techniques: [[closed-loop-rl-post-training]], [[agentic-self-improvement-harness]], [[vla-cot-adaptation]]
- Practices: [[agentic-closed-loop-flywheel]], [[closed-loop-eval-harness]]
- Failure modes: [[open-loop-closed-loop-gap]], [[causal-confusion]]
- Benchmarks & baselines: [[bench2drive]], [[nuscenes]], [[uniad]], [[vad]], [[gero-scenario-rollouts]]
