---
id: paper/adaptive-timestep-flow
type: paper
title: "Adaptive Time Step Flow Matching for Autonomous Driving Motion Planning"
date: "2026-02-10"
venue: "IEEE IV 2026"
arxiv_id: "2602.10285"
url: "https://arxiv.org/abs/2602.10285"
code_url: "https://flow-matching-self-driving.github.io/"
authors:
  - Ananya Trivedi
  - Anjian Li
  - Mohamed Elnoor
  - Yusuf Umut Ciftci
  - Avinash Singh
  - Jovin D'sa
  - Sangjae Bae
  - David Isele
  - Taskin Padir
  - Faizan M. Tariq
stage: [mid-training, post-training]
paradigm: [diffusion-policy]
read_status: deep-read
tags: [ieee-iv-2026, flow-matching, adaptive-timestep, variance-estimation, convex-qp, real-time, womd]
summary: "Pairs conditional flow matching with a jointly trained heteroscedastic variance estimator that adapts ODE integration steps online (avg 4.7 NFE) plus a 1 ms convex QP smoother, reaching 20 Hz (45 ms) on an RTX 3070 with lowest minFDE (0.09 m) and kinematic constraint violations on WOMD."
edges:
  uses_technique: [technique/flow-matching-e2e-driving, technique/vectorized-scene-planning]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck, failure_mode/long-tail-data-scarcity]
  related_to: [paper/goalflow]
---

## Core Idea
Diffusion planners require tens to hundreds of denoising steps, while consistency models require expensive manual noise-schedule tuning (taking ~5 days on 4x H100 GPUs per retraining run on WOMD) to balance runtime and multimodal quality. **Adaptive Time Step Flow Matching** solves the accuracy-vs.-latency trade-off without manual schedule tuning by combining three components for joint ego planning and multi-agent prediction (8s horizon, 80 timesteps):
1. **Motion Transformer (MTR) Scene Context Encoder**: Encodes 1s past states $(x, y, v_x, v_y)$ for ego and up to $N_o=5$ nearest agents (within 10 m), vectorized HD map polylines, and desired goal pose $s_e^g$ into a fixed-length context vector $c$.
2. **Variance-Adaptive Conditional Flow Matching**: Trains a U-Net velocity field $v_\theta(z_t, t \mid c)$ alongside a lightweight 4-layer MLP variance head $\sigma_\phi(z_t, t \mid c)$ on the U-Net bottleneck via heteroscedastic negative log-likelihood: $\mathcal{L}(v_\theta, \sigma_\phi) = \frac{\|z_1 - z_0 - v_\theta(z_t, t \mid c)\|^2}{2\sigma_\phi(z_t, t \mid c)} + \log \sigma_\phi(z_t, t \mid c)$. At inference, step size adapts online via $\epsilon_t = \max(\eta / \sigma_\phi, \epsilon_{\min})$ ($\eta=0.1, \epsilon_{\min}=0.01$), allocating finer steps in unfamiliar or highly interactive urban contexts and larger steps in familiar ones.
3. **Convex Quadratic Program (QP) Post-Processing**: Linearizes lateral acceleration, angular velocity, and final-pose goal tolerance ($r=0.1\text{ m}$) constraints around the flow output trajectory with slack variables and solves via OSQP in ~1–2 ms to enforce ride comfort and dynamic feasibility.

## Pre / Mid / Post-Training Breakdown
- **Mid-Training (Joint Encoder, Flow & Variance Head)**: Jointly optimizes $\mathcal{L}_{\text{total}} = \beta_1 \mathcal{L}_{\text{encoder}} + \beta_2 \mathcal{L}_{\text{flow}}$ on the Waymo Open Motion Dataset (WOMD) over linear rectified-flow interpolants $z_t = (1-t)z_0 + t z_1$, learning both the velocity field and local integration uncertainty simultaneously.
- **Post-Training / Online Refinement & Deployment**: Exports the U-Net decoder (base width 128, multipliers $(1,2,4)$) to ONNX/TensorRT and appends the linearized OSQP convex smoother at inference—running the complete pipeline at **~20 Hz (45 ms)** on a single NVIDIA RTX 3070 GPU.

## Key Results (Waymo Open Motion Dataset Validation)
- **Interactive Split**: Achieves lowest **minFDE (0.09 m)** (vs. Consistency-Guided 0.33 m, Transformer 1.09 m, DDPM-10 2.45 m, DDPM-20 2.21 m, DDIM 14.48 m), **0.92 m minADE**, lowest angle change (**0.31**), curvature (**0.48**), lateral acceleration violation (**0.12** vs. Consistency 3.82, NoQP 2.11, DDPM-10 32.61), and angular velocity violation (**0.71** vs. Consistency 1.47, NoQP 1.32), with **1.1%** collision rate (comparable to Consistency 0.8%).
- **Non-Interactive Split**: Lowest **minFDE (0.11 m)**, angle change (**0.29**), curvature (**0.55**), goal error (**0.11**), acceleration violation (**0.31**), and angular velocity violation (**0.77**), with **1.61 m minADE** and **2.4%** collision rate.
- **Runtime & Adaptive NFE (RTX 3070)**: **45 ± 4.9 ms** total latency at **4.7 ± 1.4 NFE**, matching 50-step Flow-Euler accuracy (**676 ± 25.3 ms**, 15x slower) while decisively outperforming fixed 5-step Flow-Euler (55 ms, 3x higher acceleration violations). QP refinement adds only ~2 ms (43 ms -> 45 ms) while slashing acceleration violations from 2.11 to 0.12 and minFDE from 0.40 m to 0.09 m.

## Engineering Takeaways & Limitations
- Heteroscedastic flow-loss variance prediction is a clean, drop-in mechanism for **compute-adaptive ODE stepping**—automatically spending more NFEs on long-tail/interactive scenes without expensive noise-schedule retraining.
- Pairing learned generative planners with a sub-2 ms linearized OSQP convex QP eliminates kinematic jitter and guarantees tight goal adherence without slowing down 20 Hz real-time loops.
- **Limitations**: Evaluated exclusively in open-loop on WOMD using pre-extracted vectorized HD map polylines and ground-truth end-pose goals (no raw camera/LiDAR perception or closed-loop simulation yet); obstacle avoidance is not yet explicitly enforced inside the QP constraints.

## Graph Links
- Uses techniques: [[flow-matching-e2e-driving]], [[vectorized-scene-planning]]
- Addresses failure modes: [[inference-latency-bottleneck]], [[long-tail-data-scarcity]]
- Related to: [[goalflow]]
