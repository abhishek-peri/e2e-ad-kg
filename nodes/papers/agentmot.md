---
id: paper/agentmot
type: paper
title: "AgentMoT: An Agentic Mixture-of-Transformers for End-to-End Autonomous Driving"
date: "2026-11-23"
venue: "arXiv 2026"
arxiv_id: "2611.30389"
url: "https://arxiv.org/abs/2611.30389"
authors: "Qihang Huang, Collister Chua, YuJie Yan, Shiyu Fang, Zhan Chen, Haoran Xu, Zirui Li, Chen Lv"
stage: [mid-training, post-training]
paradigm: [vla, world-model, rl-e2e]
read_status: deep-read
tags: [arxiv-2026, mixture-of-transformers, agentic-routing, self-scheduling, dual-loop-evolution, bench2drive]
summary: "Unifies direct-action, VLA, and world-action pathways inside a Mixture-of-Transformers with learned contextual-bandit routing, LoRA task delegation, execution-triggered self-scheduling, and dual-loop closed-loop evolution."
edges:
  uses_technique: [technique/agentic-self-improvement-harness, technique/adaptive-vla-efficiency, technique/latent-world-action-reasoning, technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck, failure_mode/reasoning-planning-disconnect, failure_mode/open-loop-closed-loop-gap]
  evaluated_on: [benchmark/bench2drive]
  implements_practice: [practice/agentic-closed-loop-flywheel, practice/closed-loop-eval-harness]
  related_to: [paper/rose-drive]
---

## Core Idea
**AgentMoT** embeds agentic reasoning, adaptive compute routing, and system self-scheduling directly inside an end-to-end **Mixture-of-Transformers (MoT)** architecture. Three jointly trained native driving pathways share an action expert and a Qwen3-VL-2B agent backbone: direct-action (`A`, BEV-to-action), vision-language-action (`VLA`, agent + action), and world-action (`WAM`, agent + world predicting six future BEV semantic maps + action). Guided by a **relative-capability principle** (comparing marginal driving benefit against compute or intervention cost), a lightweight 0.84M-parameter Router selects the native pathway, a LoRA-adapted task policy (`G`) chooses between native driving and structured skills, and a learned self-scheduler screens execution-layer wake-up requests to decide when to reconsider decisions—while mandatory interrupts can invoke two-view (front + rear) queries for events like emergency-vehicle yielding.

## Pre / Mid / Post-Training Breakdown
- **Mid-Training (Joint Open-Loop Initialization)**: Jointly trains `A`, `VLA`, and `WAM` pathways on PDM-Lite driving logs mixed with SimLingo VQA supervision and GPT-annotated skill-target labels for `G`; initializes the Router from pathway trajectory errors against PDM-Lite reference plans.
- **Post-Training Inner Loop (Closed-Loop Learning)**: Collects paired 3-second plan rollouts on CARLA training routes to train the Router via contextual-bandit regret minimization with latency penalties, post-trains `G`'s rank-64 LoRA task adapter with closed-loop task labels and KL regularization to prevent forgetting, and trains the self-scheduler with weighted BCE on logged agent-call outcomes.
- **Post-Training Outer Loop (Failure-Driven Skill & Harness Repair)**: Uses an LLM reviewer to attribute closed-loop failures between pathway/agent errors versus skill/execution errors, guiding human-reviewed coding-agent repairs to skills, execution feedback, and wake-up rules before generating fresh rollouts for the next round.

## Engineering Takeaways & Limitations
- **SOTA Bench2Drive Closed-Loop Results**: Reaches 94.48 DS / 85.45% SR on Bench2Drive v0.0.3 (89.48% mean multi-ability SR) and 92.33 DS / 82.73% SR on v0.0.4 (84.79% mean multi-ability SR), leading every official ability group among PDM-Lite-trained models.
- **Routing Beats Every Fixed Pathway While Halving Compute**: With skills disabled, learned routing reaches 89.70 DS / 73.64% SR (+1.79 DS and +4.09% SR over fixed WAM) by running cheap `A` on 54.84% of native plans (38.87 ms vs. 176.35 ms for WAM); combined with self-scheduling (cutting `G` calls by 82.84%), amortized model compute drops 50.51% from 209.25 ms to 103.57 ms/tick on RTX 5090.
- **Active Evidence Gathering Matters**: Removing two-view rear-camera queries drops 60-route SR by 10.0 percentage points (90% to 80%) and drops emergency-vehicle yielding mean DS from 100.0 to 70.0.
- **Limitations**: Outer-loop skill and execution-layer code repairs still rely on human review of coding-agent patches, and closed-loop validation is confined to CARLA Bench2Drive.

## Graph Links
- Techniques: [[agentic-self-improvement-harness]], [[adaptive-vla-efficiency]], [[latent-world-action-reasoning]], [[vla-cot-adaptation]]
- Practices: [[agentic-closed-loop-flywheel]], [[closed-loop-eval-harness]]
- Failure modes: [[inference-latency-bottleneck]], [[reasoning-planning-disconnect]], [[open-loop-closed-loop-gap]]
- Benchmarks & peers: [[bench2drive]], [[rose-drive]]
