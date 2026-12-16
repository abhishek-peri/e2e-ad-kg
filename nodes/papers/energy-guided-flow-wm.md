---
id: paper/energy-guided-flow-wm
type: paper
title: "Is Energy Guidance All You Need? Training-Free Norm Injection for Driving World Models"
date: "2026-07-12"
venue: "RSS 2026 Workshop"
arxiv_id: "2607.10781"
url: "https://arxiv.org/abs/2607.10781"
authors: "Xiyan Su, Frank Diermeyer, Markus Lienkamp"
stage: [post-training, pre-training]
paradigm: [world-model, diffusion-policy]
read_status: deep-read
tags: [rss-2026, flow-matching, world-model, energy-guidance, training-free, open-sora, mm-dit]
summary: "Applies training-free sampling-time energy guidance to a frozen rectified-flow Open-Sora 2.0 MM-DiT driving world model: cleanly steers the planned ego trajectory to a counterfactual braking target (1.3m vs. 13.6m error), but reveals a critical cross-stream coupling failure where the generated video does not follow (under 2% optical-flow change)."
edges:
  uses_technique: [technique/flow-matching-e2e-driving, technique/world-model-pretraining]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/reasoning-planning-disconnect]
  related_to: [paper/universe-vam, paper/comma-world-model-driving, paper/gaia-1]
---

## Core Idea
Video-diffusion driving world models generate realistic future sensor streams, but enforcing traffic rules and safety norms typically requires expensive backbone retraining or baked-in training-time conditioning on maps and agent bounding boxes. **Is Energy Guidance All You Need?** (Technical University of Munich, RSS 2026 Robot World Models Workshop) investigates whether driving norms can be injected **purely at sampling time without retraining** into a frozen rectified-flow driving world model that jointly denoises future video and a planned ego trajectory. Built on a post-trained **Open-Sora 2.0 MM-DiT + LoRA** backbone (frozen DC-AE image tokens + ego trajectory $(x, y, \theta, v) \in \mathbb{R}^{40 \times 4}$ in the planning/text stream, trained without map or agent conditioning), the method evaluates a differentiable driving-norm energy $\mathcal{E}(\hat{\mathbf{x}}_0)$ on the one-step clean ego estimate $\hat{\mathbf{x}}_0 = \mathbf{x}_t - t \mathbf{v}_\theta(\mathbf{x}_t, t)$ and maps its gradient back into a clipped velocity correction. The paper delivers both a proof-of-concept and a **crucial architectural diagnostic**: sampling-time energy readily steers the ego trajectory to an unseen counterfactual braking target, **yet the jointly denoised video fails to follow**, exposing weak cross-stream coupling in double-stream MM-DiT attention.

## Pre / Mid / Post-Training Breakdown
- **World Model Pre-Training / Adaptation**: Post-trains an **Open-Sora 2.0 MM-DiT** backbone with LoRA using a frozen DC-AE video encoder to jointly denoise future camera frames and a 40-step ego trajectory $(x, y, \theta, v)$ conditioned solely on observed past frames (zero map or bounding-box inputs). In the evaluated architecture, image and planning streams interact across **19 double-stream blocks** via joint self-attention while the **38 single-stream blocks** are bypassed.
- **Training-Free Post-Training / Sampling-Time Energy Guidance**: Using rectified flow ($\sigma_{\min} = 10^{-5}$), at each ODE integration step from $t=1$ to $0$:
  1. Computes the one-step clean trajectory prediction $\hat{\mathbf{x}}_0(\mathbf{x}_t, t) = \mathbf{x}_t - t\mathbf{v}_\theta(\mathbf{x}_t, t)$.
  2. Applies energy descent in clean-trajectory space: $\hat{\mathbf{x}}_0' = \hat{\mathbf{x}}_0 - \lambda(t)\nabla_{\hat{\mathbf{x}}_0}\mathcal{E}(\hat{\mathbf{x}}_0)$, where $\mathcal{E}$ is a weighted MSE attraction toward a counterfactual braking trajectory simulating a slow lead vehicle.
  3. Converts back to a guided velocity $\mathbf{v}' = (\mathbf{x}_t - \hat{\mathbf{x}}_0') / \max(t, t_{\min})$, using an asymmetric schedule $\lambda(t)$ that zeroes guidance near $t=1$ (letting global structure form) and near $t=0$ (avoiding $1/t$ blow-up), plus scale-free clipping relative to backbone velocity magnitude to prevent off-manifold drift.

## Engineering Takeaways & Limitations
- **Ego Trajectory Steers Cleanly Without Retraining**: Across **35 sampled clips** tested on a counterfactual rear-end braking target, sampling-time energy guidance steers the planned ego trajectory to end a mean **1.3 m** from the brake target, compared to **13.6 m** for the unguided rollout—demonstrating that a frozen rectified-flow world model can obey unseen driving norms purely at inference time.
- **Critical Negative Result — Video-Action Decoupling**: Despite joint self-attention across 19 double-stream MM-DiT blocks, the generated video **does not follow the steered braking trajectory**: per-frame optical flow of the guided video differs by **$\lesssim 2\%$** from the unguided video (statistically indistinguishable within across-clip spread), even when the counterfactual plan brakes sharply while the factual plan holds speed.
- **Architectural Root Cause & Proposed Remedies**: The authors attribute the cross-stream disconnect to bypassing Open-Sora 2.0's **38 single-stream blocks**, where visual and trajectory tokens would undergo deep shared denoising. They propose re-routing both streams through all 38 single-stream blocks to restore causal video-trajectory alignment, and outline a **gradient-projection priority hierarchy** (`safety >> traffic rules >> comfort`) so composed multi-norm energy fields cannot let comfort gradients override hard safety rules.
- **Limitations**: Evaluated on a single synthetic MSE braking energy across 35 clips without full visual-quality (FVD) or multi-norm closed-loop compliance metrics; deterministic ODE sampling lacks score-SDE stochastic self-correction to pull perturbed trajectories back onto the data manifold, and early one-step $\hat{\mathbf{x}}_0$ estimates remain noisy under multimodal futures.

## Graph Links
- Techniques: [[flow-matching-e2e-driving]], [[world-model-pretraining]]
- Failure modes: [[causal-confusion]], [[reasoning-planning-disconnect]]
- Related world models: [[universe-vam]], [[comma-world-model-driving]], [[gaia-1]]
