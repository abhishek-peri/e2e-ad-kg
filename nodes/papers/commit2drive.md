---
id: paper/commit2drive
type: paper
title: "Commit2Drive: Perception-Grounded Language Decisions as Commitments for Trajectory Planning in Vision-Language-Action Driving Models"
date: "2026-11-25"
arxiv_id: "2611.34614"
url: "https://arxiv.org/abs/2611.34614"
stage: [mid-training]
paradigm: [vla]
read_status: skimmed
tags: [vla-driving, language-reasoning, trajectory-planning, interpretability]
summary: "Introduces Commit2Drive, coupling perception-grounded language decisions with trajectory planning in Vision-Language-Action models."
edges:
  addresses_failure_mode: [failure_mode/causal-confusion]
  uses_technique: [technique/vla-cot-adaptation]
---

## Core Idea
Addresses the loose coupling between language reasoning and trajectory generation in VLA models by treating language decisions as concrete semantic commitments that govern downstream path planning.

## Pre / Mid / Post-Training Breakdown
- Mid-Training: Jointly training vision-language decoders with action heads using explicit commitment tokens.

## Engineering Takeaways & Limitations
Binding language reasoning tightly to trajectory outputs improves model interpretability and reduces causal confusion.

## Graph Links
- Connected nodes: [[causal-confusion]], [[vla-cot-adaptation]]
