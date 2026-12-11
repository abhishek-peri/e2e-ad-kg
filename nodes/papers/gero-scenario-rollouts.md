---
id: paper/gero-scenario-rollouts
type: paper
title: "Generative Scenario Rollouts for End-to-End Autonomous Driving"
date: "2026-01-16"
venue: "NeurIPS 2026"
arxiv_id: "2601.11475"
url: "https://arxiv.org/abs/2601.11475"
stage: [mid-training, post-training]
paradigm: [vla, world-model, rl-e2e]
read_status: skimmed
tags: [neurips-2026, generative-rollouts, vla, closed-loop, bench2drive]
summary: "Plug-and-play framework (GeRo) enabling VLA models to jointly plan and generate language-grounded future traffic scenarios via autoregressive rollouts paired with RL for Bench2Drive closed-loop stability."
edges:
  uses_technique: [technique/latent-world-action-reasoning, technique/closed-loop-rl-post-training]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/open-loop-closed-loop-gap]
  evaluated_on:
    - target: benchmark/bench2drive
      metrics: { notes: "Closed-loop evaluation on Bench2Drive" }
  authored_by_org: [org/qualcomm-ai]
---

## Core Idea
Vision-Language-Action (VLA) models are emerging as highly effective planning models for end-to-end autonomous driving systems. However, current works mostly rely on imitation learning from sparse trajectory annotations and underutilize their potential as generative models. We propose Generative Scenario Rollouts (GeRo), a plug-and-play framework for VLA models that jointly performs planning and generation of language-grounded future traffic scenes through an autoregressive rollout strategy. First, a VLA model is trained to encode ego vehicle and agent dynamics into latent tokens under supervision from planning, motion, and language tasks, facilitating text-aligned generation. Next, GeRo performs language-conditioned autoregressive generation. Given multi-view images, a scenario description, and ego-action questions, it generates future latent tokens and textual responses to guide long-horizon rollouts. A rollout-consistency loss stabilizes predictions using ground truth or pseudo-labels, mitigating drift and preserving text-action alignment. This design enables GeRo to perform temporally consistent, language-grounded rollouts that support long-horizon reasoning and multi-agent planning. On Bench2Drive, GeRo improves driving score and success rate by +15.7 and +26.2, respectively. By integrating reinforcement learning with generative rollouts, GeRo achieves state-of-the-art closed-loop and open-loop performance, demonstrating strong zero-shot robustness. These results highlight the promise of generative, language-conditioned reasoning as a foundation for safer and more interpretable end-to-end autonomous driving.

## Pre / Mid / Post-Training Breakdown
- **Mid-training**: Supervises VLA latent tokens jointly with planning, agent motion, and language tasks.
- **Post-training**: Mixes autoregressive generative scenario rollouts with reinforcement learning to stabilize long-horizon closed-loop driving.

## Engineering Takeaways & Limitations
- Unlocks the generative rollout capacity already latent inside VLA backbones without heavy pixel video decoders.

## Graph Links
- Connected nodes: [[bench2drive]], [[causal-confusion]], [[closed-loop-rl-post-training]], [[latent-world-action-reasoning]], [[open-loop-closed-loop-gap]], [[qualcomm-ai]]
