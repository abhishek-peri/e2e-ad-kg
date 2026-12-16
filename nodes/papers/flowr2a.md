---
id: paper/flowr2a
type: paper
title: "FlowR2A: Learning Reward-to-Action Distribution for Multimodal Driving Planning"
date: "2026-06-23"
venue: "NeurIPS 2026"
arxiv_id: "2606.24231"
url: "https://arxiv.org/abs/2606.24231"
stage: [mid-training, post-training]
paradigm: [diffusion-policy, rl-e2e]
read_status: skimmed
tags: [neurips-2026, flow-matching, reward-conditioned, multimodal-planning]
summary: "Reframes simulation rewards from discriminative vocabulary-scoring targets into generative conditions for a flow-matching decoder, unifying Hydra-style dense reward supervision with continuous trajectory generation."
edges:
  builds_on: [paper/hydra-mdp, paper/diffusiondrive]
  uses_technique: [technique/flow-matching-e2e-driving, technique/truncated-diffusion-planning, technique/multi-teacher-hydration-distillation]
  addresses_failure_mode: [failure_mode/mode-collapse, failure_mode/open-loop-closed-loop-gap]
---

## Core Idea
Multimodal driving planning faces a long-standing tension between two paradigms: scoring-based methods benefit from dense reward supervision but are confined to a fixed action vocabulary, while anchor-based methods generate proposals dynamically yet suffer from sparse supervision constrained to a single ground-truth trajectory. In this work, we propose FlowR2A, which resolves this tension by reframing simulation-based rewards from discriminative targets into generative conditions. By learning the reward-conditioned action distribution from dense trajectory-reward pairs with a flow-matching decoder, FlowR2A unifies the dense supervision of scoring-based methods with the proposal generation of anchor-based methods in a single generative model, forcing the model to internalize the correlation between an action and its outcomes in safety, progress, comfort, and rule compliance. To balance hard safety constraints against soft progress objectives, we introduce fine-grained per-timestep reward conditioning and reward noise augmentation. The generative formulation naturally supports controllable test-time sampling via reward guidance and anchored sampling, producing high-quality proposals. FlowR2A achieves state-of-the-art results on the NAVSIM v1 and v2 benchmarks, with multimodal proposals of substantially higher quality than prior methods.

## Pre / Mid / Post-Training Breakdown
- **Mid/Post-training**: Learns the reward-to-action distribution over dense trajectory-reward pairs via flow matching, letting test-time inference condition directly on high desired safety/progress rewards.

## Engineering Takeaways & Limitations
- Cleanly unifies the two dominant 2024-2025 planning paradigms: dense multi-metric simulator supervision (`[[hydra-mdp]]`) + continuous generative trajectory decoding (`[[diffusiondrive]]`).

## Graph Links
- Connected nodes: [[diffusiondrive]], [[hydra-mdp]], [[mode-collapse]], [[multi-teacher-hydration-distillation]], [[open-loop-closed-loop-gap]], [[truncated-diffusion-planning]]
