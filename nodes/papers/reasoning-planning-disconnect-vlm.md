---
id: paper/reasoning-planning-disconnect-vlm
type: paper
title: "More Than Meets the Eye? Uncovering the Reasoning-Planning Disconnect in Training Vision-Language Driving Models"
date: "2025-10-06"
venue: "NeurIPS 2026"
arxiv_id: "2510.04532"
url: "https://arxiv.org/abs/2510.04532"
stage: [cross-cutting, mid-training]
paradigm: [vla]
read_status: skimmed
tags: [neurips-2026, reasoning-planning-disconnect, cot-ablation, nuplan, vlm]
summary: "Constructs a plan-aligned driving VQA/CoT corpus from nuPlan with clean information ablations to test whether natural-language reasoning in driving VLMs actually causally drives trajectory planning."
edges:
  contradicts: [paper/emma]
  uses_technique: [technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/reasoning-planning-disconnect, failure_mode/causal-confusion]
---

## Core Idea
Vision-Language Model (VLM) driving agents promise explainable end-to-end autonomy by first producing natural-language reasoning and then predicting trajectory planning. However, whether planning is causally driven by this reasoning remains a critical but unverified assumption. To investigate this, we build DriveMind, a large-scale driving Visual Question Answering corpus with plan-aligned Chain-of-Thought (CoT), automatically generated from nuPlan. Our data generation process converts sensors and annotations into structured inputs and, crucially, separates priors from to-be-reasoned signals, enabling clean information ablations. Using DriveMind, we train representative VLM agents with Supervised Fine-Tuning and Group Relative Policy Optimization and evaluate them with nuPlan's metrics. Our results, unfortunately, indicate a consistent causal disconnect in reasoning-planning: removing ego/navigation priors causes large drops in planning scores, whereas removing CoT produces only minor changes. Attention analysis further shows that planning primarily focuses on priors rather than the CoT. Based on this evidence, we propose the Reasoning-Planning Decoupling Hypothesis, positing that the training-yielded reasoning is an ancillary byproduct rather than a causal mediator. To enable efficient diagnosis, we introduce a novel, training-free probe that measures an agent's reliance on priors by evaluating its planning robustness against minor input perturbations. In summary, we provide the community with a new dataset and a diagnostic tool to evaluate the causal fidelity of future models.

## Pre / Mid / Post-Training Breakdown
- **Controlled Information Ablations**: Separates prior state inputs from to-be-reasoned scene signals to measure causal dependence between CoT output and planned waypoints.

## Engineering Takeaways & Limitations
- Establishes the foundational methodology for auditing whether a driving VLA's Chain-of-Thought is genuinely functional or decorative.

## Graph Links
- Connected nodes: [[causal-confusion]], [[emma]], [[reasoning-planning-disconnect]], [[vla-cot-adaptation]]
