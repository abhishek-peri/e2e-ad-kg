---
id: paper/dacer-f
type: paper
title: "Real-Time Generative Policy via Langevin-Guided Flow Matching for Autonomous Driving"
date: "2026-03-03"
venue: "arXiv"
arxiv_id: "2603.02613"
url: "https://arxiv.org/abs/2603.02613"
authors: "Tianze Zhu, Yinuo Wang, Wenjun Zou, Tianyi Zhang, Likun Wang, Letian Tao, Feihong Zhang, Yao Lyu, Shengbo Eben Li"
stage: [post-training]
paradigm: [diffusion-policy, rl-e2e]
read_status: deep-read
tags: [arxiv, flow-matching, online-rl, langevin-dynamics, real-time-control, actor-critic]
summary: "Integrates 1-step flow matching into pure online RL for autonomous driving by sampling dynamic target actions from a Q-induced energy distribution via Langevin dynamics, cutting inference latency by 84.0% (0.28 ms) while raising driving reward by 28.0% over DACER."
edges:
  uses_technique: [technique/flow-matching-e2e-driving, technique/closed-loop-rl-post-training]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck, failure_mode/mode-collapse]
  implements_practice: [practice/closed-loop-eval-harness]
---

## Core Idea
Generative diffusion policies capture complex multimodal driving actions and strengthen exploration in reinforcement learning, yet multi-step reverse SDE sampling introduces prohibitive inference latency for real-time closed-loop vehicle control. Applying deterministic ODE-based flow matching directly to **online RL** solves latency, but faces a fundamental obstacle: flow matching requires supervision samples from a stationary target distribution $p_{\text{target}}(a \mid s)$, which does not exist during online exploration. **DACER-F** (Diffusion Actor-Critic with Entropy Regulator via Flow Matching, Tsinghua University) resolves this by modeling the optimal policy as an implicit energy-based distribution $p(a \mid s) \propto \exp(Q(s, a) / \alpha)$ defined by a learned double-Q critic, and running **Langevin dynamics** ($N_l = 20$ steps) on replay-buffer actions to synthesize dynamic, high-Q, exploratory target actions $a^\star$. A conditional flow-matching velocity network $v_\theta(a_t, t, s)$ is then trained with a hybrid policy-gradient plus advantage-weighted flow-matching objective, enabling **single-step ODE inference at 0.28 ms** while retaining multimodal generative expressiveness.

## Pre / Mid / Post-Training Breakdown
- **Pure Online Off-Policy RL (Post-Training / End-to-End RL)**: Trained from scratch in the **GOPS** RL framework using standard experience replay and the relativistic adaptive gradient descent (RAD) optimizer, without offline expert demonstrations.
- **Double-Q Critic Learning**: Trains twin Q-networks $Q_{\phi_1}, Q_{\phi_2}$ with soft target copies $Q_{\bar{\phi}_1}, Q_{\bar{\phi}_2}$ via clipped Bellman MSE to mitigate Q-value overestimation.
- **Langevin-Guided Dynamic Target Generation**: Rather than greedy action-gradient ascent $a \leftarrow a + \nabla_a Q(s, a)$ (which collapses to narrow local modes), DACER-F updates replay actions via $a_t = a_{t-1} + \eta_a \nabla_a Q(s, a_{t-1}) + \sqrt{2 \eta_a \alpha}\,\xi$ with $\xi \sim \mathcal{N}(0, I)$, producing targets $a^\star$ that balance Q-maximization with stochastic exploration.
- **Hybrid Advantage-Weighted Flow Actor Loss**: Optimizes $J_F(\theta) = \mathbb{E}[-Q(s, \pi_\theta(s)) + \lambda_f \|v_\theta(s, a_t, t) - (a^\star - a_0)\|_2^2]$, where $\lambda_f \propto \mathrm{ReLU}(Q(s, a^\star) - Q(s, a_{\mathcal{B}}))$ gates flow imitation strictly to Langevin-improved actions. At deployment, actions $a = [\Delta a_x, \Delta \delta]$ are generated in a single Euler step from prior noise $a_0 \sim \mathcal{N}(0, I)$.

## Engineering Takeaways & Limitations
- **Higher Return, Faster Convergence, and MLP-Level Latency in Driving Sim**: On procedurally generated multi-lane highway and urban intersection scenarios (sparse/normal/dense traffic, 5 seeds), DACER-F reaches a final Total Average Reward (TAR) of **1238**, outperforming 20-step diffusion online RL **DACER** (967, **+28.0%**) and unimodal Gaussian **DSAC** (924, **+34.0%**). Its arrival rate stabilizes near-optimal in $1\times 10^5$ iterations and collision rate drops rapidly after 25,000 iterations without DACER's early collision spike.
- **84.0% Inference Speedup & 3.37x Faster Training**: On an RTX 3090 Ti / Core i9-12900K, 1-step DACER-F takes **0.28 ms** per action—**6.25x faster** than 20-step DACER (1.75 ms, an **84.0% reduction**) and nearly matching lightweight MLP DSAC (0.22 ms). Training iteration time drops from 70.1 ms (DACER) to **20.8 ms** (**3.37x faster**; DSAC is 11.7 ms).
- **Scales to High-Dimensional Continuous Control (DMC)**: Across 6 challenging DeepMind Control Suite tasks (5 seeds), DACER-F outperforms 7 baselines (DIPO, DSAC, QSM, DACER, SAC, SDAC, QVPO) on every task, achieving **775.8 ± 12.7** on `Humanoid-stand` (vs. DIPO 8.7, DACER 8.1, SAC 6.9), **226.5 ± 129.2** on `Humanoid-walk` (vs. DIPO 2.5), **879.2 ± 27.9** on `Dog-stand`, **788.7 ± 37.4** on `Dog-walk`, **585.4 ± 28.8** on `Dog-trot`, and **232.6 ± 27.3** on `Dog-run` (+39.0% over DIPO's 167.3).
- **Limitations**: Driving experiments use low-dimensional privileged vector observations (ego kinematics, reference waypoints, and up to $M=8$ surrounding vehicle states) in a procedural simulator rather than raw camera/LiDAR benchmarks (e.g., NAVSIM, Bench2Drive, or CARLA), and rely on a heavily hand-tuned 17-parameter reward/cost function plus a 20-step Langevin inner loop during training.

## Graph Links
- Techniques: [[flow-matching-e2e-driving]], [[closed-loop-rl-post-training]]
- Failure modes: [[inference-latency-bottleneck]], [[mode-collapse]]
- Practices: [[closed-loop-eval-harness]]
