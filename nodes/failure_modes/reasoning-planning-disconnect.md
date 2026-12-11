---
id: failure_mode/reasoning-planning-disconnect
type: failure_mode
title: "Reasoning-Planning Disconnect & CoT Shortcut Learning in VLAs"
stage: [mid-training, post-training]
severity: critical
tags: [vla, chain-of-thought, overthinking, grounding, shortcuts]
summary: "Driving VLAs often generate plausible textual Chain-of-Thought rationales that do not causally drive trajectory predictions, or over-invoke slow CoT on routine scenes."
edges:
  related_to: [failure_mode/causal-confusion]
---

## Overview
Multiple NeurIPS 2026 studies demonstrate that natural-language CoT in driving VLAs can devolve into post-hoc rationalization, inherit linguistic shortcut learning, lose continuous 3D geometric precision, or degrade driving via unnecessary overthinking on routine maneuvers.

## Graph Links
- Related to [[causal-confusion]]
