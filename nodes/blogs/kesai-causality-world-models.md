---
id: blog/kesai-causality-world-models
type: blog
title: "KE:SAI / Kashyap Chitta: Causality in Driving World Models — Editable States & Counterfactual Mixing"
date: "2026-12-13"
url: "https://kashyap7x.substack.com/p/causality-in-driving-world-models"
authors: ["Kashyap Chitta"]
stage: [pre-training, mid-training, post-training]
paradigm: [world-model]
eng_area: [simulation, data-engine, eval-harness]
read_status: deep-read
tags: [causality, world-models, policy-bias, counterfactual-evaluation, scene-graphs, dual-stream, synthetic-mixing, py123d]
summary: "Exposes causal confounding and policy bias in driving world models trained purely on observational logs, analyzes dual-stream video+state models (BirdDreams, Beyond Pixels), and shows that mixing 25% lightweight render-free counterfactual scene graphs cuts following-car collisions from 32% to 12% and lifts traffic-light responsiveness from 6.5% to 51%."
edges:
  uses_technique: [technique/world-model-pretraining, technique/real-synthetic-data-mixing, technique/latent-world-action-reasoning]
  documents_practice: [practice/closed-loop-eval-harness, practice/agentic-closed-loop-flywheel]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/open-loop-closed-loop-gap, failure_mode/sim-to-real-visual-gap]
  authored_by_org: [org/kesai]
  related_to: [paper/kesai-123d, paper/ad-r1, paper/minsu-wam-action-sensitive-bisimulation, paper/rethinking-counterfactual-vlm-driving]
---

## Problem & Production Context
Driving world models trained on observational driving logs inherit severe **causal confounding** and **policy bias**. On a highway, the ego vehicle and the lead vehicle frequently decelerate together when approaching a traffic jam. If a world model is later used to evaluate a new policy that phantom-brakes on a clear road due to a perception error, a confounded world model will **spuriously slow down the lead vehicle too**—making an erroneous brake look like a justified reaction to traffic ahead and invalidating closed-loop policy evaluation.

## System / Engineering Pattern
- **Joint Video + Explicit State Generation (Dual-Stream World Models)**: Rather than treating structured world states solely as mandatory conditioning inputs (which delegates multi-agent behavior to external simulators or log replay), emerging models generate video and compact states jointly:
  - *NVIDIA `BirdDreams`*: Jointly predicts camera video and a schematic BEV state, enabling both unconditional multi-agent reaction forecasting and direct scene editing (e.g., inserting and rotating a vehicle in BEV to steer the generated video).
  - *Kyutai `Beyond Pixels` (Rocket League)*: Cross-attends a video stream with a vectorized 3D position/velocity state stream, making **policy bias** directly measurable (cars still rush the ball after controls are removed) and fixable via **unpaired state-stream mixing** from a lightweight synthetic simulator (`RoLeSynth`) without needing paired video renderings.
- **Render-Free Counterfactual Scene-Graph Mixing for Driving**: Translates `nuPlan` Las Vegas logs (extracted via `py123d`) into compact text **scene graphs** (positions, speeds, lanes, traffic-light assignments) and fine-tunes `Inkling 2 Mini` as a 0.5 s iterative world model conditioned on 2 s of history, proposed ego action, and traffic-light changes (~600 training examples; orchestrated via MiniMax M4 + OpenCode + Tinker):
  - Replacing **25%** of real recordings with lightweight synthetic counterfactuals (paired identical histories where ego either brakes or maintains speed while the lead car keeps constant speed, across randomized road layouts) requires **zero video rendering**.
  - Both real-only and mixed models achieve ~`0.5 m` average 0.5 s position error on unseen `nuPlan` scenes (both beating constant velocity), while the 25% synthetic mix delivers major causal gains on held-out single-intervention tests:
    - *Spurious lead-car slowdown when ego brakes*: reduced from `1.1 m/s` -> **`0.8 m/s`**.
    - *Following-car rear-end collision rate when ego brakes*: dropped from **`32%` -> `12%`** (stronger predicted reactive braking).
    - *Neighboring car moving off when its light turns green while ego stays stopped*: surged from **`6.5%` -> `51%`**.

## Trade-offs & Gotchas
- **Persistent Subtle Causal Leakage**: Even with 25% counterfactual mixing, some biases remain or shift slightly—when the ego vehicle crossed an intersection, the mixed model became slightly more likely to predict another car running a red light (`4.8% -> 7.0%`).
- **Toy-Scale & State-to-Video Transfer**: The scene-graph experiment uses ~600 examples in an abstract state space rather than full photorealistic dual-stream video; validating whether unpaired state-stream counterfactuals carry over cleanly to frontier 3D/video world models (such as World Labs' `Atlas` with explicit state control) remains an open research problem.
- **Why Pure Observational Scaling Fails Causality**: More real-world driving video alone reinforces the correlation between ego actions and correlated traffic cues; targeted single-variable counterfactual interventions are required to decouple ego actions from non-causal scene changes.

## Graph Links
- Organization: [[kesai]]
- Techniques: [[world-model-pretraining]], [[real-synthetic-data-mixing]], [[latent-world-action-reasoning]]
- Practices: [[closed-loop-eval-harness]], [[agentic-closed-loop-flywheel]]
- Addresses: [[causal-confusion]], [[open-loop-closed-loop-gap]], [[sim-to-real-visual-gap]]
- Related: [[kesai-123d]], [[ad-r1]], [[minsu-wam-action-sensitive-bisimulation]], [[rethinking-counterfactual-vlm-driving]]
