---
id: practice/shadow-mode-data-engine
type: practice
title: "Shadow-Mode Mining & Iterative Long-Tail Data Engine"
stage: [pre-training, mid-training]
eng_area: [data-engine, labeling-curation]
tags: [data-engine, active-learning, shadow-mode, hard-mining, curation]
summary: "Continuously mine disengagement, divergence, and rare-scenario clips from fleet shadow mode, auto-label via offline foundation teachers, and rebalance training mixtures."
edges:
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity, failure_mode/causal-confusion]
---

## Problem & Production Context
Uniformly sampling fleet driving data wastes >95% of training compute on trivial straight-line cruising while under-representing high-risk interactive maneuvers.

## Engineering Pattern
1. **Trigger & Mine**: Run candidate E2E models in shadow mode; trigger clip uploads on human-vs-policy trajectory divergence, hard braking, rare ODD tags, or VLM-based semantic search.
2. **Offline Foundation Auto-Labeling**: Use heavy multi-frame / non-causal offline models (and multi-sensor teachers) to generate high-accuracy trajectories, 3D geometry, and CoT reasoning annotations.
3. **Curated Mixture Scheduling**: Keep a balanced mid-training mixture (common driving + mined hard cases + synthetic world-model augmentations) to prevent catastrophic forgetting of smooth highway behavior.

## Graph Links
- Documented in [[wayve-gaia-world-models]], [[nvidia-cosmos-physical-ai]]
- Associated orgs: [[tesla-ai]], [[wayve]], [[waymo]]
