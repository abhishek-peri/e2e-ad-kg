---
id: paper/guideflow
type: paper
title: "GuideFlow: Constraint-Guided Flow Matching for Planning in End-to-End Autonomous Driving"
date: "2025-11-24"
venue: "CVPR 2026"
arxiv_id: "2511.18729"
url: "https://arxiv.org/abs/2511.18729"
code_url: "https://github.com/liulin815/GuideFlow"
authors:
  - Lin Liu
  - Caiyan Jia
  - Guanyi Yu
  - Ziying Song
  - JunQiao Li
  - Feiyang Jia
  - Peiliang Wu
  - Xiaoshuai Hao
  - Yadan Luo
stage: [mid-training, post-training]
paradigm: [diffusion-policy]
read_status: deep-read
tags: [cvpr-2026, flow-matching, constrained-generation, energy-based-model, reward-conditioned, navsim, bench2drive, nuscenes]
summary: "Unifies rectified flow matching with Energy-Based Model (EBM) refinement and inference-time flow-state/velocity constraint enforcement, setting SOTA on NAVSIM Navhard (43.0 EPDMS with scorer, 27.1 without), Bench2Drive (75.21 DS, 51.36% SR), and ADV-NuScenes (0.73% CR)."
edges:
  builds_on: [paper/catg-flow-matching]
  uses_technique: [technique/flow-matching-e2e-driving]
  implements_practice: [practice/anchor-vocabulary-trajectory-head]
  addresses_failure_mode: [failure_mode/mode-collapse, failure_mode/open-loop-closed-loop-gap]
  compares_against: [paper/diffusiondrive, paper/uniad, paper/vad]
  evaluated_on:
    - target: benchmark/navsim
      metrics: { Navhard_EPDMS_NoScorer: 27.1, Navhard_EPDMS_Scorer: 43.0 }
    - target: benchmark/bench2drive
      metrics: { Driving_Score: 75.21, Success_Rate: 51.36 }
    - target: benchmark/nuscenes
      metrics: { Avg_Collision_Rate: 0.07, ADV_NuScenes_CR: 0.73, FPS: 3.6 }
---

## Core Idea
Expanding upon [[catg-flow-matching]], **GuideFlow** addresses both mode collapse in imitative E2E planners and the lack of explicit hard-safety constraint satisfaction in generative diffusion/flow planners. It builds a perception-conditioned rectified flow generator with classifier-free intent and reward guidance ($p=0.2$ masking over plan anchors from an $N=256$ FPS vocabulary, goal points, driving commands, and Ego Progress style reward $C_r \in [0, 1]$) and introduces three complementary **Constrained Generation** mechanisms:
1. **Constraining the Velocity Field (CVF)**: Corrects predicted velocity $v_t$ toward a constraint-satisfying anchor's velocity $v_t^c = x_1^c - x_0$ via $v_t^* = v_t - \frac{2\lambda (v_t \cdot v_t^c)}{\|v_t^c\|^2} v_t^c$ ($\lambda=0.1$).
2. **Constraining the Flow States (CF)**: Applies an inference-only truncation by replacing intermediate flow state $x^{(k_c)}$ ($k_c \in [40, 50]$ of $K=100$ steps) with a feasible anchor $x_1^c$ and continuing ODE integration—unlike [[diffusiondrive]]'s training-time truncation, preserving smooth conditional flows during training while anchoring endpoints inside feasible regions at test time.
3. **Refining the Flow by EBM (RFE)**: Unifies flow matching with Energy Matching for $t > 1$, defining an energy surrogate $E_\theta(x_t) = \|\jmath(f_{t>1}(x_t)) - \jmath(x_t)\|^2$ over road-compliance/collision evaluations and minimizing $\mathcal{L}_{\text{RFE}} = E_\theta(x^{(1)}) - E_\theta(x_1)$ so the velocity field autonomously discovers low-energy, constraint-satisfying basins—driving strong out-of-domain generalization.

