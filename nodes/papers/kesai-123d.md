---
id: paper/kesai-123d
type: paper
title: "123D: Unifying Multi-Modal Autonomous Driving Data at Scale"
date: "2026-05-08"
venue: "arXiv 2026"
arxiv_id: "2605.08084"
url: "https://arxiv.org/abs/2605.08084"
code_url: "https://github.com/kesai-labs/py123d"
authors: ["Daniel Dauner", "Long Nguyen", "Valentin Charraut", "Bastian Berle", "Tianyu Li", "Jiabao Wang", "Changhui Jing", "Maximilian Igl", "Holger Caesar", "Boris Ivanovic", "Yiyi Liao", "Andreas Geiger", "Kashyap Chitta"]
stage: [pre-training, mid-training, cross-cutting]
paradigm: [imitation-learning, rl-e2e, modular-e2e]
eng_area: [data-engine, labeling-curation, eval-harness, simulation]
read_status: deep-read
tags: [py123d, multi-dataset, arrow-ipc, cross-rig-generalization, data-unification, real-synthetic-mixing, open-source]
summary: "Introduces py123d, an open-source Apache Arrow IPC framework unifying 8 real-world driving datasets (~3,400 hours, 97,000 km) plus a CARLA/L3AD synthetic pipeline under one native-rate API, proving that fixed-budget dataset mixtures dramatically outperform single-dataset scale across 3D detection, RL planning, and closed-loop E2E driving."
edges:
  uses_technique: [technique/real-synthetic-data-mixing, technique/4d-occupancy-bev-pretraining, technique/closed-loop-rl-post-training]
  implements_practice: [practice/closed-loop-eval-harness, practice/shadow-mode-data-engine]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity, failure_mode/open-loop-closed-loop-gap, failure_mode/sim-to-real-visual-gap]
  evaluated_on: [benchmark/nuscenes, benchmark/navsim, benchmark/wod-e2e]
  authored_by_org: [org/kesai, org/nvidia, org/opendrivelab]
  related_to: [paper/community-driven-data-paradigm, blog/kesai-opengigaflow, blog/kesai-causality-world-models, paper/axe-alpasim-challenge]
---

## Core Idea
Autonomous driving research remains siloed by dataset-specific formats, sensor frequencies, coordinate conventions, and map schemas, causing models to overfit a single camera rig and geographic domain. **123D (`py123d`, Apache 2.0)** provides a unified multi-modal data format, declarative Scene/Map APIs, and an interactive Viser 3D viewer consolidating **8 heterogeneous real-world datasets** (~3,400 hours, 97,000 km across nuScenes, WOD-Perception, WOD-Motion, AV2-Sensor, PandaSet, KITTI-360, nuPlan, and PAI-AV/NCore/NuRec) alongside a configurable CARLA synthetic pipeline demonstrated with **L3AD** (7.3 h, 789 logs via LEAD expert). Controlled fixed-budget studies across **3D object detection**, **multi-agent RL planning**, and **end-to-end driving** prove that training on diverse dataset mixtures consistently outperforms larger single-source datasets in cross-rig and cross-simulator transfer.

## Pre / Mid / Post-Training Breakdown
- **Unified Multi-Modal Data Engine (`py123d`)**: Stores every modality (cameras with pinhole/fisheye/f-theta models, lidar, radar, ego states, 3D boxes, traffic lights) as an independent memory-mapped **Apache Arrow IPC** event stream at its native frequency, paired with a configurable cross-modal sync table and optional self-contained codec serialization (JPEG/PNG/MP4, Draco/LAZ). Standardizes body coordinates to ISO 8855 (`x` forward, `y` left, `z` up) and cameras to OpenCV, encodes 2D/3D vector HD maps in Well-Known Binary (WKB) indexed with an **STR-tree**, and keeps original dataset labels while mapping to 11 common classes at access time.
- **Task Plugins & 3-Stage E2E Training (`py123d_garage`)**: Connects seamlessly to `py123d_detection` (PETR, BEVFormer-S), `py123d_flow` (OpenGigaflow self-play RL), and `py123d_garage` (**TransFuser-K1** 67M and **BEVFormer-K1** 51M with ResNet-34 + 6.4 s flow-matching planner + 3D detection and BEV segmentation heads). E2E training runs in three stages at matched compute: (1) auxiliary perception pre-training, (2) route-free planner mid-training, and (3) route-conditioned post-training with target-point dropout.

