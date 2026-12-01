---
id: paper/codewam
type: paper
title: "CodeWAM: A Code World Action Model for End-to-End Autonomous Driving"
date: "2026-11-24"
arxiv_id: "2611.32483"
url: "https://arxiv.org/abs/2611.32483"
stage: [pre-training]
paradigm: [world-model]
read_status: skimmed
tags: [world-models, action-conditioning, video-prediction, representation-learning]
summary: "Proposes CodeWAM, a driving world model that anticipates scene evolution and ego motion under candidate plans."
edges:
  uses_technique: [technique/world-model-pretraining]
---

## Core Idea
CodeWAM learns representations of how complex driving environments evolve while factoring in the ego vehicle's intended candidate actions.

## Pre / Mid / Post-Training Breakdown
- Pre-training: Unsupervised video and ego-state token forecasting across diverse driving logs.

## Engineering Takeaways & Limitations
Conditioning world models explicitly on candidate ego actions enables more robust planning and consequence anticipation.

## Graph Links
- Connected nodes: [[world-model-pretraining]]
