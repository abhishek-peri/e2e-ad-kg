---
id: paper/drivehierarchy
type: paper
title: "DriveHierarchy: A Benchmark for Diagnosing VLM Driving Capabilities from Open-Loop Understanding to Closed-Loop Execution"
date: "2026-09-25"
venue: "NeurIPS 2026"
arxiv_id: "2609.31814"
url: "https://arxiv.org/abs/2609.31814"
stage: [cross-cutting]
paradigm: [vla]
read_status: skimmed
tags: [neurips-2026, benchmark, vlm-diagnosis, closed-loop, hierarchy]
summary: "A four-tier hierarchical benchmark diagnosing VLM autonomous driving capabilities from open-loop scene grounding and temporal forecasting all the way to interactive closed-loop execution."
edges:
  addresses_failure_mode: [failure_mode/open-loop-closed-loop-gap, failure_mode/reasoning-planning-disconnect]
  documents_practice: [practice/closed-loop-eval-harness]
---

## Core Idea
Evaluating VLM-based autonomous driving remains difficult because driving competence is composite, where a capable system must ground traffic participants and hazards, integrate context across views and time, reason about future evolution, and act appropriately under closed-loop interaction. Existing benchmarks usually assess either open-loop understanding or closed-loop driving but provide limited structure for explaining how these abilities are organized, how they relate, and how they may inform model diagnosis and improvement. We present \textsc{DriveHierarchy}, a hierarchical benchmark that organizes VLM-based autonomous driving into four ranks, spanning perceptual grounding, contextual memory, mental reasoning, and closed-loop execution. To instantiate this hierarchy, we integrate multiple open-source autonomous-driving datasets into a unified open-loop benchmark with 76,798 question-answer pairs over 84,279 frames and develop a closed-loop simulation platform with interactive scenario construction on a real-world road network, from which 100 driving scenarios are curated for embodied evaluation. Experiments on 15 VLMs show that \textsc{DriveHierarchy} captures structured but non-redundant capability variation, relates open-loop understanding to closed-loop driving, and provides a practical basis for diagnosis and benchmark-guided optimization. \textsc{DriveHierarchy} therefore serves as a unified framework for evaluating and improving VLM-based autonomous driving systems. An anonymized project has been released on https://github.com/PerfectXu88/DriveHierarchy

## Pre / Mid / Post-Training Breakdown
- **Diagnostic Evaluation Suite**: Organizes composite driving competence hierarchically so teams can pinpoint exactly where VLM perception, reasoning, forecasting, or closed-loop action breaks down.

## Engineering Takeaways & Limitations
- Bridges open-loop VQA benchmarks and closed-loop driving suites into a single diagnostic ladder for driving VLMs.

## Graph Links
- Connected nodes: [[closed-loop-eval-harness]], [[open-loop-closed-loop-gap]], [[reasoning-planning-disconnect]]
