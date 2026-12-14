---
id: paper/llm-attacker
type: paper
title: "LLM-attacker: Enhancing Closed-loop Adversarial Scenario Generation for Autonomous Driving with Large Language Models"
date: "2025-01-27"
venue: "IEEE T-ITS 2025"
arxiv_id: "2501.15850"
url: "https://arxiv.org/abs/2501.15850"
authors: ["Yuewen Mei", "Tong Nie", "Jian Sun", "Ye Tian"]
stage: [post-training]
paradigm: [rl-e2e]
eng_area: [simulation, eval-harness]
read_status: deep-read
tags: [ieee-tits-2025, adversarial-scenarios, llm-agents, closed-loop-training, metadrive, multi-agent]
summary: "Coordinates three LLM agents (Initialization, Reflection, Modification) to iteratively evolve executable attacker-identification code, then couples multi-attacker trajectory optimization with closed-loop RL adversarial training—cutting ego collision rates roughly in half."
edges:
  uses_technique: [technique/agentic-self-improvement-harness, technique/generative-adversarial-sim-rl, technique/closed-loop-rl-post-training]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity, failure_mode/causal-confusion]
  implements_practice: [practice/agentic-closed-loop-flywheel, practice/closed-loop-eval-harness]
  related_to: [paper/evodrive]
---

## Core Idea
Adversarial scenario generation turns common traffic logs into rare safety-critical corner cases by perturbing background vehicle trajectories, yet prior methods rely on manual or heuristic attacker selection (e.g., minimum TTC or kinetic field) and expensive generative models (diffusion/VAE) that are too slow for closed-loop policy training. **LLM-attacker** closes this loop in two stages: (1) a collaborative three-agent LLM pipeline (**Initialization**, **Reflection**, **Modification**) iteratively writes and refines executable Python scoring code that identifies the optimal $N$ adversarial background vehicles from real-world traffic scenes, guided by simulator attack-success-rate feedback; and (2) a lightweight Bayesian trajectory optimizer backed by pre-trained DenseTNT candidate rollouts continuously adapts multi-attacker trajectories as the ego RL policy evolves during closed-loop adversarial training.

## Pre / Mid / Post-Training Breakdown
- **Offline Agentic Code Evolution (Attacker Identifier)**: Runs a local LLaMA-3.1-8B model across $Z=8$ iterations with Best-of-$N$ sampling ($Q=11$ candidates/iteration), memory of prior functions and success rates, and a **Local Optimization** schedule (tuning weights first once attack rate passes a threshold, only permitting structural rewrites after $Q/2$ stalled attempts). Converges to $\ge 83\%$ attack success across three independent runs (~4.42 hours total per run on a single RTX 4000).
- **Closed-Loop Multi-Attacker Trajectory Generation**: Factorizes multi-attacker collision maximization using DenseTNT probabilistic motion forecasts $\mathbb{P}(Y_i^{\text{adv}} \mid X)$ and rolling ego trajectories from the policy replay buffer $\mathcal{D}$, dynamically recomputing adversarial trajectories as the TD3 ego policy improves.
- **Post-Training (Adversarial RL)**: Trains a TD3 end-to-end RL policy (2D LiDAR + ego state + navigation -> steering/throttle/brake) in MetaDrive on 385 Waymo Open Motion Dataset (WOMD) replay scenes augmented with closed-loop generated single-attacker (`LLM-I`) or dual-attacker (`LLM-II`) scenarios.

## Key Ablations & Metrics
Evaluated on 485 WOMD scenarios imported into MetaDrive (385 train, 100 held-out test across normal, 1-attacker, and 2-attacker suites):
- **Attacker Identification Effectiveness (2 Attackers)**: `LLM-attacker` achieves **90.42%** attack success on Log ego and **50.83%** on RL ego, outperforming Kinetic Field (83.13% / 44.58%), Min TTC (76.25% / 45.42%), and Random (38.96% / 26.88%) at **0.263 s/scenario**.
- **Behavioral Realism**: Lowest **Abnormal Jerk Rate (1.836%)** vs. Kinetic Field (1.864%), Min TTC (1.961%), and Random (3.155%), with low acceleration KL divergence (**0.0112**).
- **Attacker Count Scaling**: Moving from 1 to 2 attackers delivers the largest jump (Log: 63.54% -> 90.42%, RL: 45.00% -> 50.83%); 3–5 attackers yield marginal gains on RL (54.79% plateau) while more than doubling compute (0.263 s -> 0.535 s).
- **Closed-Loop Adversarial Training (`LLM-II` vs. `Replay`)**:
  - Normal test crash rate: **8.81 ± 1.64%** vs. **22.61 ± 5.12%** (route completion 75.37% vs. 74.48%).
  - 1-Attacker test crash rate: **18.00 ± 1.72%** vs. **40.25 ± 6.65%** (route completion 72.60% vs. 68.52%).
  - 2-Attacker test crash rate: **23.79 ± 1.32%** vs. **45.07 ± 7.01%** (route completion 70.92% vs. 65.80%).
  - `LLM-I` achieves the highest route completion across all three test sets (78.61% / 75.16% / 72.82%), while `LLM-II` cuts collisions roughly in half across every split.

## Engineering Takeaways & Limitations
- **Evolve Code, Not Per-Frame LLM Calls**: Using LLMs offline to evolve a fast, deterministic attacker-identification function avoids per-step LLM inference latency during RL training (0.263 s/scene for two attackers).
- **Conservatism Trade-off**: Stronger dual-attacker adversarial pressure (`LLM-II`) cuts crash rates dramatically but induces slightly more conservative driving (lower route completion than `LLM-I`), highlighting the need to balance adversarial curriculum intensity.
- **Limitations**: Assumes conditional independence among multiple attackers' future trajectories during Bayesian factorization, omits explicit traffic-rule constraints during perturbation, and evaluates only a 2D-LiDAR TD3 policy in MetaDrive rather than vision-based E2E planners.

## Graph Links
- Techniques: [[agentic-self-improvement-harness]], [[generative-adversarial-sim-rl]], [[closed-loop-rl-post-training]]
- Practices: [[agentic-closed-loop-flywheel]], [[closed-loop-eval-harness]]
- Failure Modes: [[long-tail-data-scarcity]], [[causal-confusion]]
- Related Papers: [[evodrive]]
