---
id: blog/waymo-foundation-model-safety
type: blog
title: "Waymo Engineering: Scaling Foundation Models, Closed-Loop Simulation & Safety Validation"
date: "2024-11-01"
url: "https://waymo.com/blog/2024/10/introducing-emma"
stage: [mid-training, post-training]
paradigm: [vla, dual-system]
eng_area: [eval-harness, safety-guardrails, distillation-deployment]
read_status: reference
tags: [waymo, foundation-model, distillation, safety-case, simulation]
summary: "Waymo's engineering perspective on bridging large multimodal foundation models (EMMA) to production safety via offline distillation, reactive closed-loop simulation, and safety guardrails."
edges:
  uses_technique: [technique/vla-cot-adaptation, technique/dual-system-async-inference]
  documents_practice: [practice/closed-loop-eval-harness]
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap, failure_mode/long-tail-data-scarcity]
  related_to: [paper/emma]
  authored_by_org: [org/waymo]
---

## Problem & Production Context
Large multimodal foundation models excel at rare open-world semantics (e.g., construction workers, unusual vehicles, road debris), yet production robotaxis require strict latency budgets, deterministic safety envelopes, and multi-million-mile statistical validation.

## System / Engineering Pattern
- **Foundation Models as Offline Teachers & Evaluators**: Distill semantic reasoning and rare-scenario trajectories from heavy foundation models into fast, verifiable onboard policies before attempting direct on-car VLM deployment.
- **Closed-Loop Reactive Simulation**: Validate every candidate policy across millions of simulated counterfactual miles—including reactive road users—rather than trusting open-loop log replay.
- **Defense-in-Depth Safety Guardrails**: Pair learned end-to-end planners with structured kinematic/collision verification envelopes.

## Trade-offs & Gotchas
- Distillation can lose subtle multi-step reasoning present in the teacher VLM unless paired with targeted hard-case data curation and CoT supervision.

## Graph Links
- Related paper: [[emma]]
- Practice: [[closed-loop-eval-harness]]
- Techniques: [[vla-cot-adaptation]], [[dual-system-async-inference]]
- Organization: [[waymo]]
