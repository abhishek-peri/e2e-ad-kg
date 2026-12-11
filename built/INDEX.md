# E2E Autonomous Driving Knowledge Graph — INDEX

> Auto-generated orientation map (`86` nodes, `258` typed edges). Read this first, then query with `python3 e2e-ad-kg/scripts/kg.py`.

## Overview Counts

| Node Type | Count |
| :--- | ---: |
| `paper` | 48 |
| `blog` | 3 |
| `technique` | 12 |
| `practice` | 3 |
| `benchmark` | 4 |
| `failure_mode` | 7 |
| `org` | 9 |

## Papers by Training Stage

### `pre-training` (9)

| ID | Date | Title & Sources | Paradigm | Key Techniques |
| :--- | :--- | :--- | :--- | :--- |
| [`paper/minsu-wam-action-sensitive-bisimulation`](../nodes/papers/minsu-wam-action-sensitive-bisimulation.md) | 2026-12-03 | [Why Reconstruction Hurts Driving: Minimal Sufficient World-Action Models via Action-Sensitive Bisimulation Flow Matching](https://arxiv.org/abs/2612.05187) ([pdf](https://arxiv.org/pdf/2612.05187)) | world-model | world-model-pretraining |
| [`paper/codewam`](../nodes/papers/codewam.md) | 2026-11-24 | [CodeWAM: A Code World Action Model for End-to-End Autonomous Driving](https://arxiv.org/abs/2611.32483) ([pdf](https://arxiv.org/pdf/2611.32483)) | world-model | world-model-pretraining |
| [`paper/community-driven-data-paradigm`](../nodes/papers/community-driven-data-paradigm.md) | 2026-09-25 | [Autonomous Driving Research Requires a Community-Driven Data Paradigm](https://arxiv.org/abs/2610.08825) ([pdf](https://arxiv.org/pdf/2610.08825)) | imitation-learning | real-synthetic-data-mixing |
| [`paper/dreamstream`](../nodes/papers/dreamstream.md) | 2026-09-22 | [DreamStream: Towards Policy-Oriented Generative Simulation for End-to-End Driving](https://arxiv.org/abs/2609.26792) ([pdf](https://arxiv.org/pdf/2609.26792)) | world-model | world-model-pretraining, generative-adversarial-sim-rl |
| [`paper/geoworldad`](../nodes/papers/geoworldad.md) | 2026-07-20 | [GeoWorldAD: Geometry World Action Model for Autonomous Driving](https://arxiv.org/abs/2607.17521) ([pdf](https://arxiv.org/pdf/2607.17521)) | world-model, occupancy-e2e | latent-world-action-reasoning, 4d-occupancy-bev-pretraining |
| [`paper/orbis-2`](../nodes/papers/orbis-2.md) | 2026-07-17 | [Orbis 2: A Hierarchical World Model for Driving](https://arxiv.org/abs/2607.15898) ([pdf](https://arxiv.org/pdf/2607.15898)) | world-model | world-model-pretraining, latent-world-action-reasoning |
| [`paper/universe-vam`](../nodes/papers/universe-vam.md) | 2026-07-06 | [UNIVERSE: Unified Video Action Models for Autonomous Driving with Flexible Mask-Modulated Modality Generation](https://arxiv.org/abs/2607.05133) ([pdf](https://arxiv.org/pdf/2607.05133) · [code](https://github.com/xiaomi-mlab/UNIVERSE)) | world-model, diffusion-policy | world-model-pretraining, latent-world-action-reasoning |
| [`paper/closed-loop-dynamic-data-mixture`](../nodes/papers/closed-loop-dynamic-data-mixture.md) | 2026-05-20 | [Closed Loop Dynamic Driving Data Mixture for Real-Synthetic Co-Training](https://arxiv.org/abs/2605.21372) ([pdf](https://arxiv.org/pdf/2605.21372)) | imitation-learning, world-model | real-synthetic-data-mixing |
| [`paper/gaia-1`](../nodes/papers/gaia-1.md) | 2023-09-29 | [GAIA-1: A Generative World Model for Autonomous Driving](https://arxiv.org/abs/2309.17080) ([pdf](https://arxiv.org/pdf/2309.17080)) | world-model | world-model-pretraining |

### `mid-training` (30)

| ID | Date | Title & Sources | Paradigm | Key Techniques |
| :--- | :--- | :--- | :--- | :--- |
| [`paper/coarse-to-refine-vla`](../nodes/papers/coarse-to-refine-vla.md) | 2026-12-03 | [Coarse-to-Refine: Trajectory Self-Refinement in Single Autoregressive Pass for Driving VLA](https://arxiv.org/abs/2612.04922) ([pdf](https://arxiv.org/pdf/2612.04922)) | vla | vla-cot-adaptation, adaptive-vla-efficiency |
| [`paper/commit2drive`](../nodes/papers/commit2drive.md) | 2026-11-25 | [Commit2Drive: Perception-Grounded Language Decisions as Commitments for Trajectory Planning in Vision-Language-Action Driving Models](https://arxiv.org/abs/2611.34614) ([pdf](https://arxiv.org/pdf/2611.34614)) | vla | vla-cot-adaptation |
| [`paper/geovldrive`](../nodes/papers/geovldrive.md) | 2026-11-24 | [GeoVLDrive: Geometry-Grounded Vision-Language Reasoning for Autonomous Driving](https://arxiv.org/abs/2611.32510) ([pdf](https://arxiv.org/pdf/2611.32510)) | vla | vla-cot-adaptation, vectorized-scene-planning |
| [`paper/rethinking-counterfactual-vlm-driving`](../nodes/papers/rethinking-counterfactual-vlm-driving.md) | 2026-11-18 | [Teaching VLMs What to Say, Not How to Reason: Rethinking Counterfactual Reasoning in Autonomous Driving](https://arxiv.org/abs/2611.24376) ([pdf](https://arxiv.org/pdf/2611.24376)) | vla | vla-cot-adaptation |
| [`paper/agentworld`](../nodes/papers/agentworld.md) | 2026-11-17 | [Learning Agent-Centric Vision-Language-Action World Models for Autonomous Driving](https://arxiv.org/abs/2611.22880) ([pdf](https://arxiv.org/pdf/2611.22880)) | vla, world-model, rl-e2e | latent-world-action-reasoning, closed-loop-rl-post-training |
| [`paper/triplet-incremental-driving-vlm`](../nodes/papers/triplet-incremental-driving-vlm.md) | 2026-11-12 | [From Foundation VLM to Versatile Driving VLM: A Triplet Incremental Training Approach](https://arxiv.org/abs/2611.16727) ([pdf](https://arxiv.org/pdf/2611.16727)) | vla | vla-cot-adaptation |
| [`paper/autovla-d`](../nodes/papers/autovla-d.md) | 2026-11-09 | [AutoVLA-D: Learn a Trajectory-Geometric Condition from Reasoning for Autonomous Driving VLA](https://arxiv.org/abs/2611.12382) ([pdf](https://arxiv.org/pdf/2611.12382)) | vla | vla-cot-adaptation |
| [`paper/steer-adaptive-reasoning`](../nodes/papers/steer-adaptive-reasoning.md) | 2026-10-31 | [STEER: Route-Aware Adaptive Reasoning for Autonomous Driving](https://arxiv.org/abs/2611.00718) ([pdf](https://arxiv.org/pdf/2611.00718)) | vla | adaptive-vla-efficiency, vla-cot-adaptation |
| [`paper/drivemind-belief-tracking`](../nodes/papers/drivemind-belief-tracking.md) | 2026-10-23 | [DriveMind: Mind-Evolving Belief Tracking for Closed-Loop Autonomous Driving](https://arxiv.org/abs/2610.32069) ([pdf](https://arxiv.org/pdf/2610.32069)) | vla | vla-cot-adaptation |
| [`paper/lecdrive`](../nodes/papers/lecdrive.md) | 2026-10-19 | [Think Densely, Act Sparsely: Latent Expert Cognitive Chains for Vision-Language-Action Autonomous Driving](https://arxiv.org/abs/2610.25734) ([pdf](https://arxiv.org/pdf/2610.25734)) | vla, world-model | latent-world-action-reasoning, vla-cot-adaptation |
| [`paper/safedrivevla`](../nodes/papers/safedrivevla.md) | 2026-10-14 | [SafeDriveVLA: Navigation-Conditioned World Model Dreaming for Conflict-Aware End-to-End Autonomous Driving](https://arxiv.org/abs/2610.20609) ([pdf](https://arxiv.org/pdf/2610.20609)) | vla, world-model | vla-cot-adaptation, latent-world-action-reasoning, generative-adversarial-sim-rl |
| [`paper/geocotdrive`](../nodes/papers/geocotdrive.md) | 2026-10-07 | [Explicit Geometric Chain-of-Thought for Vision-Language-Action in Autonomous Driving](https://arxiv.org/abs/2610.10390) ([pdf](https://arxiv.org/pdf/2610.10390) · [code](https://github.com/TabGuigui/GeoCoTDrive)) | vla | vla-cot-adaptation |
| [`paper/five-vla`](../nodes/papers/five-vla.md) | 2026-09-16 | [FIVE-VLA: Fast and EffectIVE Autonomous Driving with Recurrent Action Memory](https://arxiv.org/abs/2609.18623) ([pdf](https://arxiv.org/pdf/2609.18623)) | vla | adaptive-vla-efficiency, vla-cot-adaptation |
| [`paper/geoworldad`](../nodes/papers/geoworldad.md) | 2026-07-20 | [GeoWorldAD: Geometry World Action Model for Autonomous Driving](https://arxiv.org/abs/2607.17521) ([pdf](https://arxiv.org/pdf/2607.17521)) | world-model, occupancy-e2e | latent-world-action-reasoning, 4d-occupancy-bev-pretraining |
| [`paper/universe-vam`](../nodes/papers/universe-vam.md) | 2026-07-06 | [UNIVERSE: Unified Video Action Models for Autonomous Driving with Flexible Mask-Modulated Modality Generation](https://arxiv.org/abs/2607.05133) ([pdf](https://arxiv.org/pdf/2607.05133) · [code](https://github.com/xiaomi-mlab/UNIVERSE)) | world-model, diffusion-policy | world-model-pretraining, latent-world-action-reasoning |
| [`paper/flowr2a`](../nodes/papers/flowr2a.md) | 2026-06-23 | [FlowR2A: Learning Reward-to-Action Distribution for Multimodal Driving Planning](https://arxiv.org/abs/2606.24231) ([pdf](https://arxiv.org/pdf/2606.24231)) | diffusion-policy, rl-e2e | truncated-diffusion-planning, multi-teacher-hydration-distillation |
| [`paper/nureasoning`](../nodes/papers/nureasoning.md) | 2026-05-29 | [nuReasoning: A Reasoning-Centric Dataset and Benchmark for Long-Tail Autonomous Driving](https://arxiv.org/abs/2605.31572) ([pdf](https://arxiv.org/pdf/2605.31572)) | vla | - |
| [`paper/closed-loop-dynamic-data-mixture`](../nodes/papers/closed-loop-dynamic-data-mixture.md) | 2026-05-20 | [Closed Loop Dynamic Driving Data Mixture for Real-Synthetic Co-Training](https://arxiv.org/abs/2605.21372) ([pdf](https://arxiv.org/pdf/2605.21372)) | imitation-learning, world-model | real-synthetic-data-mixing |
| [`paper/maple-latent-play`](../nodes/papers/maple-latent-play.md) | 2026-05-13 | [MAPLE: Latent Multi-Agent Play for End-to-End Autonomous Driving](https://arxiv.org/abs/2605.14201) ([pdf](https://arxiv.org/pdf/2605.14201)) | vla, world-model, rl-e2e | latent-world-action-reasoning, closed-loop-rl-post-training |
| [`paper/coworld-vla`](../nodes/papers/coworld-vla.md) | 2026-05-11 | [CoWorld-VLA: Thinking in a Multi-Expert World Model for Autonomous Driving](https://arxiv.org/abs/2605.10426) ([pdf](https://arxiv.org/pdf/2605.10426)) | vla, world-model, diffusion-policy | latent-world-action-reasoning, truncated-diffusion-planning |
| [`paper/last-vla`](../nodes/papers/last-vla.md) | 2026-03-02 | [LaST-VLA: Thinking in Latent Spatio-Temporal Space for Vision-Language-Action in Autonomous Driving](https://arxiv.org/abs/2603.01928) ([pdf](https://arxiv.org/pdf/2603.01928)) | vla, world-model | latent-world-action-reasoning, vla-cot-adaptation |
| [`paper/dual-systems-vlm-vision-e2e`](../nodes/papers/dual-systems-vlm-vision-e2e.md) | 2026-02-11 | [From Representational Complementarity to Dual Systems: Synergizing VLM and Vision-Only Backbones for End-to-End Driving](https://arxiv.org/abs/2602.10719) ([pdf](https://arxiv.org/pdf/2602.10719)) | dual-system, vla, diffusion-policy | dual-system-async-inference, truncated-diffusion-planning |
| [`paper/gero-scenario-rollouts`](../nodes/papers/gero-scenario-rollouts.md) | 2026-01-16 | [Generative Scenario Rollouts for End-to-End Autonomous Driving](https://arxiv.org/abs/2601.11475) ([pdf](https://arxiv.org/pdf/2601.11475)) | vla, world-model, rl-e2e | latent-world-action-reasoning, closed-loop-rl-post-training |
| [`paper/aligndrive`](../nodes/papers/aligndrive.md) | 2026-01-05 | [AlignDrive: Aligned Lateral-Longitudinal Planning for End-to-End Autonomous Driving](https://arxiv.org/abs/2601.01762) ([pdf](https://arxiv.org/pdf/2601.01762)) | modular-e2e | vectorized-scene-planning |
| [`paper/reasoning-planning-disconnect-vlm`](../nodes/papers/reasoning-planning-disconnect-vlm.md) | 2025-10-06 | [More Than Meets the Eye? Uncovering the Reasoning-Planning Disconnect in Training Vision-Language Driving Models](https://arxiv.org/abs/2510.04532) ([pdf](https://arxiv.org/pdf/2510.04532)) | vla | vla-cot-adaptation |
| [`paper/diffusiondrive`](../nodes/papers/diffusiondrive.md) | 2024-11-22 | [DiffusionDrive: Truncated Diffusion Model for End-to-End Autonomous Driving](https://arxiv.org/abs/2411.15139) ([pdf](https://arxiv.org/pdf/2411.15139) · [code](https://github.com/hustvl/DiffusionDrive)) | diffusion-policy, modular-e2e | truncated-diffusion-planning, vectorized-scene-planning |
| [`paper/emma`](../nodes/papers/emma.md) | 2024-10-30 | [EMMA: End-to-End Multimodal Model for Autonomous Driving](https://arxiv.org/abs/2410.23262) ([pdf](https://arxiv.org/pdf/2410.23262)) | vla | vla-cot-adaptation |
| [`paper/hydra-mdp`](../nodes/papers/hydra-mdp.md) | 2024-06-10 | [Hydra-MDP: End-to-end Multimodal Planning with Multi-target Hydra-Distillation](https://arxiv.org/abs/2406.06978) ([pdf](https://arxiv.org/pdf/2406.06978) · [code](https://github.com/NVlabs/Hydra-MDP)) | modular-e2e, imitation-learning | multi-teacher-hydration-distillation |
| [`paper/vad`](../nodes/papers/vad.md) | 2023-03-21 | [VAD: Vectorized Scene Representation for Efficient Autonomous Driving](https://arxiv.org/abs/2303.12077) ([pdf](https://arxiv.org/pdf/2303.12077) · [code](https://github.com/hustvl/VAD)) | modular-e2e | vectorized-scene-planning, 4d-occupancy-bev-pretraining |
| [`paper/uniad`](../nodes/papers/uniad.md) | 2022-12-20 | [Planning-oriented Autonomous Driving (UniAD)](https://arxiv.org/abs/2212.10156) ([pdf](https://arxiv.org/pdf/2212.10156) · [code](https://github.com/OpenDriveLab/UniAD)) | modular-e2e | 4d-occupancy-bev-pretraining |

### `post-training` (23)

| ID | Date | Title & Sources | Paradigm | Key Techniques |
| :--- | :--- | :--- | :--- | :--- |
| [`paper/coarse-to-refine-vla`](../nodes/papers/coarse-to-refine-vla.md) | 2026-12-03 | [Coarse-to-Refine: Trajectory Self-Refinement in Single Autoregressive Pass for Driving VLA](https://arxiv.org/abs/2612.04922) ([pdf](https://arxiv.org/pdf/2612.04922)) | vla | vla-cot-adaptation, adaptive-vla-efficiency |
| [`paper/trailblazer-speculative-trajectory-decoding`](../nodes/papers/trailblazer-speculative-trajectory-decoding.md) | 2026-12-01 | [Trailblazer: Speculative Trajectory Decoding for Faster Autoregressive Driving VLAs](https://arxiv.org/abs/2612.01806) ([pdf](https://arxiv.org/pdf/2612.01806)) | vla | vla-cot-adaptation |
| [`paper/axe-alpasim-challenge`](../nodes/papers/axe-alpasim-challenge.md) | 2026-11-23 | [AXE: AlpaSim E2E Closed Loop Challenge Technical Report](https://arxiv.org/abs/2611.30511) ([pdf](https://arxiv.org/pdf/2611.30511)) | rl-e2e, imitation-learning | closed-loop-rl-post-training |
| [`paper/agentworld`](../nodes/papers/agentworld.md) | 2026-11-17 | [Learning Agent-Centric Vision-Language-Action World Models for Autonomous Driving](https://arxiv.org/abs/2611.22880) ([pdf](https://arxiv.org/pdf/2611.22880)) | vla, world-model, rl-e2e | latent-world-action-reasoning, closed-loop-rl-post-training |
| [`paper/steer-adaptive-reasoning`](../nodes/papers/steer-adaptive-reasoning.md) | 2026-10-31 | [STEER: Route-Aware Adaptive Reasoning for Autonomous Driving](https://arxiv.org/abs/2611.00718) ([pdf](https://arxiv.org/pdf/2611.00718)) | vla | adaptive-vla-efficiency, vla-cot-adaptation |
| [`paper/drivemind-belief-tracking`](../nodes/papers/drivemind-belief-tracking.md) | 2026-10-23 | [DriveMind: Mind-Evolving Belief Tracking for Closed-Loop Autonomous Driving](https://arxiv.org/abs/2610.32069) ([pdf](https://arxiv.org/pdf/2610.32069)) | vla | vla-cot-adaptation |
| [`paper/drivemlp-egrl`](../nodes/papers/drivemlp-egrl.md) | 2026-10-21 | [DriveMLP: When Training Strategy Outperforms Model Complexity in Autonomous Driving](https://arxiv.org/abs/2610.29676) ([pdf](https://arxiv.org/pdf/2610.29676)) | rl-e2e, imitation-learning | closed-loop-rl-post-training |
| [`paper/scene-adaptive-vla`](../nodes/papers/scene-adaptive-vla.md) | 2026-10-17 | [Scene-Adaptive VLA: Efficient Autonomous Driving via Dynamic Layer Routing](https://arxiv.org/abs/2610.24590) ([pdf](https://arxiv.org/pdf/2610.24590)) | vla | adaptive-vla-efficiency |
| [`paper/safedrivevla`](../nodes/papers/safedrivevla.md) | 2026-10-14 | [SafeDriveVLA: Navigation-Conditioned World Model Dreaming for Conflict-Aware End-to-End Autonomous Driving](https://arxiv.org/abs/2610.20609) ([pdf](https://arxiv.org/pdf/2610.20609)) | vla, world-model | vla-cot-adaptation, latent-world-action-reasoning, generative-adversarial-sim-rl |
| [`paper/dreamstream`](../nodes/papers/dreamstream.md) | 2026-09-22 | [DreamStream: Towards Policy-Oriented Generative Simulation for End-to-End Driving](https://arxiv.org/abs/2609.26792) ([pdf](https://arxiv.org/pdf/2609.26792)) | world-model | world-model-pretraining, generative-adversarial-sim-rl |
| [`paper/five-vla`](../nodes/papers/five-vla.md) | 2026-09-16 | [FIVE-VLA: Fast and EffectIVE Autonomous Driving with Recurrent Action Memory](https://arxiv.org/abs/2609.18623) ([pdf](https://arxiv.org/pdf/2609.18623)) | vla | adaptive-vla-efficiency, vla-cot-adaptation |
| [`paper/universe-vam`](../nodes/papers/universe-vam.md) | 2026-07-06 | [UNIVERSE: Unified Video Action Models for Autonomous Driving with Flexible Mask-Modulated Modality Generation](https://arxiv.org/abs/2607.05133) ([pdf](https://arxiv.org/pdf/2607.05133) · [code](https://github.com/xiaomi-mlab/UNIVERSE)) | world-model, diffusion-policy | world-model-pretraining, latent-world-action-reasoning |
| [`paper/flowr2a`](../nodes/papers/flowr2a.md) | 2026-06-23 | [FlowR2A: Learning Reward-to-Action Distribution for Multimodal Driving Planning](https://arxiv.org/abs/2606.24231) ([pdf](https://arxiv.org/pdf/2606.24231)) | diffusion-policy, rl-e2e | truncated-diffusion-planning, multi-teacher-hydration-distillation |
| [`paper/evodrive`](../nodes/papers/evodrive.md) | 2026-06-02 | [EvoDrive: Pareto Evolution for Safety-Critical Autonomous Driving via Self-Improving LLM Agents](https://arxiv.org/abs/2606.03678) ([pdf](https://arxiv.org/pdf/2606.03678)) | rl-e2e | generative-adversarial-sim-rl |
| [`paper/stressdream`](../nodes/papers/stressdream.md) | 2026-05-29 | [StressDream: Steering Video World Models for Robust Policy Evaluation and Improvement](https://arxiv.org/abs/2606.00267) ([pdf](https://arxiv.org/pdf/2606.00267)) | world-model, diffusion-policy | world-model-pretraining, generative-adversarial-sim-rl |
| [`paper/maple-latent-play`](../nodes/papers/maple-latent-play.md) | 2026-05-13 | [MAPLE: Latent Multi-Agent Play for End-to-End Autonomous Driving](https://arxiv.org/abs/2605.14201) ([pdf](https://arxiv.org/pdf/2605.14201)) | vla, world-model, rl-e2e | latent-world-action-reasoning, closed-loop-rl-post-training |
| [`paper/bridgesim`](../nodes/papers/bridgesim.md) | 2026-04-12 | [BridgeSim: Unveiling the OL-CL Gap in End-to-End Autonomous Driving](https://arxiv.org/abs/2604.10856) ([pdf](https://arxiv.org/pdf/2604.10856) · [code](https://github.com/VAIL-UCLA/BridgeSim)) | imitation-learning, rl-e2e | - |
| [`paper/adv-0-adversarial-driving`](../nodes/papers/adv-0-adversarial-driving.md) | 2026-03-16 | [Preference-Guided Adversarial Policy Optimization for Long-Tail Robust Driving](https://arxiv.org/abs/2603.15221) ([pdf](https://arxiv.org/pdf/2603.15221)) | rl-e2e | generative-adversarial-sim-rl, closed-loop-rl-post-training |
| [`paper/dual-systems-vlm-vision-e2e`](../nodes/papers/dual-systems-vlm-vision-e2e.md) | 2026-02-11 | [From Representational Complementarity to Dual Systems: Synergizing VLM and Vision-Only Backbones for End-to-End Driving](https://arxiv.org/abs/2602.10719) ([pdf](https://arxiv.org/pdf/2602.10719)) | dual-system, vla, diffusion-policy | dual-system-async-inference, truncated-diffusion-planning |
| [`paper/gero-scenario-rollouts`](../nodes/papers/gero-scenario-rollouts.md) | 2026-01-16 | [Generative Scenario Rollouts for End-to-End Autonomous Driving](https://arxiv.org/abs/2601.11475) ([pdf](https://arxiv.org/pdf/2601.11475)) | vla, world-model, rl-e2e | latent-world-action-reasoning, closed-loop-rl-post-training |
| [`paper/rad`](../nodes/papers/rad.md) | 2025-02-18 | [RAD: Training an End-to-End Autonomous Driving Policy via Reinforcement Learning in a 3DGS World Model](https://arxiv.org/abs/2502.13144) ([pdf](https://arxiv.org/pdf/2502.13144) · [code](https://github.com/hustvl/RAD)) | rl-e2e, world-model | closed-loop-rl-post-training, world-model-pretraining |
| [`paper/diffusiondrive`](../nodes/papers/diffusiondrive.md) | 2024-11-22 | [DiffusionDrive: Truncated Diffusion Model for End-to-End Autonomous Driving](https://arxiv.org/abs/2411.15139) ([pdf](https://arxiv.org/pdf/2411.15139) · [code](https://github.com/hustvl/DiffusionDrive)) | diffusion-policy, modular-e2e | truncated-diffusion-planning, vectorized-scene-planning |
| [`paper/hydra-mdp`](../nodes/papers/hydra-mdp.md) | 2024-06-10 | [Hydra-MDP: End-to-end Multimodal Planning with Multi-target Hydra-Distillation](https://arxiv.org/abs/2406.06978) ([pdf](https://arxiv.org/pdf/2406.06978) · [code](https://github.com/NVlabs/Hydra-MDP)) | modular-e2e, imitation-learning | multi-teacher-hydration-distillation |

### `full-stack` (3)

| ID | Date | Title & Sources | Paradigm | Key Techniques |
| :--- | :--- | :--- | :--- | :--- |
| [`paper/axe-alpasim-challenge`](../nodes/papers/axe-alpasim-challenge.md) | 2026-11-23 | [AXE: AlpaSim E2E Closed Loop Challenge Technical Report](https://arxiv.org/abs/2611.30511) ([pdf](https://arxiv.org/pdf/2611.30511)) | rl-e2e, imitation-learning | closed-loop-rl-post-training |
| [`paper/emma`](../nodes/papers/emma.md) | 2024-10-30 | [EMMA: End-to-End Multimodal Model for Autonomous Driving](https://arxiv.org/abs/2410.23262) ([pdf](https://arxiv.org/pdf/2410.23262)) | vla | vla-cot-adaptation |
| [`paper/uniad`](../nodes/papers/uniad.md) | 2022-12-20 | [Planning-oriented Autonomous Driving (UniAD)](https://arxiv.org/abs/2212.10156) ([pdf](https://arxiv.org/pdf/2212.10156) · [code](https://github.com/OpenDriveLab/UniAD)) | modular-e2e | 4d-occupancy-bev-pretraining |

### `cross-cutting` (8)

| ID | Date | Title & Sources | Paradigm | Key Techniques |
| :--- | :--- | :--- | :--- | :--- |
| [`paper/rethinking-counterfactual-vlm-driving`](../nodes/papers/rethinking-counterfactual-vlm-driving.md) | 2026-11-18 | [Teaching VLMs What to Say, Not How to Reason: Rethinking Counterfactual Reasoning in Autonomous Driving](https://arxiv.org/abs/2611.24376) ([pdf](https://arxiv.org/pdf/2611.24376)) | vla | vla-cot-adaptation |
| [`paper/mechanistic-interpretability-e2e-driving`](../nodes/papers/mechanistic-interpretability-e2e-driving.md) | 2026-10-30 | [Mechanistic Interpretability for End-to-End Self-Driving](https://arxiv.org/abs/2610.41185) ([pdf](https://arxiv.org/pdf/2610.41185)) | imitation-learning | - |
| [`paper/drivehierarchy`](../nodes/papers/drivehierarchy.md) | 2026-09-25 | [DriveHierarchy: A Benchmark for Diagnosing VLM Driving Capabilities from Open-Loop Understanding to Closed-Loop Execution](https://arxiv.org/abs/2609.31814) ([pdf](https://arxiv.org/pdf/2609.31814)) | vla | - |
| [`paper/community-driven-data-paradigm`](../nodes/papers/community-driven-data-paradigm.md) | 2026-09-25 | [Autonomous Driving Research Requires a Community-Driven Data Paradigm](https://arxiv.org/abs/2610.08825) ([pdf](https://arxiv.org/pdf/2610.08825)) | imitation-learning | real-synthetic-data-mixing |
| [`paper/nureasoning`](../nodes/papers/nureasoning.md) | 2026-05-29 | [nuReasoning: A Reasoning-Centric Dataset and Benchmark for Long-Tail Autonomous Driving](https://arxiv.org/abs/2605.31572) ([pdf](https://arxiv.org/pdf/2605.31572)) | vla | - |
| [`paper/bridgesim`](../nodes/papers/bridgesim.md) | 2026-04-12 | [BridgeSim: Unveiling the OL-CL Gap in End-to-End Autonomous Driving](https://arxiv.org/abs/2604.10856) ([pdf](https://arxiv.org/pdf/2604.10856) · [code](https://github.com/VAIL-UCLA/BridgeSim)) | imitation-learning, rl-e2e | - |
| [`paper/reasoning-planning-disconnect-vlm`](../nodes/papers/reasoning-planning-disconnect-vlm.md) | 2025-10-06 | [More Than Meets the Eye? Uncovering the Reasoning-Planning Disconnect in Training Vision-Language Driving Models](https://arxiv.org/abs/2510.04532) ([pdf](https://arxiv.org/pdf/2510.04532)) | vla | vla-cot-adaptation |
| [`paper/ad-mlp-ego-status`](../nodes/papers/ad-mlp-ego-status.md) | 2023-12-05 | [Is Ego Status All You Need for Open-Loop End-to-End Autonomous Driving?](https://arxiv.org/abs/2312.03031) ([pdf](https://arxiv.org/pdf/2312.03031)) | imitation-learning | - |

## Engineering Blogs & Tech Reports

| ID | Date | Title & Source | Eng Area | Summary |
| :--- | :--- | :--- | :--- | :--- |
| [`blog/nvidia-cosmos-physical-ai`](../nodes/blogs/nvidia-cosmos-physical-ai.md) | 2025-01-06 | [NVIDIA Engineering: Cosmos World Foundation Models & Synthetic Data Pipelines for AV](https://www.nvidia.com/en-us/ai/cosmos/) | simulation, data-engine, training-infra | NVIDIA's engineering blueprint for Physical AI world foundation models (Cosmos): video curation pipelines, diffusion/autoregressive tokenizers, and synthetic long-tail AV data generation. |
| [`blog/waymo-foundation-model-safety`](../nodes/blogs/waymo-foundation-model-safety.md) | 2024-11-01 | [Waymo Engineering: Scaling Foundation Models, Closed-Loop Simulation & Safety Validation](https://waymo.com/blog/2024/10/introducing-emma) | eval-harness, safety-guardrails, distillation-deployment | Waymo's engineering perspective on bridging large multimodal foundation models (EMMA) to production safety via offline distillation, reactive closed-loop simulation, and safety guardrails. |
| [`blog/wayve-gaia-world-models`](../nodes/blogs/wayve-gaia-world-models.md) | 2024-05-01 | [Wayve Engineering: Scaling Embodied World Models & Fleet Data Engines for E2E Driving](https://wayve.ai/thinking/scaling-gaia-1/) | data-engine, simulation, training-infra | Production engineering lessons from Wayve on scaling driving world models (GAIA), semantic tokenization, and pairing fleet data engines with mapless E2E driving. |

## Canonical Entity Registry (Reuse These IDs!)

### Techniques (12)
- `technique/4d-occupancy-bev-pretraining`: **Multi-View BEV & 4D Occupancy Representation Pre-Training** _[pre-training]_ — Lifts multi-camera features into temporally aligned 3D/4D Bird's-Eye-View or voxel occupancy grids via self-supervised or LiDAR-distilled pre-training.
- `technique/adaptive-vla-efficiency`: **Adaptive Reasoning, Dynamic Routing & Token Compression for Fast VLAs** _[mid-training, post-training]_ — Reduces VLA inference latency via aggressive vision token compression, dynamic layer routing, route-aware CoT triggering, and single-pass coarse-to-refine decoding.
- `technique/closed-loop-rl-post-training`: **Closed-Loop & World-Model-in-the-Loop RL Post-Training** _[post-training]_ — Post-trains an imitation-initialized driving policy via RL (PPO/GRPO/DPO) inside a photorealistic 3DGS or generative world model using safety, progress, and comfort rewards.
- `technique/dual-system-async-inference`: **Dual-System Fast/Slow Architecture & Distillation** _[post-training]_ — Pairs a low-frequency VLM reasoning backbone (1–2 Hz System 2) with a high-frequency real-time trajectory planner (10–20 Hz System 1), or distills offline teachers into edge policies.
- `technique/generative-adversarial-sim-rl`: **Adversarial & Steered World-Model Scenario Generation for Robust RL** _[post-training]_ — Couples closed-loop policy training with adversarial attackers, steered diffusion world-model imaginations, or evolutionary LLM agents to expose and fix long-tail failures.
- `technique/latent-world-action-reasoning`: **Latent World-Action & Multi-Agent Rollout Reasoning** _[pre-training, mid-training, post-training]_ — Unifies world modeling and action planning inside compact latent, geometric, or agent-centric token spaces rather than expensive pixel-level video generation.
- `technique/multi-teacher-hydration-distillation`: **Multi-Teacher Simulation & Human Knowledge Distillation (Hydra)** _[mid-training, post-training]_ — Trains a multi-head trajectory scorer against both human imitation and offline rule-based simulation metrics (collision, drivable area, comfort, TTC).
- `technique/real-synthetic-data-mixing`: **Closed-Loop Real-Synthetic Data Mixing & Curriculum Scaling** _[pre-training, mid-training]_ — Dynamically optimizes scene-type and quantity ratios between real driving logs and synthetic simulator/world-model data under fixed training budgets.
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

### Failure Modes (7)
- `failure_mode/causal-confusion`: **Causal Confusion & Covariate Shift in Imitation Learning** _[mid-training, post-training]_ — Pure behavioral cloning latches onto spurious correlations (e.g., past ego motion) and drifts into unseen recovery states during closed-loop rollouts.
- `failure_mode/inference-latency-bottleneck`: **On-Vehicle Inference Latency Bottleneck** _[post-training]_ — Large VLM/VLA backbones and multi-step diffusion heads exceed real-time 10–20 Hz on-car control budgets without truncation or async distillation.
- `failure_mode/long-tail-data-scarcity`: **Long-Tail Rare Event Scarcity** _[pre-training, mid-training]_ — Safety-critical corner cases (construction zones, police hand gestures, wrong-way vehicles) are vanishingly rare in raw fleet logs.
- `failure_mode/mode-collapse`: **Multi-Modal Trajectory Mode Collapse** _[mid-training]_ — Unimodal L1/L2 regression averages conflicting valid maneuvers (e.g., pass left vs. pass right), producing unsafe straight-into-obstacle trajectories.
- `failure_mode/open-loop-closed-loop-gap`: **Open-Loop L2 vs. Closed-Loop Driving Divergence** _[cross-cutting]_ — Models achieving strong open-loop L2 displacement error often fail catastrophically in closed-loop driving due to ego-status extrapolation shortcuts.
- `failure_mode/reasoning-planning-disconnect`: **Reasoning-Planning Disconnect & CoT Shortcut Learning in VLAs** _[mid-training, post-training]_ — Driving VLAs often generate plausible textual Chain-of-Thought rationales that do not causally drive trajectory predictions, or over-invoke slow CoT on routine scenes.
- `failure_mode/sim-to-real-visual-gap`: **Sim-to-Real Visual & Policy-Perception Gap** _[pre-training, post-training]_ — Synthetic simulators and neural renderers exhibit visual/observational shifts that corrupt policy perception and mask true closed-loop driving failures.

### Organizations & Labs (9)
- `org/horizon-robotics`: **Horizon Robotics & HUST VL** — Industry/academic collaboration behind VAD, VADv2, DiffusionDrive, and 3DGS RL post-training (RAD).
- `org/nvidia`: **NVIDIA Autonomous Vehicles & Research** — Develops Hydra-MDP, Cosmos World Foundation Models, neural reconstruction simulation, and DRIVE on-car compute.
- `org/opendrivelab`: **OpenDriveLab (Shanghai AI Lab)** — Open-source autonomous driving lab behind UniAD, DriveLM, Bench2Drive, and OpenScene.
- `org/qualcomm-ai`: **Qualcomm AI Research** — Develops end-to-end driving policies, latent multi-agent rollouts (MAPLE), generative scenario rollouts (GeRo), and edge-efficient AV stacks.
- `org/tesla-ai`: **Tesla AI** — Pioneered fleet-scale shadow-mode data engines, occupancy networks, and vision-only end-to-end neural driving (FSD).
- `org/vail-ucla`: **UCLA Mobility / VAIL Lab** — Academic lab advancing closed-loop E2E driving evaluation (BridgeSim), policy-oriented generative simulation (DreamStream), and VLA driving.
- `org/waymo`: **Waymo** — Commercial robotaxi leader advancing multimodal foundation models (EMMA), closed-loop simulation, and safety evaluation.
- `org/wayve`: **Wayve** — Embodied AI autonomous driving company pioneering mapless E2E driving, GAIA world models, and LINGO driving VLMs.
- `org/xiaomi-mlab`: **Xiaomi EV / MLab** — Production EV and autonomous driving research group developing unified video-action models (UNIVERSE) and scalable E2E driving stacks.

## Most Connected Hubs

| Node ID | Type | Degree | Title |
| :--- | :--- | ---: | :--- |
| `failure_mode/long-tail-data-scarcity` | `failure_mode` | 21 | Long-Tail Rare Event Scarcity |
| `technique/vla-cot-adaptation` | `technique` | 21 | VLM/VLA Driving Adaptation with CoT Reasoning & Waypoint Tokenization |
| `failure_mode/open-loop-closed-loop-gap` | `failure_mode` | 19 | Open-Loop L2 vs. Closed-Loop Driving Divergence |
| `failure_mode/reasoning-planning-disconnect` | `failure_mode` | 18 | Reasoning-Planning Disconnect & CoT Shortcut Learning in VLAs |
| `failure_mode/inference-latency-bottleneck` | `failure_mode` | 17 | On-Vehicle Inference Latency Bottleneck |
| `failure_mode/causal-confusion` | `failure_mode` | 16 | Causal Confusion & Covariate Shift in Imitation Learning |
| `paper/diffusiondrive` | `paper` | 14 | DiffusionDrive: Truncated Diffusion Model for End-to-End Autonomous Driving |
| `technique/latent-world-action-reasoning` | `technique` | 14 | Latent World-Action & Multi-Agent Rollout Reasoning |
| `technique/world-model-pretraining` | `technique` | 14 | Generative World Model Pre-Training (Video / 4D Token Forecasting) |
| `paper/vad` | `paper` | 12 | VAD: Vectorized Scene Representation for Efficient Autonomous Driving |
| `paper/hydra-mdp` | `paper` | 11 | Hydra-MDP: End-to-end Multimodal Planning with Multi-target Hydra-Distillation |
| `technique/closed-loop-rl-post-training` | `technique` | 11 | Closed-Loop & World-Model-in-the-Loop RL Post-Training |
