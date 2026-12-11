---
id: paper/triplet-incremental-driving-vlm
type: paper
title: "From Foundation VLM to Versatile Driving VLM: A Triplet Incremental Training Approach"
date: "2026-11-12"
venue: "CoRL 2026"
arxiv_id: "2611.16727"
url: "https://arxiv.org/abs/2611.16727"
stage: [mid-training]
paradigm: [vla]
read_status: skimmed
tags: [corl-2026, driving-vlm, metric-depth, incremental-training, 3d-grounding]
summary: "Shows off-the-shelf foundation VLMs already generalize well to driving once precise metric depth is injected via a non-intrusive Triplet Incremental Training Framework."
edges:
  uses_technique: [technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/reasoning-planning-disconnect, failure_mode/long-tail-data-scarcity]
---

## Core Idea
Adapting general Vision-Language Models (VLMs) to Autonomous Driving (AD) is thought to require heavy 3D spatial priors or intrusive architectural overhauls to compensate for a lack of spatial grounding. In this work, we present a counterintuitive pilot study: off-the-shelf general VLMs already exhibit remarkable adaptability across diverse driving tasks, while precise metric depth remains the primary missing link, a bottleneck readily addressable via onboard sensors and depth foundation models. To this end, we introduce the Triplet Incremental Training Framework, a non-intrusive paradigm that seamlessly instills 3D geometric awareness into a general VLM backbone while fully preserving its open-world capabilities. Driven by automatically constructed (image, depth, QA pair) triplets, our framework operates via a unified tri-stream training pipeline: an unfrozen primary VLM stream to adapt to driving tasks, an auxiliary depth stream that guides the visual backbone to implicitly imagine 3D scene geometry via explicit geometric constraints, and a frozen twin VLM stream employing logit-level KL distillation to prevent semantic drift. Crucially, the auxiliary depth branch is discarded during deployment, ensuring the enhanced geometric awareness comes with zero inference overhead. We evaluate our framework across four major benchmarks targeting four diverse capabilities spanning 3D spatial perception, driving-oriented language reasoning, end-to-end planning, and general multimodal understanding. Our approach outperforms state-of-the-art driving VLMs, rivals domain-specific expert models in 3D perception, and successfully retains its original general reasoning capabilities. This demonstrates that Triplet Incremental Training offers a unified, deployment-ready paradigm for transforming general foundation models into robust driving intelligences.

## Pre / Mid / Post-Training Breakdown
- **Pre-training**: Starts from off-the-shelf general-purpose foundation VLMs without intrusive architectural rewrites.
- **Mid-training**: Uses a Triplet Incremental Training paradigm pairing onboard sensors / depth foundation models to inject 3D metric geometry.

## Engineering Takeaways & Limitations
- Challenges the assumption that driving VLMs require heavy custom 3D architectures; metric depth is the primary missing geometric signal.
- Preserves general VLM world knowledge while steadily adding driving-specific 3D awareness.

## Graph Links
- Connected nodes: [[long-tail-data-scarcity]], [[reasoning-planning-disconnect]], [[vla-cot-adaptation]]
