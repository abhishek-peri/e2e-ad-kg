---
id: paper/bridgesim
type: paper
title: "BridgeSim: Unveiling the OL-CL Gap in End-to-End Autonomous Driving"
date: "2026-04-12"
venue: "CoRL 2026"
arxiv_id: "2604.10856"
url: "https://arxiv.org/abs/2604.10856"
code_url: "https://github.com/VAIL-UCLA/BridgeSim"
stage: [post-training, cross-cutting]
paradigm: [imitation-learning, rl-e2e]
read_status: skimmed
tags: [corl-2026, ol-cl-gap, closed-loop-eval, cross-simulator, objective-mismatch]
summary: "Dissects the Open-Loop to Closed-Loop gap into Observational Domain Shift (recoverable) and Objective Mismatch (structural), introducing a cross-simulator platform and remedy."
edges:
  builds_on: [paper/ad-mlp-ego-status]
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap, failure_mode/sim-to-real-visual-gap, failure_mode/causal-confusion]
  documents_practice: [practice/closed-loop-eval-harness]
  authored_by_org: [org/vail-ucla, org/qualcomm-ai]
---

## Core Idea
Open-loop (OL) to closed-loop (CL) gap (OL-CL gap) exists when OL-pretrained policies scoring high in OL evaluations fail to transfer effectively in closed-loop (CL) deployment. In this paper, we unveil the root causes of this systemic failure and propose a practical remedy. Specifically, we demonstrate that OL policies suffer from Observational Domain Shift and Objective Mismatch. We show that while the former is largely recoverable with adaptation techniques, the latter creates a structural inability to model complex reactive behaviors, which forms the primary OL-CL gap. We find that a wide range of OL policies learn a biased Q-value estimator that neglects both the reactive nature of CL simulations and the temporal awareness needed to reduce compounding errors. To this end, we propose a Test-Time Adaptation (TTA) framework that calibrates observational shift, reduces state-action biases, and enforces temporal consistency. Extensive experiments show that TTA effectively mitigates planning biases and yields superior scaling dynamics than its baseline counterparts. Furthermore, our analysis highlights the existence of blind spots in standard OL evaluation protocols that fail to capture the realities of closed-loop deployment.

## Pre / Mid / Post-Training Breakdown
- **Diagnosis (Cross-cutting)**: Separates Observational Domain Shift from structural Objective Mismatch where OL-pretrained policies learn biased Q-value estimates and fail at reactive closed-loop control.
- **Post-training / Adaptation**: Provides a cross-simulator platform and adaptation remedies to close the OL-CL transfer gap.

## Engineering Takeaways & Limitations
- Observational adaptation alone cannot fix closed-loop brittleness if the training objective fails to capture reactive multi-agent dynamics.
- Directly complements `[[ad-mlp-ego-status]]` by moving from diagnosing nuScenes shortcuts to structurally remedying cross-simulator OL-CL transfer.

## Graph Links
- Connected nodes: [[ad-mlp-ego-status]], [[causal-confusion]], [[closed-loop-eval-harness]], [[open-loop-closed-loop-gap]], [[qualcomm-ai]], [[sim-to-real-visual-gap]], [[vail-ucla]]
