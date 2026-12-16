---
id: paper/reinflow
type: paper
title: "ReinFlow: Fine-tuning Flow Matching Policy with Online Reinforcement Learning"
date: "2025-05-28"
venue: "NeurIPS 2025"
arxiv_id: "2505.22094"
url: "https://arxiv.org/abs/2505.22094"
code_url: "https://reinflow.github.io/"
authors: "Tonghe Zhang, Chao Yu, Sichang Su, Yu Wang"
stage: [post-training]
paradigm: [diffusion-policy, rl-e2e]
read_status: deep-read
tags: [neurips-2025, flow-matching, online-rl, ppo, rectified-flow, shortcut-models, noise-injection]
summary: "Enables stable online PPO fine-tuning of Rectified Flow and Shortcut Model policies down to 1 denoising step by injecting a lightweight learnable Markov Gaussian noise network for exact closed-form likelihood computation, boosting locomotion reward by +135.36% and manipulation success by +40.34% while cutting wall-clock time by 62.82% vs. DPPO."
edges:
  uses_technique: [technique/flow-matching-e2e-driving, technique/closed-loop-rl-post-training]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck, failure_mode/open-loop-closed-loop-gap, failure_mode/mode-collapse]
  related_to: [paper/flowr2a, paper/clear-rl-vla]
---

## Core Idea
Imitation-trained flow-matching policies (Rectified Flow, Shortcut Models) offer fast few-step action generation for continuous control, but plateau on mixed-quality demonstration data and lack a built-in exploration mechanism. Applying online policy-gradient RL directly to deterministic ODE flows is notoriously hard: continuous-time instantaneous change-of-variables requires costly Hutchinson trace estimation whose Monte Carlo and ODE discretization errors explode at small step counts ($K=1..4$), while deterministic transitions have degenerate likelihoods. **ReinFlow** (CMU, Tsinghua University & UT Austin, NeurIPS 2025) solves both exact likelihood evaluation and exploration by injecting a lightweight, learnable **Markov Gaussian noise network** $\sigma_{\theta'}(t_k, a^k, o)$ into each flow integration step: $a^{k+1} \sim \mathcal{N}(a^k + v_\theta(t_k, a^k, o)\Delta t_k, \sigma_{\theta'}^2(t_k, a^k, o))$. This converts any flow-matching policy into a discrete-time Markov process with an **exact closed-form joint log-probability** free of discretization or trace-estimation error—even at **1 denoising step**. Proving a Policy Gradient Theorem for Markov-process policies (Theorem 4.1), ReinFlow jointly optimizes the velocity field and noise network via clipped PPO (with optional per-symbol entropy or $W_2$ regularization) and discards the noise network at deployment to recover a deterministic, real-time flow policy.

## Pre / Mid / Post-Training Breakdown
- **Offline Imitation Pre-Training**: Pre-trains flow-matching base policies (**1-ReFlow** for OpenAI Gym locomotion; **Shortcut Models** and 1-ReFlow for Franka Kitchen and Robomimic visual manipulation) on mediocre or medium-expert demonstrations (200K–600K offline steps; action chunking size 4 for Gym/Kitchen/Can/Square and 8 for TwoArmTransport).
- **Online RL Post-Training (ReinFlow)**:
  1. **Noise-Injected Markov Rollouts**: Augments the pretrained velocity net $v_\theta$ with a compact noise net $\sigma_{\theta'}$ (1.22%–4.23% extra params on Gym 1-ReFlow; 5.46%–18.91% on manipulation Shortcut Models) conditioned on $(o, t)$ with bounded std $[\sigma_{\min}, \sigma_{\max}]$.
  2. **Exact Joint Likelihood & PPO Update**: Evaluates $\ln \pi(a^0, \dots, a^K \mid o; \theta, \theta') = \ln \mathcal{N}(0, I) + \sum_{k=0}^{K-1} \ln \mathcal{N}(a^{k+1} \mid a^k + v_\theta \Delta t_k, \sigma_{\theta'}^2)$ exactly and updates $\bar{\theta} = [\theta, \theta']$ via clipped PPO surrogate loss with advantage estimates (Theorem 4.1) plus optional per-symbol differential entropy regularization (default on state tasks) or tractable $W_2$ regularization.
  3. **Deterministic Deployment**: Discards $\sigma_{\theta'}$ after fine-tuning, restoring fast 1-to-4-step deterministic flow inference with zero test-time overhead.

## Engineering Takeaways & Limitations
- **Massive RL Gains with 62.82%–82.63% Wall-Clock Savings vs. DPPO**: On OpenAI Gym locomotion (Hopper, Walker2d, Ant, Humanoid), **ReinFlow-R** (Rectified Flow) boosts episode reward by an average **+135.36%** (e.g., Ant +225.81% to 4009.18; Humanoid +163.49% to 5076.12) while cutting wall-clock time by **82.63%** vs. diffusion RL baseline **DPPO** (11.56–30.92 s/iter vs. 99.05–109.57 s/iter). Across all tasks, wall time drops **62.82%** vs. DPPO.
- **1-Step Online RL on Sparse-Reward Visual Manipulation**: On Franka Kitchen and Robomimic visual tasks (Can, Square, Transport), **ReinFlow-S** (Shortcut Models) achieves an average **+40.34%** net success increase (**+45.77%** average across Robomimic visual tasks: Can 57.8% -> **98.5%**, Square 34.5% -> **74.7%** in **1 step**, and Transport 30.2% -> **88.7%** in **4 steps**), matching 5-step DDIM DPPO while saving **23.20%** compute time.
- **Key Design & Scaling Lessons for E2E Driving RL**: (1) Online RL provides an orthogonal scaling axis when offline demo scaling or extra denoising steps plateau; (2) conditioning the noise net on **both state and flow time $(o, t)$** beats state-only $(o)$ (Humanoid 5076.12 ± 37.47 vs. 4987.39 ± 97.82); (3) **entropy regularization** consistently beats $W_2$ proximity regularization in locomotion (explaining why offline-regularized FQL underperforms online ReinFlow); and (4) noise levels naturally decay as task success approaches 100%.
- **Limitations**: Evaluated on relatively small actor networks (0.31M–2.87M total params) in robotics/MuJoCo simulators rather than large flow-based driving VLAs; the on-policy PPO implementation prioritizes parallel sim wall-time over sample efficiency; and performance remains sensitive to task-specific noise bounds $[\sigma_{\min}, \sigma_{\max}]$.

## Graph Links
- Techniques: [[flow-matching-e2e-driving]], [[closed-loop-rl-post-training]]
- Failure modes: [[inference-latency-bottleneck]], [[open-loop-closed-loop-gap]], [[mode-collapse]]
- Related papers: [[flowr2a]], [[clear-rl-vla]]
