---
id: paper/scene-adaptive-vla
type: paper
title: "Scene-Adaptive VLA: Efficient Autonomous Driving via Dynamic Layer Routing"
date: "2026-10-17"
venue: "NeurIPS 2026"
arxiv_id: "2610.24590"
url: "https://arxiv.org/abs/2610.24590"
stage: [post-training]
paradigm: [vla]
read_status: skimmed
tags: [neurips-2026, dynamic-layer-routing, efficient-vla, onboard-compute, energy]
summary: "Introduces structural dynamic layer routing for driving VLAs, skipping redundant transformer layers in simple driving scenes to cut onboard compute and battery draw without sacrificing explainability."
edges:
  uses_technique: [technique/adaptive-vla-efficiency]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck]
---

## Core Idea
Vision-Language-Action (VLA) models offer a promising paradigm for autonomous driving. However, the massive parameter scale of VLAs strains onboard computational resources during real-time inference. This directly increases energy consumption and limits vehicle battery range, making it critical to minimize computational overhead without compromising driving capability and explainability. Current research on efficient VLA-based driving focuses on sequential adaptation (\textit{e.g.}, Chain-of-Thought and token adjustment), leaving structural adaptation underexplored despite parameter redundancy across dynamic driving scenes. To address this gap, we propose Scene-Adaptive VLA, an efficient framework leveraging dynamic layer routing to adjust active parameters based on real-time scenes. Inspired by the temporal continuity of scenes and model predictive uncertainty, our approach characterizes model-perceived scene complexity via frame-level temporal scene variations and decision deviations. To uncover latent scene-to-parameter correspondences, we encode this characterization into scene-aware tokens, alongside two specialized queries. A budget-conditioned layer routing mechanism evaluates these refined queries to allocate a budget that determines the active parameter ratio and subsequently selects appropriate layer combinations. The entire framework is optimized end-to-end. Extensive evaluations on the Bench2Drive benchmark show that when adapted to a state-of-the-art VLA model, our approach significantly reduces inference-time computational overhead by 53.5\% with negligible degradation in driving and language capabilities. Code is available at https:github.com/yang-luvu/Scene-Adaptive-VLA.

## Pre / Mid / Post-Training Breakdown
- **Post-training / Structural Efficiency**: Complements token/CoT compression by dynamically adapting active network depth per driving scene complexity.

## Engineering Takeaways & Limitations
- Highlights vehicle energy/battery overhead alongside latency as a first-class engineering constraint for deploying large VLAs on automotive SoCs.

## Graph Links
- Connected nodes: [[adaptive-vla-efficiency]], [[inference-latency-bottleneck]]
