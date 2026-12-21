---
id: paper/drivedistill-vla-distillation
type: paper
title: "DriveDistill: A Unified Distillation Framework for Real-Time Autonomous Driving with Vision-Language-Action Models"
date: "2026-12-14"
arxiv_id: "2612.21380"
url: "https://arxiv.org/abs/2612.21380"
stage: [mid-training]
paradigm: [vla]
eng_area: [distillation-deployment]
read_status: skimmed
tags: [vla-distillation, real-time-inference, efficient-architecture, token-compression]
summary: "Presents DriveDistill, a unified distillation framework transferring reasoning and driving capabilities from massive VLA models to lightweight real-time backbones."
edges:
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck]
  builds_on: [paper/emma]
  evaluated_on: [benchmark/nuscenes]
  uses_technique: [technique/adaptive-vla-efficiency, technique/dual-system-async-inference]
---

## Core Idea
While Vision-Language-Action models provide rich interpretable reasoning, their heavy compute overhead prohibits real-time on-vehicle deployment. DriveDistill compresses these capabilities into efficient architectures while preserving trajectory planning accuracy.

## Pre / Mid / Post-Training Breakdown
- Mid-training: Distills large teacher VLA token sequences and action heads into compact student networks.

## Engineering Takeaways & Limitations
['Crucial for mitigating the on-vehicle inference latency bottleneck of heavy VLMs.', 'Retains chain-of-thought interpretability in lower-latency inference pipelines.']

## Graph Links
- Connected nodes: [[adaptive-vla-efficiency]], [[dual-system-async-inference]], [[emma]], [[inference-latency-bottleneck]], [[nuscenes]]
