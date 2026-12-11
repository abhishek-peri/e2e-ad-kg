---
id: paper/adv-0-adversarial-driving
type: paper
title: "Preference-Guided Adversarial Policy Optimization for Long-Tail Robust Driving"
date: "2026-03-16"
venue: "NeurIPS 2026"
arxiv_id: "2603.15221"
url: "https://arxiv.org/abs/2603.15221"
stage: [post-training]
paradigm: [rl-e2e]
read_status: skimmed
tags: [neurips-2026, adversarial-rl, min-max-game, preference-guided, long-tail]
summary: "Frames long-tail robust driving as a closed-loop zero-sum Markov game (ADV-0) jointly optimizing the ego defender and a preference-aligned adversarial traffic attacker."
edges:
  uses_technique: [technique/generative-adversarial-sim-rl, technique/closed-loop-rl-post-training]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity, failure_mode/causal-confusion]
---

## Core Idea
Deploying autonomous driving systems requires robustness against long-tail scenarios that are rare but safety-critical. While adversarial training offers a promising solution, existing methods typically decouple scenario generation from policy optimization and rely on heuristic surrogates. This leads to objective misalignment and fails to capture the shifting failure modes of evolving policies. This paper presents ADV-0, a closed-loop min-max optimization framework that treats the interaction between driving policy (defender) and adversarial agent (attacker) as a zero-sum Markov game. By aligning the attacker's utility directly with the defender's objective, we reveal the optimal adversary distribution. To make this tractable, we cast dynamic adversary evolution as iterative preference learning, efficiently approximating this optimum and offering an algorithm-agnostic solution to the game. Theoretically, ADV-0 converges to a Nash Equilibrium and maximizes a certified lower bound on real-world performance. Experiments indicate that it effectively exposes diverse safety-critical failures and greatly enhances the generalizability of both learned policies and motion planners against unseen long-tail risks.

## Pre / Mid / Post-Training Breakdown
- **Post-training (Min-Max Game)**: Co-evolves the adversarial attacker directly against the defender's live failure modes rather than using static, decoupled heuristic scenario generators.

## Engineering Takeaways & Limitations
- Eliminates objective misalignment between scenario generation and policy hardening as the driving policy improves.

## Graph Links
- Connected nodes: [[causal-confusion]], [[closed-loop-rl-post-training]], [[generative-adversarial-sim-rl]], [[long-tail-data-scarcity]]
