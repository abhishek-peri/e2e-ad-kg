---
id: paper/coworld-vla
type: paper
title: "CoWorld-VLA: Thinking in a Multi-Expert World Model for Autonomous Driving"
date: "2026-05-11"
venue: "NeurIPS 2026"
arxiv_id: "2605.10426"
url: "https://arxiv.org/abs/2605.10426"
stage: [mid-training]
paradigm: [vla, world-model, diffusion-policy]
read_status: skimmed
tags: [neurips-2026, multi-expert, world-model, vla, diffusion-planner]
summary: "Extracts complementary world features (semantic interaction, geometry, dynamic evolution, ego tokens) via a multi-expert world model to explicitly condition a hierarchical diffusion planner."
edges:
  uses_technique: [technique/latent-world-action-reasoning, technique/truncated-diffusion-planning]
  addresses_failure_mode: [failure_mode/reasoning-planning-disconnect, failure_mode/mode-collapse]
---

## Core Idea
Vision-Language-Action (VLA) models have emerged as a promising paradigm for end-to-end autonomous driving. However, existing reasoning mechanisms still struggle to provide planning-oriented intermediate representations: textual Chain-of-Thought (CoT) fails to preserve continuous spatiotemporal structure, while latent world reasoning remains difficult to use as a direct condition for action generation. In this paper, we propose CoWorld-VLA, a multi-expert world reasoning framework for autonomous driving, where world representations serve as explicit conditions to guide action planning. CoWorld-VLA extracts complementary world information through multi-source supervision and encodes it into expert tokens within the VLA, thereby providing planner-accessible conditioning signals. Specifically, we construct four types of tokens: semantic interaction, geometric structure, dynamic evolution, and ego trajectory tokens, which respectively model interaction intent, spatial structure, future temporal dynamics, and behavioral goals. During action generation, CoWorld-VLA employs a diffusion-based hierarchical multi-expert fusion planner, which is coupled with scene context throughout the joint denoising process to generate continuous ego trajectories. Experiments on NAVSIM v1 & v2 demonstrate future-scene modeling capability and strong planning performance, including collision avoidance and trajectory accuracy. Ablation studies further validate the complementarity of expert tokens and their effectiveness as planning conditions for action generation. Code will be available at https://github.com/AFARI-Research/CoWorld-VLA.

## Pre / Mid / Post-Training Breakdown
- **Mid-training Architecture**: Factorizes latent world reasoning across specialized experts and feeds those explicit world conditions into a diffusion-based trajectory planner.

## Engineering Takeaways & Limitations
- Bridges the gap between abstract latent world tokens and continuous diffusion action generation via structured multi-expert conditioning.

## Graph Links
- Connected nodes: [[latent-world-action-reasoning]], [[mode-collapse]], [[reasoning-planning-disconnect]], [[truncated-diffusion-planning]]
