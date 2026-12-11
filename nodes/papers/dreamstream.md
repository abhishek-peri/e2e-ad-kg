---
id: paper/dreamstream
type: paper
title: "DreamStream: Towards Policy-Oriented Generative Simulation for End-to-End Driving"
date: "2026-09-22"
venue: "CoRL 2026"
arxiv_id: "2609.26792"
url: "https://arxiv.org/abs/2609.26792"
stage: [pre-training, post-training]
paradigm: [world-model]
read_status: skimmed
tags: [corl-2026, generative-simulation, policy-oriented-fidelity, closed-loop-eval, distillation]
summary: "Builds a simulator-grounded autoregressive video world model distilled via traffic layout guidance to preserve policy-critical perception cues for faithful closed-loop E2E evaluation."
edges:
  uses_technique: [technique/world-model-pretraining, technique/generative-adversarial-sim-rl]
  addresses_failure_mode: [failure_mode/sim-to-real-visual-gap, failure_mode/open-loop-closed-loop-gap]
  documents_practice: [practice/closed-loop-eval-harness]
  authored_by_org: [org/vail-ucla]
---

## Core Idea
Faithfully evaluating end-to-end driving policies in simulation requires observations that are not merely photo-realistic, but preserve the scene features a policy relies on to make decisions. Existing platforms, however, exhibit a sim-to-real visual gap that corrupts policy perception, undermining their ability to assess a policy's closed-loop decision-making. To this end, we propose DreamStream, a generative, closed-loop simulator that achieves policy-oriented fidelity using a simulator-grounded autoregressive video model. Our video model is distilled from a large pretrained video model via traffic layout guidance, varying visual appearance while preserving policy-relevant features such as scenario layout and the temporal consistency of dynamic objects. We further observe that perceptual metrics like FID misrank how well these features are preserved. To tackle this, we introduce FD$π$, a new multi-representation metric that measures the sim-to-real gap as the Fréchet distance over scene-context features from public E2E policies. Under FD$π$, DreamStream improves over the strongest prior closed-loop simulator by $1.6\times$ on nuScenes and $4.7\times$ on NAVSIM, and induces the least perturbation to policy's perceptual observability. Based on DreamStream, we construct Navhard-CL benchmark, which turns non-reactive real-world benchmark NAVSIM into interactive testing environments with adversarial driving behaviors and weather variations. This benchmark exposes many failure modes of driving policies, such as scorer bias and lack of recovery behaviors, that prior closed-loop benchmarks overlook. Code and data are available at https://github.com/VAIL-UCLA/DreamStream.

## Pre / Mid / Post-Training Breakdown
- **Pre-training / Distillation**: Distills a large pretrained video foundation model into a real-time layout-guided autoregressive generative simulator.
- **Closed-Loop Evaluation**: Focuses on policy-oriented fidelity—preserving the exact visual features downstream E2E planners rely on rather than generic aesthetics.

## Engineering Takeaways & Limitations
- Photorealism alone is insufficient for closed-loop AV simulation; generators must preserve perception-critical cues so policy evaluation matches real-world behavior.

## Graph Links
- Connected nodes: [[closed-loop-eval-harness]], [[generative-adversarial-sim-rl]], [[open-loop-closed-loop-gap]], [[sim-to-real-visual-gap]], [[vail-ucla]], [[world-model-pretraining]]
