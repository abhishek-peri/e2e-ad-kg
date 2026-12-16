---
id: paper/comma-world-model-driving
type: paper
title: "Learning to Drive from a World Model"
date: "2025-04-27"
venue: "arXiv 2025"
arxiv_id: "2504.19077"
url: "https://arxiv.org/abs/2504.19077"
code_url: "https://github.com/commaai/openpilot"
authors: ["Mitchell Goff", "Greg Hogan", "George Hotz", "Armand du Parc Locmaria", "Kacper Raczy", "Harald Schäfer", "Adeeb Shihadeh", "Weixing Zhang", "Yassine Yousfi"]
stage: [pre-training, post-training]
paradigm: [world-model, imitation-learning]
eng_area: [simulation, training-infra, eval-harness]
read_status: deep-read
tags: [world-model, on-policy-training, future-anchoring, rectified-flow, dit, openpilot, information-bottleneck, reprojective-sim]
summary: "Demonstrates the first real-world ADAS driving policy trained purely on-policy inside a learned Future-Anchored Diffusion Transformer World Model, eliminating handcrafted driving rules and achieving 52.49% engaged distance across 40,026 openpilot trips."
edges:
  builds_on: [paper/gaia-1]
  uses_technique: [technique/flow-matching-e2e-driving, technique/world-model-pretraining, technique/closed-loop-rl-post-training]
  implements_practice: [practice/closed-loop-eval-harness, practice/shadow-mode-data-engine]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/open-loop-closed-loop-gap, failure_mode/sim-to-real-visual-gap]
  authored_by_org: [org/comma-ai]
  related_to: [blog/comma-openpilot-world-model-rl, paper/ad-r1]
---

## Core Idea
Pure off-policy behavioral cloning suffers from compounding covariate shift in closed-loop driving, while handcrafted simulators fail to match real-world visual and behavioral diversity. **comma.ai** proposes an end-to-end on-policy training architecture driven by real human fleet logs, comparing two data-driven state generators—depth-based **Reprojective Simulation** and a learned **Future-Anchored World Model** (a 500M-parameter 3D Diffusion Transformer trained with Rectified Flow). By prepending future frames and poses (`F = (f_s, f_e)`) to the World Model and equipping it with a joint **Plan Head**, the offline simulator naturally exerts **recovery pressure** toward real human future states, generating both closed-loop image rollouts and supervision targets (`a_hat^wp`) for an IMPALA-style distributed on-policy learner deployed directly to production `openpilot` vehicles.

## Pre / Mid / Post-Training Breakdown
- **World-Model Pre-Training (Future-Anchored DiT + Plan Head)**: Encodes 5 Hz `128x256` driving videos with a frozen Stable Diffusion VAE (`vae-ft-mse-840000-ema-pruned`, 8x8 spatial compression, 4 latent channels) across up to 400k 1-minute fleet segments and 250M / 500M / 1B DiT scales. Uses frame-wise triangular causal attention for KV-caching while prepending 1 s of future anchoring frames (`T < f_s < 9 s`). Trained jointly with Rectified Flow (`L_RF`) and a 5-hypothesis Multi-Hypothesis Planning loss (`L_T` with Laplace NLL) over a 10 s trajectory horizon, plus **noise-level augmentation** (`p = 0.3`, `Logit-Normal(0.0, 0.25)` on context frames) to prevent autoregressive rollout drift during 15-step Euler sequential sampling.
- **Vision Feature Extractor & Information Bottleneck (Mid-Training)**: Trains a supervised `FastViT` feature extractor predicting lane lines, road edges, lead car, and future trajectory, regularized with an additive white Gaussian noise **information bottleneck** (~700 bits per sample via `0.5 * log(1 + SNR)`) to prevent the downstream policy from exploiting simulator-specific reprojection or VAE artifacts ("shortcut learning").
- **On-Policy Policy Training (Post-Training)**: Freezes `FastViT` and trains a lightweight Transformer temporal policy over 2 s of features inside an IMPALA-style actor-learner loop with domain-randomized vehicle dynamics (steering delay, wind). Actors execute policy actions in the simulator while the Future-Anchored Plan Model supplies recovery action targets (`h^(pi, wp)`), teaching lane centering and impulse-conditioned lane changes with zero handcrafted driving rules.

## Key Ablations & Metrics
- **Open-Loop vs. Closed-Loop Paradox (MetaDrive Unit Tests + Holdout MAE, Table 2)**:
  - *Off-policy BC*: best holdout trajectory MAE (`0.361`) yet collapses in closed-loop MetaDrive (**5/24** lane centering, **8/20** lane change).
  - *Reprojective On-Policy*: `0.369` MAE, **24/24** lane centering, **20/20** lane change.
  - *World Model On-Policy*: `0.394` MAE, **24/24** lane centering, **19/20** lane change.
- **Real-World `openpilot` Field Deployment (~2 months, 500-user cohort, Table 3)**:
  - *Reprojective Policy*: 47,047 trips, **27.63%** engaged time, **48.10%** engaged distance.
  - *World Model Policy*: 40,026 trips, **29.92%** engaged time, **52.49%** engaged distance (+4.39 percentage points distance engagement over reprojection).
- **World Model Fidelity**: Baseline VAE test LPIPS is `0.148`; Pose Net verification across 1,500 rollouts confirms accurate pose tracking (`0.15995 m` lane-line MAE on VAE frames), though lateral noise-forced deviations (`+/- 0.5 m` over 25 steps) are simulated slightly below full commanded magnitude.

## Engineering Takeaways & Limitations
- **Reprojective Sim Ceilings**: Depth-based reprojection assumes static scenes (no reactive counterfactual traffic), breaks at night due to light-transport/reflection artifacts, caps translation range under ~4 m, and leaks pose-delta artifacts that policies exploit unless bottlenecked.
- **Future Anchoring as Self-Supervised Recovery Teacher**: Conditioning an offline DiT on future frames turns unlabelled human logs into a scalable recovery-action teacher without hand-coded planners or reward shaping.
- **Limitations**: Evaluates only lateral steering in the field (longitudinal control remained classical radar-based ACC), downsamples video to low-resolution `128x256` at 5 Hz, and still relies on supervised imitation of the World Model's Plan Head rather than multi-step RL optimization (later addressed in `openpilot 0.11.2`).

## Graph Links
- Organization: [[comma-ai]]
- Builds on: [[gaia-1]]
- Techniques: [[world-model-pretraining]], [[closed-loop-rl-post-training]]
- Practices: [[closed-loop-eval-harness]], [[shadow-mode-data-engine]]
- Addresses: [[causal-confusion]], [[open-loop-closed-loop-gap]], [[sim-to-real-visual-gap]]
- Related: [[comma-openpilot-world-model-rl]], [[ad-r1]]
