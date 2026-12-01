---
id: paper/emma
type: paper
title: "EMMA: End-to-End Multimodal Model for Autonomous Driving"
date: "2024-10-30"
venue: "Waymo Research / arXiv 2024"
arxiv_id: "2410.23262"
url: "https://arxiv.org/abs/2410.23262"
stage: [mid-training, full-stack]
paradigm: [vla]
read_status: deep-read
tags: [vla, gemini, chain-of-thought, text-as-interface, generalist]
summary: "Adapts a pre-trained Gemini VLM into a camera-only E2E autonomous driving generalist representing all inputs, CoT reasoning, perception, and trajectories as language tokens."
edges:
  uses_technique: [technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity]
  evaluated_on:
    - target: benchmark/nuscenes
      metrics: { L2_avg_m: 0.29, notes: "With ego history & generalist co-training" }
    - target: benchmark/wod-e2e
      metrics: { notes: "Strong long-tail & rater-evaluated generalist planning" }
  authored_by_org: [org/waymo]
---

## Core Idea
Treats autonomous driving as a pure vision-language problem built on a pre-trained Gemini VLM backbone. Raw multi-view camera images and navigation instructions enter the VLM, which emits Chain-of-Thought driving rationales, 3D object detections, road graph elements, and future ego waypoints all unified as text tokens.

## Pre / Mid / Post-Training Breakdown
- **Pre-training**: Web-scale multimodal Gemini foundation model (provides rich open-world semantic priors for construction zones, animals, gestures).
- **Mid-training**: Co-training SFT across driving trajectories, 3D detection, road-graph prediction, scene description, and structured Chain-of-Thought rationales.
- **Post-training / Deployment Note**: Paper notes real-time latency and 3D spatial precision (camera-only without LiDAR fusion) remain key deployment challenges, making EMMA immediately valuable as an offline teacher/evaluator and research foundation.

## Engineering Takeaways & Limitations
- Co-training perception + CoT reasoning + planning significantly boosts long-tail generalization over planning-only SFT.
- Tokenizing precise 3D spatial geometry and running large VLMs at 10–20 Hz on-vehicle remains an open engineering bottleneck (`[[inference-latency-bottleneck]]`, `[[dual-system-async-inference]]`).

## Graph Links
- Technique: [[vla-cot-adaptation]]
- Companion blog: [[waymo-foundation-model-safety]]
- Organization: [[waymo]]
