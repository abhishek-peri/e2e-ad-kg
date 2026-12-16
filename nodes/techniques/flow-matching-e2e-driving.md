---
id: technique/flow-matching-e2e-driving
type: technique
title: "Flow Matching & Rectified Flow Across Pre-, Mid-, and Post-Training"
stage: [pre-training, mid-training, post-training]
paradigm: [diffusion-policy, world-model, vla, rl-e2e]
tags: [flow-matching, rectified-flow, meanflow, discrete-flow, ode-planning, constraint-guidance, flow-rl]
summary: "Learns straight-line continuous or discrete probability paths from noise to driving trajectories, video futures, or actions—enabling 1–5 step real-time generation, constraint/CBF steering, and online RL alignment across the entire E2E driving stack."
edges:
  builds_on: [technique/truncated-diffusion-planning]
  addresses_failure_mode: [failure_mode/mode-collapse, failure_mode/inference-latency-bottleneck, failure_mode/causal-confusion]
---

## Overview
Flow Matching (FM) and Rectified Flow replace curved multi-step diffusion SDEs with straight velocity fields `dx/dt = v_theta(x_t, t, c)`, unlocking high-speed multimodal generation across all three training stages of end-to-end autonomous driving:

1. **Pre-Training (World Models & Data Adaptation)**: Joint video-action flow matching (`paper/simwam`, `paper/universe-vam`), rectified-flow latent dynamic world models (`paper/dynflowdrive`, `paper/minsu-wam-action-sensitive-bisimulation`), rectified-flow 4D/video simulation (`paper/comma-world-model-driving`), and rectified-flow frequency adaptation for OOD 3D detection (`paper/driveflow`).
2. **Mid-Training (Multimodal & 1-Step Trajectory Planning)**: Goal-conditioned 1-step flow (`paper/goalflow`), tokenized interactive CFG flow (`paper/flow-planner`), solver-free MeanFlow (`paper/meanfuser`, `paper/maneuverflow`), adaptive ODE step solvers (`paper/adaptive-timestep-flow`), discrete VLA flow matching (`paper/wam-flow`), and constraint-aware/EBM-guided flow (`paper/catg-flow-matching`, `paper/guideflow`).
3. **Post-Training (Online RL, GRPO, Reward & Safety Steering)**: Simulator-guided GRPO over discrete flow tokens (`paper/wam-flow`), reward-to-action conditional flow (`paper/flowr2a`), online actor-critic Langevin-guided flow (`paper/dacer-f`), learnable-noise Markov RL for flow policies (`paper/reinflow`), Control Barrier Function QP vector-field projection (`paper/barrier-flow-vla`), and training-free energy steering of rectified-flow world models (`paper/energy-guided-flow-wm`).
