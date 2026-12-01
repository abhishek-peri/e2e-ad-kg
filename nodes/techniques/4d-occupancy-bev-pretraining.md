---
id: technique/4d-occupancy-bev-pretraining
type: technique
title: "Multi-View BEV & 4D Occupancy Representation Pre-Training"
stage: [pre-training]
paradigm: [occupancy-e2e, modular-e2e]
tags: [bev, occupancy, spatiotemporal, multi-camera]
summary: "Lifts multi-camera features into temporally aligned 3D/4D Bird's-Eye-View or voxel occupancy grids via self-supervised or LiDAR-distilled pre-training."
edges: {}
---

## Overview
Builds geometrically grounded 3D/4D spatial representations from multi-camera streams (e.g., BEVFormer, 4D occupancy forecasting). Provides dense geometric awareness of arbitrary obstacles (including out-of-ontology debris) before downstream planning adaptation.

## Graph Links
- Used in [[uniad]], [[vad]]