## Key Ablations & Metrics
- **Multi-View 3D Object Detection (Fixed 30k-frame budget, Mix-D5)**: Single-dataset models achieve `0.41-0.67` NDS in-domain but drop to `0.10-0.46` out-of-domain. Joint `Mix-D5` (6k frames per dataset) matches or approaches single-dataset quality everywhere; on completely held-out PandaSet, KITTI-360, and PAI-AV-NCore, explicit BEV geometry (`BEVFormer-S`) beats `PETR` by `0.07-0.20` NDS, while scaling volume from 10k to 60k saturates held-out transfer—showing diversity and inductive bias matter more than raw volume. CARLA-to-nuScenes transfer (`0.24` NDS for PETR) is no easier than real cross-rig transfer even with matched extrinsics.
- **Cross-Environment RL Planning (10B steps in OpenGigaflow, Mix-R3)**: Joint training on WOD-Motion (56.4%), nuPlan (43.5%), and AV2-Sensor (0.1%) matches or exceeds single-environment policies in-domain and transfers best to held-out CARLA; scaling `Mix-R3` scenario diversity from 1k to 10k to 100k pushes held-out CARLA success rate steeply from **15% to 41% to 65%**.
- **Cross-Dataset E2E Driving (HUGSIM 262 scenes, AlpaSim AS-NuRec 441 / AS-nuPlan 1,485, 6-dataset PDMS)**: Training solely on ~1,600 h (2.9M samples) of fisheye `PAI-AV` scores **92%** in-domain PDMS but collapses to **37%-74%** on other datasets and **under 20%** on HUGSIM / **under 65%** on AS-nuPlan. Mixing in 4 smaller datasets (`Mix-E5`) at the **exact same training budget** boosts HUGSIM by **+16 to +23 points** and stays within 3 points of the best specialist mixture across all open- and closed-loop benchmarks; adding just 140k CARLA/L3AD samples lifts `BEVFormer-K1` by **+16 pts** on HUGSIM and **+48 pts** on AS-nuPlan.

## Engineering Takeaways & Limitations
- **Diversity Beats Single-Rig Scale**: Even 1,600 hours of real driving from one camera rig (`PAI-AV` fisheye) severely overfits camera calibration—especially in calibration-conditioned `BEVFormer-K1`—until mixed with diverse pinhole/synthetic rigs.
- **Never Gate on One Benchmark**: Adding auxiliary box/map labels (`Mix-E5` vs `Mix-E5 w/o labels`) improves HUGSIM and `TransFuser-K1` on AS-nuPlan but can dip open-loop WOD-Perception (`82% -> 79%` PDMS) or `BEVFormer-K1` on AS-NuRec (`-2.9` pts), underscoring the need for multi-benchmark evaluation.
- **Limitations**: Experiments restrict inputs to modalities shared across datasets (omitting radar/depth present only in subsets), preserved source annotations still carry taxonomy/range/visibility variance requiring future foundation-model auto-labeling alignment, and coverage remains focused on passenger vehicles.

## Graph Links
- Organizations: [[kesai]], [[nvidia]], [[opendrivelab]]
- Techniques: [[real-synthetic-data-mixing]], [[4d-occupancy-bev-pretraining]], [[closed-loop-rl-post-training]]
- Practices: [[closed-loop-eval-harness]], [[shadow-mode-data-engine]]
- Addresses: [[long-tail-data-scarcity]], [[open-loop-closed-loop-gap]], [[sim-to-real-visual-gap]]
- Benchmarks: [[nuscenes]], [[navsim]], [[wod-e2e]]
- Related: [[community-driven-data-paradigm]], [[kesai-opengigaflow]], [[kesai-causality-world-models]], [[axe-alpasim-challenge]]
