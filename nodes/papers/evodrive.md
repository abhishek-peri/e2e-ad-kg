---
id: paper/evodrive
type: paper
title: "EvoDrive: Pareto Evolution for Safety-Critical Autonomous Driving via Self-Improving LLM Agents"
date: "2026-06-02"
venue: "CoRL 2026"
arxiv_id: "2606.03678"
url: "https://arxiv.org/abs/2606.03678"
stage: [post-training]
paradigm: [rl-e2e]
read_status: skimmed
tags: [corl-2026, pareto-evolution, safety-critical-scenarios, llm-agents, adversarial-testing]
summary: "Uses simulator-grounded self-improving LLM agents with Pareto multi-objective evolution to automatically discover adversarial yet physically realistic safety-critical driving scenarios."
edges:
  uses_technique: [technique/generative-adversarial-sim-rl, technique/agentic-self-improvement-harness]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity]
  documents_practice: [practice/closed-loop-eval-harness, practice/agentic-closed-loop-flywheel]
---

## Core Idea
Generating safety-critical scenarios is essential for validating and improving autonomous driving systems, yet it inherently requires maximizing adversariality to expose failures while preserving realism. Existing methods usually manage this trade-off with handcrafted heuristics, confining generation to known priors and overlooking underexplored patterns. While recent open-ended agentic evolution can push this limit, unconstrained general agents lack strict simulator grounding and tend to collapse the multi-objective tension into single-scalar maximization. Here we present EvoDrive, the first automated, LLM-based agentic evolution framework for multi-objective scenario generation. EvoDrive employs a simulator-grounded actor-critic architecture where a memory-driven actor iteratively proposes improvements to the generators and critics filter out implausible candidates, and a self-evolving world evaluator routes promising proposals to optimize simulation budgets. EvoDrive further maintains a Pareto archive of evaluated candidates to preserve diverse attack-realism trade-offs and guide future evolution via simulation feedback. Benchmark results on MetaDrive and CARLA show that EvoDrive not only significantly expands the Pareto frontier across various generators, but also produces valuable scenarios for policy training.

## Pre / Mid / Post-Training Breakdown
- **Post-training / Validation Loop**: Replaces handcrafted adversarial heuristics with Pareto-optimal evolutionary search balancing failure exposure (adversariality) against physical realism.
- **Simulator Grounding**: Anchors LLM agent proposals in strict closed-loop simulator feedback to prevent unrealistic edge-case collapse.

## Engineering Takeaways & Limitations
- Automates long-tail stress-test discovery without collapsing into impossible collisions that offer no training signal.

## Graph Links
- Connected nodes: [[closed-loop-eval-harness]], [[generative-adversarial-sim-rl]], [[long-tail-data-scarcity]]
