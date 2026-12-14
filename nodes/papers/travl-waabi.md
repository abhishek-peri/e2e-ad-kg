---
id: paper/travl-waabi
type: paper
title: "Rethinking Closed-loop Training for Autonomous Driving (TRAVL)"
date: "2023-06-27"
venue: "ECCV 2022"
arxiv_id: "2306.15713"
url: "https://arxiv.org/abs/2306.15713"
authors: ["Chris Zhang", "Runsheng Guo", "Wenyuan Zeng", "Yuwen Xiong", "Binbin Dai", "Rui Hu", "Mengye Ren", "Raquel Urtasun"]
stage: [post-training, mid-training]
paradigm: [rl-e2e, world-model]
eng_area: [simulation, training-infra, eval-harness]
read_status: deep-read
tags: [eccv-2022, waabi, travl, trajectory-value-learning, counterfactual-rollouts, closed-loop-rl, scenario-design]
summary: "Waabi's foundational closed-loop RL study proving that targeted behaviorally diverse scenarios beat free-flow traffic, and introducing TRAVL—a trajectory-space Q-learning planner accelerated by cheap counterfactual short-term rollouts."
edges:
  uses_technique: [technique/closed-loop-rl-post-training, technique/agentic-self-improvement-harness]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/open-loop-closed-loop-gap, failure_mode/long-tail-data-scarcity]
  implements_practice: [practice/agentic-closed-loop-flywheel, practice/closed-loop-eval-harness, practice/anchor-vocabulary-trajectory-head]
  authored_by_org: [org/waabi]
---

## Core Idea
Open-loop behavior cloning suffers from severe covariate shift upon closed-loop deployment, while naive model-free RL in control space (throttle/steering) lacks multi-step lookahead and requires prohibitively slow trial-and-error. **TRAVL (Trajectory Value Learning)** makes two foundational contributions: (1) an empirical study of closed-loop training benchmark design showing that **procedurally generated targeted interaction scenarios** with high **behavioral diversity** outperform generic free-flow traffic—even when tested on free-flow traffic; and (2) an off-policy RL planner that scores ~10k map-conditioned Frenet trajectories directly via a decomposed $Q_\theta(s,\tau) = R_\theta(s,\tau) + V_\theta(s,\tau)$ network, augmented with cheap non-reactive **counterfactual rollouts** for dense supervision of the short-term cost-to-come $R_\theta$.

## Pre / Mid / Post-Training Breakdown
- **State Representation & Architecture**: Rasterizes HD map primitives ($M$ channels), past $T'$ seconds of ego and actor bounding boxes, and BEV coordinate channels into $\mathbb{R}^{H \times W \times (2T'+M+2)}$ fed through a ResNet-style CNN backbone producing feature map $\mathbf{F} \in \mathbb{R}^{\frac{H}{8}\times\frac{W}{8}\times C}$. For any candidate trajectory $\tau$, indexes $\mathbf{F}$ at each waypoint $(x^t, y^t)$, concatenates trajectory kinematics $(x^t, y^t, v^t, a^t, \theta^t, \kappa_t, \dot{\kappa}_t)$, and passes through two 3-layer MLPs predicting short-term cost-to-come $R_\theta(s,\tau)$ and long-term cost-to-go $V_\theta(s,\tau)$.
- **Frenet Trajectory Sampler & MPC Inference**: Samples ~10,000 physically feasible bicycle-model trajectories per step (quartic longitudinal speed splines + quintic lateral offset splines in Frenet frame), picks $\tau^* = \arg\max_{\tau \in \mathcal{T}} Q_\theta(s,\tau)$, and executes only the initial segment before replanning (MPC).
- **Closed-Loop RL with Counterfactual Supervision**: Combines off-policy Bellman Q-learning over real simulator replay transitions with a **Counterfactual Reward Loss** supervising $R_\theta(s,\tau')$ on imagined trajectories $\tau' \sim \mu(\tau' \mid s)$ assuming non-reactive background actors over the short horizon—proven (Theorem 3.1) to converge to optimal $Q^*$ under decaying weight $\alpha_k$, while avoiding long-horizon world-model compounding errors.
- **Closed-Loop Scenario Benchmark**: Compares Free-Flow (834 train / 274 test) against Targeted scenarios (783 train / 256 test across 24 scenario types combining 3 ego intentions × 5 actor behavior patterns, split via combinatorial all-pairs testing to prevent train-test leakage).

## Key Ablations & Metrics
- **Targeted Benchmark Comparison (Table 1)**:
  - **TRAVL (Ours)**: Pass Rate **0.865**, Collision Rate **0.026**, Progress **230 m**, MinTTC **0.82 s**, MinDist **12.62 m**.
  - `RAINBOW3 + Trajectory (T)`: Pass **0.814**, Collision **0.048**, MinTTC **0.45 s**, MinDist **9.70 m**.
  - `Imitation Learning (T / C)`: Pass **0.617 / 0.545**, Collision **0.261 / 0.177**, MinTTC **0.00 s**.
  - `PPO (T / C)` & `A3C (T / C)`: Pass **0.273–0.362** (T) / **0.173–0.224** (C); on-policy RL takes ~10x longer even to overfit a single scenario.
- **Targeted vs. Free-Flow Training (Table 2)**: Training TRAVL on **Targeted** scenarios yields **0.903 Pass Rate / 0.089 Collision** on Free-Flow test (vs. **0.784 / 0.198** when trained on Free-Flow itself!) and **0.865 / 0.026** on Targeted test (vs. **0.696 / 0.177**).
- **Behavioral vs. Map Diversity (Table 3)**: Under a fixed scenario count, **Behavioral Variation** alone achieves **0.872 Pass / 0.022 Collision** vs. **Map Variation** alone at **0.738 Pass / 0.070 Collision**; combining both maximizes safety margins (**MinTTC 0.82 s**, **MinDist 12.6 m**).

## Engineering Takeaways & Limitations
- **Plan in Trajectory Space, Not Control Space**: Switching every baseline (IL, PPO, A3C, RAINBOW3) from instantaneous throttle/steer (`C`) to Frenet trajectory actions (`T`) dramatically improves pass rate and long-horizon reasoning.
- **Targeted Behavioral Diversity > Raw Mileage**: Monotonous free-flow logs starve closed-loop RL of interaction signal; parameterized scenario families covering core maneuver primitives act as a basis spanning real driving.
- **Limitations**: Evaluated in a highway bounding-box simulator using IDM/MOBIL background agents without raw camera/LiDAR sensor simulation; non-reactive counterfactual rollouts are restricted to short-term cost-to-come $R_\theta$ and cannot capture interactive multi-agent negotiation over long horizons.

## Graph Links
- Organization: [[waabi]]
- Techniques: [[closed-loop-rl-post-training]], [[agentic-self-improvement-harness]]
- Practices: [[agentic-closed-loop-flywheel]], [[closed-loop-eval-harness]], [[anchor-vocabulary-trajectory-head]]
- Failure Modes: [[causal-confusion]], [[open-loop-closed-loop-gap]], [[long-tail-data-scarcity]]
