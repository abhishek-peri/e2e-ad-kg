---
id: paper/mechanistic-interpretability-e2e-driving
type: paper
title: "Mechanistic Interpretability for End-to-End Self-Driving"
date: "2026-10-30"
venue: "CoRL 2026"
arxiv_id: "2610.41185"
url: "https://arxiv.org/abs/2610.41185"
stage: [cross-cutting]
paradigm: [imitation-learning]
read_status: skimmed
tags: [corl-2026, mechanistic-interpretability, sae, counterfactual, safety-audit]
summary: "Trains Sparse Autoencoders (SAEs) on an end-to-end driving policy, recovering route intent at 98.3% accuracy unsupervised and verifying causal visual grounding via counterfactual image edits."
edges:
  addresses_failure_mode: [failure_mode/causal-confusion]
  documents_practice: [practice/closed-loop-eval-harness]
---

## Core Idea
End-to-end (E2E) autonomous driving models achieve strong planning performance but remain largely opaque, limiting observability and trust. We apply mechanistic interpretability to E2E driving by training Sparse Autoencoders (SAEs) on the internal activations of a simple, single-camera end-to-end path planning model. Unsupervised clustering of SAE latents reveals interpretable structure aligned with route intent, vehicle speed, and braking behavior, recovering route intent with 98.3% accuracy without supervision. Through paired counterfactual image edits, we further show that specific SAE features are visually grounded and systematically respond to scene changes such as traffic light state and stop sign presence. Steering individual SAE latents produces predictable, monotonic changes in planner outputs including lateral displacement, curvature, and braking. Finally, we demonstrate a practical application of these representations: we build a lightweight adapter trained on SAE latents that reduces trajectory selection error by 3.44%, outperforming an equivalent adapter that omits SAE latents, confirming that the sparse representation captures useful information for interpretability. Code and visualizations are available at https://mgagvani.github.io/mechanistic-interpretability-for-e2e-driving/

## Pre / Mid / Post-Training Breakdown
- **Post-hoc Interpretability & Safety Auditing**: Applies Sparse Autoencoders (SAEs) to internal activations of a single-camera E2E path planner.
- **Causal Verification**: Uses paired counterfactual image edits to confirm latent SAE features respond systematically to visual road cues rather than spurious shortcuts.

## Engineering Takeaways & Limitations
- Offers a concrete tool for auditing black-box E2E planners for causal confusion before closed-loop deployment.
- Unsupervised SAE latent clusters cleanly separate route intent, vehicle speed, and braking concepts.

## Graph Links
- Connected nodes: [[causal-confusion]], [[closed-loop-eval-harness]]
