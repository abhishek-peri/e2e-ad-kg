---
id: paper/geovldrive
type: paper
title: "GeoVLDrive: Geometry-Grounded Vision-Language Reasoning for Autonomous Driving"
date: "2026-11-24"
arxiv_id: "2611.32510"
url: "https://arxiv.org/abs/2611.32510"
stage: [mid-training]
paradigm: [vla]
read_status: skimmed
tags: [geometry-grounding, 3d-spatiotemporal, vla-driving, scene-representation]
summary: "Introduces GeoVLDrive to ground vision-language reasoning in explicit 3D scene structure and spatiotemporal evolution."
edges:
  uses_technique: [technique/vla-cot-adaptation, technique/vectorized-scene-planning]
---

## Core Idea
Standard VLAs inherit semantic priors but lack rigorous geometric grounding. GeoVLDrive embeds 3D spatiotemporal scene representations into the multimodal reasoning loop.

## Pre / Mid / Post-Training Breakdown
- Mid-Training: Aligning high-level VLM feature spaces with explicit 3D spatial geometry and temporal tracking.

## Engineering Takeaways & Limitations
Geometric grounding bridges the gap between semantic VLM knowledge and precise spatial control.

## Graph Links
- Connected nodes: [[vectorized-scene-planning]], [[vla-cot-adaptation]]