## Pre / Mid / Post-Training Breakdown
- **Perception Conditioning**: Lifts multi-view camera images to BEV $F_{\text{bev}}$ to extract agent tokens $Q_{\text{agent}}$ and map tokens $Q_{\text{map}}$; flow state $x_t$ is embedded with sinusoidal time encoding and sequentially cross-attends to $Q_{\text{agent}}$ and $Q_{\text{map}}$.
- **Mid-Training (Rectified Flow + CFG)**: Trained across four benchmark bases—TransFuser on `NavTrain` (100 epochs, lr $2\times 10^{-4}$), SparseDrive on NuScenes (8 epochs finetuning, lr $2\times 10^{-4}$), and Hydra-Next on Bench2Drive (20 epochs, lr $2\times 10^{-4}$)—with rectified-flow velocity loss and CFG conditioning.
- **Post-Training / Constrained Inference (RFE + CF/CVF + RAS)**: Unifies EBM constraint optimization ($\mathcal{L}_{\text{RFE}}$) with test-time CF/CVF guidance, optional GTRS-Dense (V2-99) candidate scoring on NAVSIM, and Ego-Progress reward modulation (RAS) to trade off conservative vs. assertive styles.

## Key Results
- **NAVSIM Navhard (Two-Stage, ResNet-34)**: Achieves **27.1 EPDMS** without a scorer (beating [[diffusiondrive]] 24.2, GTRS-DP 23.8, LTF 23.1; 29.0 with PA ablation) and **43.0 EPDMS** SOTA with GTRS-Dense scorer (+1.3 over prior ResNet/V2-99 best GTRS-Dense 41.7, and ahead of DriveSuprim 42.1).
- **Bench2Drive (220 CARLA closed-loop routes, 2 cameras)**: **75.21 Driving Score** and **51.36% Success Rate**, surpassing Hydra-Next (73.86 / 50.00%), DriveAdapter (64.22 / 33.08%), ThinkTwice (62.44 / 31.23%), [[uniad]] (45.81 / 16.36%), and [[vad]] (42.35 / 15.00%).
- **NuScenes & Zero-Shot ADV-NuScenes (ResNet-50)**: Lowest collision rate across all horizons—**0.07% avg CR** on NuScenes (0.00% @ 1s, 0.02% @ 2s, 0.18% @ 3s) and **0.73% avg CR** on adversarial OOD ADV-NuScenes (vs. SparseDrive 0.08% / 1.02% and [[diffusiondrive]] 1.67% on ADV-NuS).
- **Ablations**: CF outperforms per-step CVF (+1.6 EPDMS) by avoiding continuous path disruption; RFE drives the largest OOD Navhard Stage 2 gain (40.0 -> 45.3 alone, 47.9 combined with CF). Setting EP=1 via RAS lifts EP (79.6 -> 82.3) at a 0.8 EPDMS safety trade-off (27.1 -> 26.3).

## Engineering Takeaways & Limitations
- Demonstrates that combining **single-shot inference flow-state anchoring (CF)** with **EBM constraint-energy training (RFE)** delivers strong OOD safety gains across both open-loop adversarial scenes and closed-loop benchmarks.
- **Limitations**: Relies on $K=100$ integration steps for peak accuracy—reducing $K$ to 50 / 25 / 10 drops Navhard EPDMS from 27.1 to 25.5 / 23.3 / 21.9, yielding **3.6 FPS** on an RTX 4090 (vs. SparseDrive 9.0 FPS). Authors highlight reflow and MeanFlow as key next steps for real-time speed.

## Graph Links
- Builds on [[catg-flow-matching]]
- Uses technique: [[flow-matching-e2e-driving]]
- Implements practice: [[anchor-vocabulary-trajectory-head]]
- Addresses failure modes: [[mode-collapse]], [[open-loop-closed-loop-gap]]
- Compares against: [[diffusiondrive]], [[uniad]], [[vad]]
- Evaluated on: [[navsim]], [[bench2drive]], [[nuscenes]]
