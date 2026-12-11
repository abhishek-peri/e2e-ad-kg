---
id: paper/community-driven-data-paradigm
type: paper
title: "Autonomous Driving Research Requires a Community-Driven Data Paradigm"
date: "2026-09-25"
venue: "NeurIPS 2026 (Position Paper)"
arxiv_id: "2610.08825"
url: "https://arxiv.org/abs/2610.08825"
stage: [pre-training, cross-cutting]
paradigm: [imitation-learning]
read_status: skimmed
tags: [neurips-2026, position-paper, data-scaling, open-datasets, generalization]
summary: "NeurIPS 2026 Position Paper arguing that universal E2E autonomous driving is bottlenecked by fragmented benchmark data paradigms rather than architectures, despite 600+ datasets across ~50 countries."
edges:
  uses_technique: [technique/real-synthetic-data-mixing]
  documents_practice: [practice/shadow-mode-data-engine]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity]
---

## Core Idea
Autonomous driving has made remarkable progress, with recent AI advances enabling commercial deployments that are reshaping urban mobility. Yet the field remains far from its universal social promise: autonomous systems that can operate robustly anywhere, anytime, for anyone. We posit that this gap is not merely a modeling problem, but a problem of the prevailing data paradigm. Current research relies heavily on a few benchmark datasets with limited spatial and scenario coverage, even though the community has collectively produced over 600 autonomous driving datasets across nearly 50 countries. However, this abundance has not translated into broad research impact: most datasets remain significantly underused due to fragmentation, limited visibility, incompatible protocols, and benchmark incentives that concentrate attention on a few dominant datasets. We therefore argue that autonomous driving research requires a collaborative, community-driven data paradigm. Such a paradigm would improve the discovery, reuse, integration, and evaluation of diverse datasets; make underexplored data easier and more rewarding to study; and lower the barrier for new contributors. We outline its key principles, illustrate an early realization, and call for collaboration across academia and industry to transform fragmented datasets into shared community infrastructure for anytime-anywhere autonomy.

## Pre / Mid / Post-Training Breakdown
- **Data Strategy (Pre-training & Ecosystem)**: Analyzes why 600+ community datasets have failed to translate into unified cross-geography generalization and outlines a standardized community-driven data paradigm.

## Engineering Takeaways & Limitations
- Complements algorithmic E2E progress with an ecosystem-level blueprint for scaling diverse real-world pre-training corpora.

## Graph Links
- Connected nodes: [[long-tail-data-scarcity]], [[real-synthetic-data-mixing]], [[shadow-mode-data-engine]]
