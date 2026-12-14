---
id: paper/ria-world-model
type: paper
title: "Reason–Imagine–Act: Closed-Loop LLM Decision Making with World Models for Autonomous Driving"
date: "2026-05-19"
venue: "IEEE ITSC 2026"
arxiv_id: "2605.24004"
url: "https://arxiv.org/abs/2605.24004"
code_url: "https://github.com/pku-smart-city/source_code/tree/main/RIA"
authors: ["Zhengqi Sun", "Yiwen Sun", "Boxuan Liu", "Tailai Chen", "Tianxu Guo", "Jiabin Liu"]
stage: [post-training, mid-training]
paradigm: [vla, world-model, dual-system]
eng_area: [safety-guardrails, simulation, architecture]
read_status: deep-read
tags: [itsc-2026, world-model-verification, llm-driving, closed-loop, carla, think-before-acting]
summary: "Couples an inference-time LLM decision reasoner with a compact action-conditioned RSSM world model to perform 1-second counterfactual safety rollouts over candidate sub-actions and feed physical verification outcomes back into the LLM loop."
edges:
  uses_technique: [technique/agentic-self-improvement-harness, technique/latent-world-action-reasoning, technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/reasoning-planning-disconnect, failure_mode/open-loop-closed-loop-gap]
  implements_practice: [practice/closed-loop-eval-harness, practice/agentic-closed-loop-flywheel]
  related_to: [paper/safedrivevla, paper/agentworld]
---

## Core Idea
Pure LLM driving policies act as a "brain in a vat"—generating semantically coherent commands that are kinematically or dynamically unsafe—while driving world models are typically used offline for pixel video synthesis rather than online execution verification. **Reason–Imagine–Act (RIA)** bridges semantic intent and physical feasibility in a closed inference-time loop without policy fine-tuning: at each step, the LLM (**Reason**) selects a discrete action template and sub-action intensity candidates, a compact action-conditioned latent world model (**Imagine**) rolls out 1-second physical futures for each candidate, and a deterministic safety scorer (**Act**) picks the safest executable sub-action for the Traffic Manager controller while returning physical verification feedback to the LLM's memory buffer for iterative self-correction.

## Pre / Mid / Post-Training Breakdown
- **World Model Pre-Training (Structured RSSM)**: Operates on compact structured states $s_t$ (ego kinematics, road topology/signals/boundaries, surrounding agent poses/velocities) rather than pixels so lane departure, front-gap collapse, and stop-line risks are directly computable. Decouples spatial **social attention** (ego-to-neighbor interaction risk weighting) from temporal **GRU recurrence** and predicts **residual next-state deltas** $\hat{s}_{t+1} = s_t + g_{\text{dec}}(h_t, z_t, a_t)$ for action-sensitive rollout stability. Trained with discounted multi-step MSE + latent KL loss on CARLA TM rollouts augmented with $\epsilon=0.2$ noise exploration and critical pre-failure boundary windows.
- **Inference-Time Closed-Loop Verification (Reason–Imagine–Act)**:
  1. **Reason**: DeepSeek V3.2 API receives structured scene state, recent behavior + verification memory, and a JSON schema prompt, selecting one of 7 discrete templates (`stop`, `speed up`, `speed down`, `maintain speed`, `lane changing left/right`, `normal behavior`) mapped to compact sub-action intensity groups (e.g., soft/base/hard triplets).
  2. **Imagine**: The RSSM updates its belief state and unrolls $H$ steps (1 s horizon) for each candidate sub-action $u_t^{(j)}$.
  3. **Act & Feedback**: Scores each rollout via $C(\hat{\tau}_t^{(j)}) = p_{\text{crit}} + p_{\text{dist}} + p_{\text{lane}}$ (heavy penalty for $d_{\min} < 3.0\text{ m}$, quadratic clearance below $8.0\text{ m}$, and template-conditioned lateral offset penalty), guarded by pre-rollout imminent-collision short-circuits and post-scoring hard overrides. Maps the selected sub-action and 4 bucketized WM risk hints (`gap`, `TTC`, `static obstacle`, `lane offset`) into low/medium/high-risk CARLA TM execution modes, and feeds a compact physical feedback summary back to the LLM.

## Key Ablations & Metrics
Evaluated on **1,000 randomized point-goal navigation episodes** in **CARLA 0.9.15** across multiple towns ($N_v=30$ vehicles, $N_p=8$ pedestrians, privileged state interface, zero policy fine-tuning):
- **Full RIA (`LLM+WM`) vs. `LLM w/o WM verification`**:
  - Route Completion (RC): **80.05%** vs. **61.21%** (+18.84 pp).
  - Arrival Rate (AR): **51.10%** vs. **30.20%** (+20.90 pp).
  - Collision Rate (ColR): **0.20%** vs. **0.40%** (-50% relative).
  - Off-road/route (OffR): **0.19** vs. **0.28**; Hard-brake/route (HB): **24.58** vs. **207.41** (-88%); High-jerk/route (HJ): **54.77** vs. **87.85**; Mean Absolute Jerk (MAJ): **31.21** vs. **97.43**.
- **Vs. Training-Free Baselines (Table III)**:
  - `CARLA TM`: RC **46.47%**, AR **13.40%**, ColR **16.00%**, RedL **0.75**, Stop **0.12**, OffR **0.00**, HB **33.80**, HJ **181.87**, MAJ **72.80**.
  - `MADA`: RC **21.88%**, AR **22.40%**, ColR **53.00%**, RedL **0.30**, Stop **0.19**, OffR **1.71**, HB **289.40**, HJ **158.62**, MAJ **51.30**.
  - `RIA` achieves the strongest RC, AR, ColR, RedL (**0.01**), Stop (**0.09**), HB, HJ, and MAJ, with only a small OffR trade-off vs. native TM (0.19 vs. 0.00).

## Engineering Takeaways & Limitations
- **Rank-Oriented Latent WMs Beat Pixel Generation for Online Safety**: Prioritizing 1-second geometric accuracy and near-failure boundary transitions in structured state space lets an online world model reliably rank candidate sub-actions without pixel rendering overhead.
- **Persistent Physical Feedback Stops Oscillation**: Returning verification rejection summaries to the LLM memory prevents repeated unsafe intent proposals and slashes hard-braking events by 88%.
- **Limitations**: Relies on privileged simulator state rather than raw camera/LiDAR perception, delegates continuous control to CARLA Traffic Manager rather than end-to-end trajectory execution, and depends on cloud LLM API inference (DeepSeek V3.2) whose real-time latency on hardware is not profiled.

## Graph Links
- Techniques: [[agentic-self-improvement-harness]], [[latent-world-action-reasoning]], [[vla-cot-adaptation]]
- Practices: [[closed-loop-eval-harness]], [[agentic-closed-loop-flywheel]]
- Failure Modes: [[reasoning-planning-disconnect]], [[open-loop-closed-loop-gap]]
- Related Papers: [[safedrivevla]], [[agentworld]]
