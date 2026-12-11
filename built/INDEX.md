# E2E Autonomous Driving Knowledge Graph — INDEX

> Auto-generated orientation map (`43` nodes, `103` typed edges). Read this first, then query with `python3 e2e-ad-kg/scripts/kg.py`.

## Overview Counts

| Node Type | Count |
| :--- | ---: |
| `paper` | 14 |
| `blog` | 3 |
| `technique` | 8 |
| `practice` | 3 |
| `benchmark` | 4 |
| `failure_mode` | 5 |
| `org` | 6 |

## Papers by Training Stage

### `pre-training` (3)

| ID | Date | Title & Sources | Paradigm | Key Techniques |
| :--- | :--- | :--- | :--- | :--- |
| [`paper/minsu-wam-action-sensitive-bisimulation`](../nodes/papers/minsu-wam-action-sensitive-bisimulation.md) | 2026-12-03 | [Why Reconstruction Hurts Driving: Minimal Sufficient World-Action Models via Action-Sensitive Bisimulation Flow Matching](https://arxiv.org/abs/2612.05187) ([pdf](https://arxiv.org/pdf/2612.05187)) | world-model | world-model-pretraining |
| [`paper/codewam`](../nodes/papers/codewam.md) | 2026-11-24 | [CodeWAM: A Code World Action Model for End-to-End Autonomous Driving](https://arxiv.org/abs/2611.32483) ([pdf](https://arxiv.org/pdf/2611.32483)) | world-model | world-model-pretraining |
| [`paper/gaia-1`](../nodes/papers/gaia-1.md) | 2023-09-29 | [GAIA-1: A Generative World Model for Autonomous Driving](https://arxiv.org/abs/2309.17080) ([pdf](https://arxiv.org/pdf/2309.17080)) | world-model | world-model-pretraining |

### `mid-training` (7)

| ID | Date | Title & Sources | Paradigm | Key Techniques |
| :--- | :--- | :--- | :--- | :--- |
| [`paper/commit2drive`](../nodes/papers/commit2drive.md) | 2026-11-25 | [Commit2Drive: Perception-Grounded Language Decisions as Commitments for Trajectory Planning in Vision-Language-Action Driving Models](https://arxiv.org/abs/2611.34614) ([pdf](https://arxiv.org/pdf/2611.34614)) | vla | vla-cot-adaptation |
| [`paper/geovldrive`](../nodes/papers/geovldrive.md) | 2026-11-24 | [GeoVLDrive: Geometry-Grounded Vision-Language Reasoning for Autonomous Driving](https://arxiv.org/abs/2611.32510) ([pdf](https://arxiv.org/pdf/2611.32510)) | vla | vla-cot-adaptation, vectorized-scene-planning |
| [`paper/diffusiondrive`](../nodes/papers/diffusiondrive.md) | 2024-11-22 | [DiffusionDrive: Truncated Diffusion Model for End-to-End Autonomous Driving](https://arxiv.org/abs/2411.15139) ([pdf](https://arxiv.org/pdf/2411.15139) · [code](https://github.com/hustvl/DiffusionDrive)) | diffusion-policy, modular-e2e | truncated-diffusion-planning, vectorized-scene-planning |
| [`paper/emma`](../nodes/papers/emma.md) | 2024-10-30 | [EMMA: End-to-End Multimodal Model for Autonomous Driving](https://arxiv.org/abs/2410.23262) ([pdf](https://arxiv.org/pdf/2410.23262)) | vla | vla-cot-adaptation |
| [`paper/hydra-mdp`](../nodes/papers/hydra-mdp.md) | 2024-06-10 | [Hydra-MDP: End-to-end Multimodal Planning with Multi-target Hydra-Distillation](https://arxiv.org/abs/2406.06978) ([pdf](https://arxiv.org/pdf/2406.06978) · [code](https://github.com/NVlabs/Hydra-MDP)) | modular-e2e, imitation-learning | multi-teacher-hydration-distillation |
| [`paper/vad`](../nodes/papers/vad.md) | 2023-03-21 | [VAD: Vectorized Scene Representation for Efficient Autonomous Driving](https://arxiv.org/abs/2303.12077) ([pdf](https://arxiv.org/pdf/2303.12077) · [code](https://github.com/hustvl/VAD)) | modular-e2e | vectorized-scene-planning, 4d-occupancy-bev-pretraining |
| [`paper/uniad`](../nodes/papers/uniad.md) | 2022-12-20 | [Planning-oriented Autonomous Driving (UniAD)](https://arxiv.org/abs/2212.10156) ([pdf](https://arxiv.org/pdf/2212.10156) · [code](https://github.com/OpenDriveLab/UniAD)) | modular-e2e | 4d-occupancy-bev-pretraining |

### `post-training` (5)

| ID | Date | Title & Sources | Paradigm | Key Techniques |
| :--- | :--- | :--- | :--- | :--- |
| [`paper/trailblazer-speculative-trajectory-decoding`](../nodes/papers/trailblazer-speculative-trajectory-decoding.md) | 2026-12-01 | [Trailblazer: Speculative Trajectory Decoding for Faster Autoregressive Driving VLAs](https://arxiv.org/abs/2612.01806) ([pdf](https://arxiv.org/pdf/2612.01806)) | vla | vla-cot-adaptation |
| [`paper/axe-alpasim-challenge`](../nodes/papers/axe-alpasim-challenge.md) | 2026-11-23 | [AXE: AlpaSim E2E Closed Loop Challenge Technical Report](https://arxiv.org/abs/2611.30511) ([pdf](https://arxiv.org/pdf/2611.30511)) | rl-e2e, imitation-learning | closed-loop-rl-post-training |
| [`paper/rad`](../nodes/papers/rad.md) | 2025-02-18 | [RAD: Training an End-to-End Autonomous Driving Policy via Reinforcement Learning in a 3DGS World Model](https://arxiv.org/abs/2502.13144) ([pdf](https://arxiv.org/pdf/2502.13144)) | rl-e2e, world-model | closed-loop-rl-post-training, world-model-pretraining |
| [`paper/diffusiondrive`](../nodes/papers/diffusiondrive.md) | 2024-11-22 | [DiffusionDrive: Truncated Diffusion Model for End-to-End Autonomous Driving](https://arxiv.org/abs/2411.15139) ([pdf](https://arxiv.org/pdf/2411.15139) · [code](https://github.com/hustvl/DiffusionDrive)) | diffusion-policy, modular-e2e | truncated-diffusion-planning, vectorized-scene-planning |
| [`paper/hydra-mdp`](../nodes/papers/hydra-mdp.md) | 2024-06-10 | [Hydra-MDP: End-to-end Multimodal Planning with Multi-target Hydra-Distillation](https://arxiv.org/abs/2406.06978) ([pdf](https://arxiv.org/pdf/2406.06978) · [code](https://github.com/NVlabs/Hydra-MDP)) | modular-e2e, imitation-learning | multi-teacher-hydration-distillation |

### `full-stack` (3)

| ID | Date | Title & Sources | Paradigm | Key Techniques |
| :--- | :--- | :--- | :--- | :--- |
| [`paper/axe-alpasim-challenge`](../nodes/papers/axe-alpasim-challenge.md) | 2026-11-23 | [AXE: AlpaSim E2E Closed Loop Challenge Technical Report](https://arxiv.org/abs/2611.30511) ([pdf](https://arxiv.org/pdf/2611.30511)) | rl-e2e, imitation-learning | closed-loop-rl-post-training |
| [`paper/emma`](../nodes/papers/emma.md) | 2024-10-30 | [EMMA: End-to-End Multimodal Model for Autonomous Driving](https://arxiv.org/abs/2410.23262) ([pdf](https://arxiv.org/pdf/2410.23262)) | vla | vla-cot-adaptation |
| [`paper/uniad`](../nodes/papers/uniad.md) | 2022-12-20 | [Planning-oriented Autonomous Driving (UniAD)](https://arxiv.org/abs/2212.10156) ([pdf](https://arxiv.org/pdf/2212.10156) · [code](https://github.com/OpenDriveLab/UniAD)) | modular-e2e | 4d-occupancy-bev-pretraining |

### `cross-cutting` (1)

| ID | Date | Title & Sources | Paradigm | Key Techniques |
| :--- | :--- | :--- | :--- | :--- |
| [`paper/ad-mlp-ego-status`](../nodes/papers/ad-mlp-ego-status.md) | 2023-12-05 | [Is Ego Status All You Need for Open-Loop End-to-End Autonomous Driving?](https://arxiv.org/abs/2312.03031) ([pdf](https://arxiv.org/pdf/2312.03031)) | imitation-learning | - |

## Engineering Blogs & Tech Reports

| ID | Date | Title & Source | Eng Area | Summary |
| :--- | :--- | :--- | :--- | :--- |
| [`blog/nvidia-cosmos-physical-ai`](../nodes/blogs/nvidia-cosmos-physical-ai.md) | 2025-01-06 | [NVIDIA Engineering: Cosmos World Foundation Models & Synthetic Data Pipelines for AV](https://www.nvidia.com/en-us/ai/cosmos/) | simulation, data-engine, training-infra | NVIDIA's engineering blueprint for Physical AI world foundation models (Cosmos): video curation pipelines, diffusion/autoregressive tokenizers, and synthetic long-tail AV data generation. |
| [`blog/waymo-foundation-model-safety`](../nodes/blogs/waymo-foundation-model-safety.md) | 2024-11-01 | [Waymo Engineering: Scaling Foundation Models, Closed-Loop Simulation & Safety Validation](https://waymo.com/blog/2024/10/introducing-emma) | eval-harness, safety-guardrails, distillation-deployment | Waymo's engineering perspective on bridging large multimodal foundation models (EMMA) to production safety via offline distillation, reactive closed-loop simulation, and safety guardrails. |
| [`blog/wayve-gaia-world-models`](../nodes/blogs/wayve-gaia-world-models.md) | 2024-05-01 | [Wayve Engineering: Scaling Embodied World Models & Fleet Data Engines for E2E Driving](https://wayve.ai/thinking/scaling-gaia-1/) | data-engine, simulation, training-infra | Production engineering lessons from Wayve on scaling driving world models (GAIA), semantic tokenization, and pairing fleet data engines with mapless E2E driving. |

## Canonical Entity Registry (Reuse These IDs!)

### Techniques (8)
- `technique/4d-occupancy-bev-pretraining`: **Multi-View BEV & 4D Occupancy Representation Pre-Training** _[pre-training]_ — Lifts multi-camera features into temporally aligned 3D/4D Bird's-Eye-View or voxel occupancy grids via self-supervised or LiDAR-distilled pre-training.
- `technique/closed-loop-rl-post-training`: **Closed-Loop & World-Model-in-the-Loop RL Post-Training** _[post-training]_ — Post-trains an imitation-initialized driving policy via RL (PPO/GRPO/DPO) inside a photorealistic 3DGS or generative world model using safety, progress, and comfort rewards.
- `technique/dual-system-async-inference`: **Dual-System Fast/Slow Architecture & Distillation** _[post-training]_ — Pairs a low-frequency VLM reasoning backbone (1–2 Hz System 2) with a high-frequency real-time trajectory planner (10–20 Hz System 1), or distills offline teachers into edge policies.
- `technique/multi-teacher-hydration-distillation`: **Multi-Teacher Simulation & Human Knowledge Distillation (Hydra)** _[mid-training, post-training]_ — Trains a multi-head trajectory scorer against both human imitation and offline rule-based simulation metrics (collision, drivable area, comfort, TTC).
- `technique/truncated-diffusion-planning`: **Anchor-Conditioned Truncated Diffusion / Flow Matching Planning** _[mid-training, post-training]_ — Starts diffusion denoising from Gaussian-perturbed multi-mode trajectory anchors instead of pure noise, enabling multi-modal planning in 2 denoising steps.
- `technique/vectorized-scene-planning`: **Vectorized Query-Based Scene Representation & Planning** _[mid-training]_ — Replaces dense rasterized occupancy/BEV grids with sparse vectorized agent and map queries passed end-to-end to the planner.
- `technique/vla-cot-adaptation`: **VLM/VLA Driving Adaptation with CoT Reasoning & Waypoint Tokenization** _[mid-training]_ — Adapts pre-trained Vision-Language Models to emit scene explanations, meta-actions, and tokenized future waypoints from raw camera inputs.
- `technique/world-model-pretraining`: **Generative World Model Pre-Training (Video / 4D Token Forecasting)** _[pre-training]_ — Self-supervised pre-training predicting future multi-view video, latent tokens, or 4D occupancy conditioned on ego actions and text.

### Engineering Practices (3)
- `practice/anchor-vocabulary-trajectory-head`: **Clustered Trajectory Vocabulary / Multi-Mode Anchor Planning Heads** _[mid-training]_ — Replace unimodal waypoint regression with K-means clustered trajectory vocabularies scored by multi-objective heads or refined via 2-step truncated diffusion.
- `practice/closed-loop-eval-harness`: **Closed-Loop & Reactive Simulation Evaluation Over Open-Loop L2** _[post-training, cross-cutting]_ — Never gate E2E driving model promotions on open-loop L2 error alone; require multi-metric closed-loop/reactive simulation (NC, DAC, TTC, Comfort, EP) and perturbation tests.
- `practice/shadow-mode-data-engine`: **Shadow-Mode Mining & Iterative Long-Tail Data Engine** _[pre-training, mid-training]_ — Continuously mine disengagement, divergence, and rare-scenario clips from fleet shadow mode, auto-label via offline foundation teachers, and rebalance training mixtures.

### Benchmarks & Datasets (4)
- `benchmark/bench2drive`: **Bench2Drive (Multi-Ability Closed-Loop CARLA Benchmark)** — Closed-loop CARLA v2 benchmark evaluating 44 interactive driving scenarios across 220 routes with standardized expert training data.
- `benchmark/navsim`: **NAVSIM (Non-Reactive Closed-Loop Simulation Benchmark)** — Data-driven pseudo-closed-loop benchmark built on OpenScene/nuPlan scoring multi-metric safety and progress via PDMS.
- `benchmark/nuscenes`: **nuScenes Open-Loop Planning** — Widely used 1,000-scene multi-sensor dataset; its open-loop L2 planning metric is known to suffer from ego-status shortcuts.
- `benchmark/wod-e2e`: **Waymo Open Dataset (WOD / WOD-E2E)** — Large-scale real-world AV benchmark suite including long-tail end-to-end driving scenarios with rater feedback evaluation.

### Failure Modes (5)
- `failure_mode/causal-confusion`: **Causal Confusion & Covariate Shift in Imitation Learning** _[mid-training, post-training]_ — Pure behavioral cloning latches onto spurious correlations (e.g., past ego motion) and drifts into unseen recovery states during closed-loop rollouts.
- `failure_mode/inference-latency-bottleneck`: **On-Vehicle Inference Latency Bottleneck** _[post-training]_ — Large VLM/VLA backbones and multi-step diffusion heads exceed real-time 10–20 Hz on-car control budgets without truncation or async distillation.
- `failure_mode/long-tail-data-scarcity`: **Long-Tail Rare Event Scarcity** _[pre-training, mid-training]_ — Safety-critical corner cases (construction zones, police hand gestures, wrong-way vehicles) are vanishingly rare in raw fleet logs.
- `failure_mode/mode-collapse`: **Multi-Modal Trajectory Mode Collapse** _[mid-training]_ — Unimodal L1/L2 regression averages conflicting valid maneuvers (e.g., pass left vs. pass right), producing unsafe straight-into-obstacle trajectories.
- `failure_mode/open-loop-closed-loop-gap`: **Open-Loop L2 vs. Closed-Loop Driving Divergence** _[cross-cutting]_ — Models achieving strong open-loop L2 displacement error often fail catastrophically in closed-loop driving due to ego-status extrapolation shortcuts.

### Organizations & Labs (6)
- `org/horizon-robotics`: **Horizon Robotics & HUST VL** — Industry/academic collaboration behind VAD, VADv2, DiffusionDrive, and 3DGS RL post-training (RAD).
- `org/nvidia`: **NVIDIA Autonomous Vehicles & Research** — Develops Hydra-MDP, Cosmos World Foundation Models, neural reconstruction simulation, and DRIVE on-car compute.
- `org/opendrivelab`: **OpenDriveLab (Shanghai AI Lab)** — Open-source autonomous driving lab behind UniAD, DriveLM, Bench2Drive, and OpenScene.
- `org/tesla-ai`: **Tesla AI** — Pioneered fleet-scale shadow-mode data engines, occupancy networks, and vision-only end-to-end neural driving (FSD).
- `org/waymo`: **Waymo** — Commercial robotaxi leader advancing multimodal foundation models (EMMA), closed-loop simulation, and safety evaluation.
- `org/wayve`: **Wayve** — Embodied AI autonomous driving company pioneering mapless E2E driving, GAIA world models, and LINGO driving VLMs.

## Most Connected Hubs

| Node ID | Type | Degree | Title |
| :--- | :--- | ---: | :--- |
| `paper/diffusiondrive` | `paper` | 12 | DiffusionDrive: Truncated Diffusion Model for End-to-End Autonomous Driving |
| `failure_mode/open-loop-closed-loop-gap` | `failure_mode` | 11 | Open-Loop L2 vs. Closed-Loop Driving Divergence |
| `paper/vad` | `paper` | 11 | VAD: Vectorized Scene Representation for Efficient Autonomous Driving |
| `failure_mode/long-tail-data-scarcity` | `failure_mode` | 9 | Long-Tail Rare Event Scarcity |
| `paper/hydra-mdp` | `paper` | 9 | Hydra-MDP: End-to-end Multimodal Planning with Multi-target Hydra-Distillation |
| `technique/world-model-pretraining` | `technique` | 8 | Generative World Model Pre-Training (Video / 4D Token Forecasting) |
| `blog/waymo-foundation-model-safety` | `blog` | 7 | Waymo Engineering: Scaling Foundation Models, Closed-Loop Simulation & Safety Validation |
| `paper/uniad` | `paper` | 7 | Planning-oriented Autonomous Driving (UniAD) |
| `technique/vla-cot-adaptation` | `technique` | 7 | VLM/VLA Driving Adaptation with CoT Reasoning & Waypoint Tokenization |
| `failure_mode/inference-latency-bottleneck` | `failure_mode` | 6 | On-Vehicle Inference Latency Bottleneck |
| `paper/emma` | `paper` | 6 | EMMA: End-to-End Multimodal Model for Autonomous Driving |
| `paper/rad` | `paper` | 6 | RAD: Training an End-to-End Autonomous Driving Policy via Reinforcement Learning in a 3DGS World Model |
