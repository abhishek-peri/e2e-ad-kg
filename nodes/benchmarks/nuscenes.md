---
id: benchmark/nuscenes
type: benchmark
title: "nuScenes Open-Loop Planning"
date: "2019-03-26"
url: "https://www.nuscenes.org"
eval_mode: open-loop
metrics: [L2_error, collision_rate]
tags: [open-loop, legacy-standard, multi-camera]
summary: "Widely used 1,000-scene multi-sensor dataset; its open-loop L2 planning metric is known to suffer from ego-status shortcuts."
edges:
  related_to: [failure_mode/open-loop-closed-loop-gap]
---

## Overview
Standard perception and early E2E planning benchmark (UniAD, VAD, EMMA). While useful for sanity-checking perception and short-horizon imitation, open-loop L2 and collision rate correlate weakly with real closed-loop driving quality (see `[[ad-mlp-ego-status]]`).
