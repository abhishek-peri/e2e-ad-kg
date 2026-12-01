---
id: benchmark/wod-e2e
type: benchmark
title: "Waymo Open Dataset (WOD / WOD-E2E)"
date: "2024-10-01"
url: "https://waymo.com/open"
eval_mode: hybrid
metrics: [ADE, RaterFeedbackScore, MinADE]
tags: [long-tail, camera-lidar, human-preference]
summary: "Large-scale real-world AV benchmark suite including long-tail end-to-end driving scenarios with rater feedback evaluation."
edges:
  authored_by_org: [org/waymo]
  addresses_failure_mode: [failure_mode/long-tail-data-scarcity]
---

## Overview
Captures diverse real-world long-tail driving interactions from Waymo's fleet, pairing multi-camera sensor logs with human-preference / rater feedback scoring to evaluate plausible multi-modal futures beyond single ground-truth trajectories.
