---
id: paper/meanfuser
type: paper
title: "MeanFuser: Fast One-Step Multi-Modal Trajectory Generation and Adaptive Reconstruction via MeanFlow for End-to-End Autonomous Driving"
date: "2026-02-23"
venue: "CVPR 2026"
arxiv_id: "2602.20060"
url: "https://arxiv.org/abs/2602.20060"
code_url: "https://github.com/wjl2244/MeanFuser"
authors:
  - Junli Wang
  - Yinan Zheng
  - Xueyi Liu
  - Zebin Xing
  - Pengfei Li
  - Kun Ma
  - Hangjun Ye
  - Guang Chen
  - Guang Li
  - Long Chen
  - Zhongpu Xia
  - Qichao Zhang
stage: [mid-training]
paradigm: [diffusion-policy]
read_status: deep-read
tags: [cvpr-2026, flow-matching, meanflow, one-step-generation, gaussian-mixture-noise, vision-only, navsim]
summary: "Replaces discrete anchor vocabularies and multi-step ODE solvers with a Gaussian Mixture Noise prior, one-step MeanFlow average-velocity generation, and a rule-free Adaptive Reconstruction Module, achieving 89.0 PDMS / 89.5 EPDMS on NAVSIM with camera-only inputs at 59 FPS (434 Plan FPS)."
edges:
  builds_on: [paper/diffusiondrive, paper/goalflow]
  uses_technique: [technique/flow-matching-e2e-driving]
  addresses_failure_mode: [failure_mode/mode-collapse, failure_mode/inference-latency-bottleneck]
  compares_against: [paper/diffusiondrive, paper/goalflow, paper/uniad]
  evaluated_on:
    - target: benchmark/navsim
      metrics: { PDMS: 89.0, EPDMS: 89.5, FPS: 59, Plan_FPS: 434 }
---

## Core Idea
Anchor-guided diffusion and flow-matching planners (such as [[diffusiondrive]] and [[goalflow]]) suffer from two coupled bottlenecks: (1) discrete anchor vocabularies fail on out-of-vocabulary test scenarios and impose a size-vs.-speed trade-off, and (2) iterative ODE/diffusion sampling accumulates discretization errors and latency. **MeanFuser** eliminates both with three lightweight designs trained purely via expert demonstrations (no PDM score supervision and camera-only ResNet-34 input):
1. **Gaussian Mixture Noise (GMN)**: Replaces fixed trajectory vocabularies and unimodal Gaussian noise with a continuous $K=8$ Gaussian mixture prior $p_0 = \sum_{k=1}^K \pi_k \mathcal{N}(\mu_k, \sigma_k^2 I)$ fitted via k-means over normalized expert trajectory displacements. Each component captures a continuous driving pattern and naturally spans differentiated driving styles (speed varying from 3.45 m/s to 9.11 m/s across components).
2. **MeanFlow Identity for One-Step Planning**: Instead of predicting an instantaneous velocity field $v(z_t, t)$ and integrating with multi-step ODE solvers, MeanFuser learns the interval-averaged velocity field $u_\theta(\tau_t, r, t \mid \mathbf{c})$ via the MeanFlow identity $u(z_t, r, t) = v(z_t, t) - (t - r)(v(z_t, t)\partial_z u + \partial_t u)$ using Jacobian-vector products (`torch.autograd.functional.jvp`) with stop-gradient targets, enabling single-step transport $x_1 = x_0 + u_\theta(x_0, 0, 1)$.
3. **Adaptive Reconstruction Module (ARM)**: Applies cross-attention over all parallel sampled proposals and BEV context $\mathbf{c}_{\text{bev}}$ to implicitly select a candidate or regenerate a higher-quality trajectory when all proposals are suboptimal, supervised strictly by expert L1 loss $\mathcal{L}_\tau$.

## Pre / Mid / Post-Training Breakdown
- **Scene Context Encoding**: Lightweight ResNet-34 camera-only image encoder + ego-state/command encoder (hidden dimension 128, 54.6M total parameters) with auxiliary lane-map decoding supervision ($\mathcal{L}_{\text{map}}$).
- **Mid-Training (Joint One-Step Flow & ARM)**: Trained end-to-end with AdamW (weight decay 0.1, cosine schedule from $2\times 10^{-4}$ with 3-epoch warm-up) under $\mathcal{L} = \lambda_1 \mathcal{L}_\tau + \lambda_2 \mathcal{L}_{\text{flow}} + \lambda_3 \mathcal{L}_{\text{map}}$. During training, $\mathcal{L}_{\text{flow}}$ is computed against the GMN component nearest to the ground-truth trajectory; at inference, 8 parallel proposals (4s horizon, 8 waypoints at 2 Hz) are generated in one step and fused/reconstructed by ARM.

## Key Results
- **NAVSIM v1 navtest** (ResNet-34, Camera-only): **89.0 PDMS** (NC 98.6, DAC 97.0, TTC 95.0, Comf. 100, EP 82.8), surpassing camera+LiDAR [[diffusiondrive]] (88.1) and [[goalflow]] (85.7) as well as camera-only [[uniad]] (83.4).
- **NAVSIM v2 navtest**: **89.5 EPDMS** (NC 98.3, DAC 97.2, DDC 99.6, TLC 99.8, EP 87.6, TTC 97.4, LK 97.3, HC 98.3, EC 88.2), outperforming [[diffusiondrive]] (88.3).
- **Inference Efficiency (NVIDIA H20)**: **59 FPS** total and **434 Plan FPS** (54.6M params), accelerating the planning module by **39.45x** over [[goalflow]] (11 Plan FPS) and **5.78x** over [[diffusiondrive]] (75 Plan FPS).
- **Ablations**: Adding vanilla MeanFlow to TransFuser lifts PDMS from 84.0 to 87.3 ($N_{\text{DAC}=0}=143$); GMN raises PDMS to 88.2 and slashes $N_{\text{DAC}=0}$ to 58; ARM further lifts PDMS to 89.0 and cuts $N_{\text{DAC}=0}$ to 48 (whereas naive proposal averaging collapses to 71.2 PDMS).

## Engineering Takeaways & Limitations
- Proves that continuous GMN priors + one-step MeanFlow can surpass anchor-guided camera+LiDAR diffusion planners while running nearly 6x faster in the planning head without relying on simulator reward distillation.
- **Limitations**: ARM fuses proposals into a single output trajectory, which prevents preserving explicit candidate hypotheses for downstream future-world-model verification (a limitation directly targeted by [[maneuverflow]]). Mixing weights $\pi_k$ are fixed uniformly ($\pi_k = 1$) rather than scene-conditioned.

## Graph Links
- Builds on [[diffusiondrive]], [[goalflow]]
- Uses technique: [[flow-matching-e2e-driving]]
- Addresses failure modes: [[mode-collapse]], [[inference-latency-bottleneck]]
- Compares against: [[diffusiondrive]], [[goalflow]], [[uniad]]
- Evaluated on: [[navsim]]
