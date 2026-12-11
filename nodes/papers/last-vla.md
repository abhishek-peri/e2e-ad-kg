---
id: paper/last-vla
type: paper
title: "LaST-VLA: Thinking in Latent Spatio-Temporal Space for Vision-Language-Action in Autonomous Driving"
date: "2026-03-02"
venue: "NeurIPS 2026"
arxiv_id: "2603.01928"
url: "https://arxiv.org/abs/2603.01928"
stage: [mid-training]
paradigm: [vla, world-model]
read_status: skimmed
tags: [neurips-2026, latent-cot, spatio-temporal, vla, physics-grounded]
summary: "Shifts VLA driving reasoning from discrete textual CoT into a physics-grounded continuous latent spatio-temporal reasoning space to avoid perceptual-symbolic conflicts."
edges:
  uses_technique: [technique/latent-world-action-reasoning, technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/reasoning-planning-disconnect, failure_mode/inference-latency-bottleneck]
---

## Core Idea
While Vision-Language-Action (VLA) models have revolutionized autonomous driving by unifying perception and planning, their reliance on explicit textual Chain-of-Thought (CoT) leads to semantic-perceptual decoupling and perceptual-symbolic conflicts. Recent shifts toward latent reasoning attempt to bypass these bottlenecks by thinking in continuous hidden space. However, without explicit intermediate constraints, standard latent CoT often operates as a physics-agnostic representation. To address this, we propose the Latent Spatio-Temporal VLA (LaST-VLA), a framework shifting the reasoning paradigm from discrete symbolic processing into a physically grounded Latent Spatio-Temporal CoT. By implementing a dual-feature alignment mechanism, we distill geometric constraints from 3D foundation models and dynamic foresight from world models directly into the latent space. Coupled with a progressive SFT training strategy that transitions from feature alignment to trajectory generation, and refined via Reinforcement Learning with Group Relative Policy Optimization (GRPO) to ensure safety and rule compliance. \method~setting a new record on NAVSIM v1 (91.3 PDMS) and NAVSIM v2 (87.1 EPDMS), while excelling in spatial-temporal reasoning on SURDS and NuDynamics benchmarks.

## Pre / Mid / Post-Training Breakdown
- **Mid-training**: Constrains continuous latent CoT with explicit spatio-temporal dynamics so latent reasoning remains physically grounded rather than opaque.

## Engineering Takeaways & Limitations
- Addresses both textual CoT bottlenecks (semantic-perceptual decoupling) and unconstrained latent CoT flaws (physics-agnostic hidden states).

## Graph Links
- Connected nodes: [[inference-latency-bottleneck]], [[latent-world-action-reasoning]], [[reasoning-planning-disconnect]], [[vla-cot-adaptation]]
