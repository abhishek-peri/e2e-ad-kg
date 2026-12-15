---
id: paper/nvidia-cosmos-drive-dreams
type: paper
title: "Cosmos-Drive-Dreams: Scalable Synthetic Driving Data Generation with World Foundation Models"
date: "2025-06-10"
venue: "arXiv 2025"
arxiv_id: "2506.09042"
url: "https://arxiv.org/abs/2506.09042"
authors: "Xuanchi Ren, Yifan Lu, Tianshi Cao, Ruiyuan Gao, Shengyu Huang, Amirmojtaba Sabour, Tianchang Shen, Tobias Pfaff, Jay Zhangjie Wu, Runjian Chen, Seung Wook Kim, Jun Gao, Laura Leal-Taixe, Mike Chen, Sanja Fidler, Huan Ling (NVIDIA)"
stage: [pre-training, mid-training]
paradigm: [world-model]
read_status: deep-read
tags: [arxiv-2025, cosmos, synthetic-data, world-foundation-model, controlnet, multi-view, lidar-generation, long-tail]
summary: "NVIDIA's scalable synthetic driving data pipeline (Cosmos-Drive-Dreams) and specialized Cosmos-Drive 7B model suite for HDMap/LiDAR-controlled multi-view video, LiDAR range-map synthesis, and in-the-wild autolabeling."
edges:
  authored_by_org: [org/nvidia]
  builds_on: [blog/nvidia-cosmos-physical-ai]
  uses_technique: [technique/world-model-pretraining, technique/real-synthetic-data-mixing]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity, failure_mode/sim-to-real-visual-gap]
  implements_practice: [practice/shadow-mode-data-engine]
  evaluated_on: [benchmark/wod-e2e]
---

## Core Idea
Collecting and annotating long-tail safety-critical driving data (extreme weather, rare hazards, sharp turns, vulnerable road users) is expensive and slow, while physics engines lack photorealism and reconstruction renderers remain tied to observed conditions. **Cosmos-Drive-Dreams** pairs **Cosmos-Drive**—a suite of 7B driving-specialized world models post-trained from **NVIDIA Cosmos-1**—with a four-stage synthetic data generation (SDG) pipeline: (1) render pixel-aligned HDMap + 3D cuboid conditioning videos from structured annotations or in-the-wild videos via `Cosmos-7B-Annotate-Sample-AV`, (2) diversify time-of-day and weather prompts via an LLM prompt rewriter (`Qwen2.5-7B-Instruct`) and synthesize 704x1280 single-view clips via `Cosmos-Transfer1-7B-Sample-AV`, (3) expand to 6 synchronized camera views via `Cosmos-7B-Single2Multiview-Sample-AV` (and optionally synthesize weather-aware 128-beam LiDAR point clouds via `Cosmos-7B-LiDAR-GEN-Sample-AV`), and (4) run automated VLM rejection sampling (`Qwen2.5-VL-7B-Instruct`) to discard artifacted clips (~3%).

## Pre / Mid / Post-Training Breakdown
- **Driving World Model Specialization**: Fine-tunes generalist `Cosmos-7B-Text2World` DiT on NVIDIA's Real Driving Scene (**RDS**, 3.6M 20 s 6-view clips / ~20,000h) to produce `Cosmos-7B-Sample-AV` and `Cosmos-7B-Multiview-Sample-AV` (140k steps, batch size 64, lr 1.5e-5).
- **Layout Control, Multi-View, Autolabeling & LiDAR Adaptation (RDS-HQ, 750h 30 FPS)**:
  - `Cosmos-Transfer1-7B-Sample-AV`: Trains frozen-base HDMap and LiDAR ControlNet branches (25k steps) for layout-faithful single-view video synthesis (121 frames @ 704x1280).
  - `Cosmos-7B-Single2Multiview-Sample-AV`: Concatenates clean front-view conditioning tokens with noisy target-view tokens under joint DiT self-attention and per-view text cross-attention (57 frames @ 576x1024 across 6 views).
  - `Cosmos-7B-Annotate-Sample-AV`: Replaces text tokens with trainable modality context embeddings to predict HDMaps, 3D cuboids, and LiDAR-style depth directly from in-the-wild RGB videos.
  - `Cosmos-7B-LiDAR-GEN-Sample-AV`: Models non-uniform 128-beam elevation angles and zig-zag azimuth timing to undo motion compensation into artifact-free spherical range maps (float32 tokenizer + 4x row repetition) for HDMap- or RGB-conditioned weather-aware LiDAR synthesis.
- **Downstream Real-Synthetic Co-Training**: Mixes 7x generated weather/lighting synthetic variants at tunable `R_s2r` ratios (0.5 to 3.0) with real logs for 3D lane detection (LATR), camera 3D object detection (BEVFormer), LiDAR 3D detection (Transfusion-LiDAR + JiSAM), and E2E trajectory policy learning.

## Engineering Takeaways & Limitations
- **Consistent Perception Gains Under Extreme Weather & Data Scarcity**: On 3D lane detection (LATR), Cosmos-Drive-Dreams improves F1 by **+10.4%** (rainy), **+9.4%** (foggy), and **+6.4%** overall over real-only baselines (beating Albumentations), still adding +2.4% foggy F1 at 20k real clips. On BEVFormer 3D detection, RDS-HQ (2k) vehicle LET-AP climbs from **0.299 to 0.337** (rainy 0.280 -> 0.323, foggy 0.265 -> 0.308) and 1k human-labeled clips + SDG matches roughly **93k** human-labeled clips.
- **LiDAR & Policy Learning Gains**: LiDAR SDG lifts Transfusion-LiDAR mAP from 0.240 -> 0.250 (1k) and 0.289 -> 0.297 (2k). On `RDS-Bench[Policy]` (5 s `minADE`), SDG improves accuracy across all dataset scales (30k: 1.307 -> 1.183; 135k: 1.026 -> 0.976), cutting real data needed for `minADE = 1.35` from 60k to 39k clips.
- **Targeted Unlabeled Long-Tail Mining**: Using `Cosmos-7B-Annotate-Sample-AV` on 1,000 unlabeled VRU/sharp-left-turn clips + 3k weather-rewritten SDG clips (<=2% of training set) cuts VRU `minADE` from **0.774 to 0.692** and left-turn `minADE` from **1.269 to 1.186** without degrading general driving (0.920 -> 0.923).
- **Limitations**: Operates as an offline bidirectional SDG pipeline (121-frame single-view, 57-frame multi-view) rather than a real-time interactive closed-loop simulator (later addressed by `[[nvidia-omnidreams]]`); downstream policy evaluation uses open-loop `minADE` without route conditioning rather than interactive closed-loop rollouts.

## Graph Links
- Organization: [[nvidia]]
- Builds on: [[nvidia-cosmos-physical-ai]]
- Techniques: [[world-model-pretraining]], [[real-synthetic-data-mixing]]
- Practices: [[shadow-mode-data-engine]]
- Failure modes: [[long-tail-data-scarcity]], [[sim-to-real-visual-gap]]
- Benchmarks: [[wod-e2e]]
