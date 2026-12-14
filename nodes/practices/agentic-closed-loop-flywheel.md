---
id: practice/agentic-closed-loop-flywheel
type: practice
title: "Driver-Simulator-Critic Self-Improvement Flywheel"
eng_area: [simulation, data-engine, eval-harness, training-infra]
stage: [post-training, full-stack]
tags: [flywheel, driver-simulator-critic, automated-critic, closed-loop, harness]
summary: "Architect AV training around three co-evolving foundation pillars—Driver, reactive Simulator, and an independent automated Critic—so edge-case discovery, grading, and policy post-training scale with compute rather than human labeling."
edges:
  related_to: [practice/closed-loop-eval-harness, practice/shadow-mode-data-engine, technique/agentic-self-improvement-harness]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity, failure_mode/open-loop-closed-loop-gap, failure_mode/causal-confusion]
---

## Problem & Production Context
Scaling fleet miles and manual human labeling produces diminishing returns on long-tail safety events (1-in-100,000-mile corner cases), while letting a world model or policy grade its own rollouts causes optimistic bias and reward hacking.

## System / Engineering Pattern
1. **Separate the Driver, Simulator, and Critic**: Never let the policy grade its own homework. Train an independent Critic (or impartial counterfactual world model) to audit billions of simulated and real-world miles for safety, legality, and comfort.
2. **Decouple Simulation Throughput from Learner Updates**: Use heterogeneous actor/simulator farms feeding asynchronous VLA/RL learners (`CLEAR`, `Gigapixel`, `RAD`, `AlpaSim`) so GPU training is never bottlenecked by simulator rendering.
3. **Close the Loop on Failures & Takeovers**: Feed automated critic flags, human takeovers (`TD-SRFT`), and adversarial red-team episodes (`LLM-Attacker`, `StressDream`) directly back into targeted data mixtures (`AutoScale`) and post-training updates.

## Trade-offs & Gotchas
- **Simulator Fidelity vs. Throughput**: Pure 3DGS/video world models have high visual realism but slower rollout throughput and view-extrapolation drift (`ReconDreamer#`); batched lightweight renderers (`Gigapixel`) scale self-play faster at the cost of sim-to-real transfer risk.
- **Critic Calibration**: An under-calibrated critic induces reward hacking or overly timid driving (braking unnecessarily); counterfactual negative data (`AD-R1`) and human-expert calibration anchor the critic.

## Graph Links
- Related practices: [[closed-loop-eval-harness]], [[shadow-mode-data-engine]]
- Technique: [[agentic-self-improvement-harness]]
- Mitigates: [[long-tail-data-scarcity]], [[open-loop-closed-loop-gap]], [[causal-confusion]]
