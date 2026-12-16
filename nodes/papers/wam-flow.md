---
id: paper/wam-flow
type: paper
title: "WAM-Flow: Parallel Coarse-to-Fine Motion Planning via Discrete Flow Matching for Autonomous Driving"
date: "2025-12-05"
venue: "CVPR 2026"
arxiv_id: "2512.06112"
url: "https://arxiv.org/abs/2512.06112"
code_url: "https://github.com/fudan-generative-vision/WAM-Flow"
authors: "Yifang Xu, Jiahao Cui, Feipeng Cai, Zhihao Zhu, Hanlin Shang, Shan Luan, Mingwang Xu, Neng Zhang, Yaoyi Li, Jia Cai, Siyu Zhu"
stage: [pre-training, mid-training, post-training]
paradigm: [vla, diffusion-policy, rl-e2e]
read_status: deep-read
tags: [cvpr-2026, flow-matching, discrete-flow-matching, grpo, numerical-tokenizer, vla-planning, navsim]
summary: "Casts single-system VLA ego-trajectory planning as parallel discrete flow matching over a metric-aligned numerical token space on Janus-1.5B, combining large-scale driving VQA pre-training with simulator-guided GRPO to reach 90.3 PDMS on NAVSIM-v1 using only a single front-view camera."
edges:
  uses_technique: [technique/flow-matching-e2e-driving, technique/closed-loop-rl-post-training, technique/vla-cot-adaptation]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck, failure_mode/open-loop-closed-loop-gap]
  evaluated_on: [benchmark/navsim, benchmark/nuscenes]
  compares_against: [paper/diffusiondrive, paper/hydra-mdp, paper/uniad, paper/vad]
---

## Core Idea
Single-system autoregressive VLAs unify driving reasoning and trajectory planning in a shared token space, but sequential token decoding incurs high inference latency and exposure bias, while standard text token embeddings fail to encode scalar metric geometry. **WAM-Flow** (Fudan University & Yinwang Intelligent Technology) reformulates VLA motion planning as **discrete flow matching (DFM)** via a continuous-time Markov chain (CTMC) over a structured numerical token space, converting a pretrained autoregressive VLM (**Janus-1.5B** with SigLIP 384x384 vision encoder) into a bidirectional, fully parallel denoiser. Given a single front-view camera image, a natural-language navigation command, and ego states, WAM-Flow generates an 8-waypoint (4-second) trajectory in parallel with a tunable coarse-to-fine compute-accuracy trade-off (1 to 5 denoising steps). To make discrete flow matching effective for continuous driving control, it introduces three pillars: (1) a **metric-aligned numerical tokenizer** (20,001 bins over $[-100, 100]$ at $0.01$ resolution, extending Janus to a 122,401-token vocabulary) trained with a triplet-margin ranking loss so latent Euclidean distances reflect scalar proximity; (2) a **geometry-aware Gibbs conditional probability path** $p_t(x \mid x_1) = \mathrm{softmax}(-\beta_t d(x, x_1))$ driven by tokenizer-induced distances; and (3) **simulator-guided GRPO** post-training that optimizes multiplicative NAVSIM safety penalties (NC, DAC) and weighted performance metrics (EP, TTC, Comfort) while preserving parallel generation.

## Pre / Mid / Post-Training Breakdown
- **Stage 1 — Numerical Embedding Training (Pre-Training Adaptation, 0.4B params)**: Freezes the Janus-1.5B VLA backbone and trains newly initialized numerical embeddings and the expanded LM head on **668K nuPlan** trajectories for 4 epochs (AdamW, lr $1\times 10^{-5}$, batch 80) using $\mathcal{L}_{\mathrm{CE}} + \mathcal{L}_{\mathrm{num}}$ (triplet margin $\alpha = 0.05$).
- **Stage 2 — Multimodal Road-Scene Pre-Training (1.5B params)**: Unfreezes the VLA and trains for 3 epochs on **6.5M VQA pairs** (3.4M general multimodal VQA from LLaVA-v1.5 + 3.1M driving-specific VQA from ReCogDrive, batch 256, lr $1\times 10^{-5}$) under the discrete flow cross-entropy objective $\mathcal{L}_{\mathrm{CE}}$ to inject road-scene perception and causal reasoning priors.
- **Stage 3 — Supervised Fine-Tuning (Mid-Training, 1.5B params)**: Fine-tunes the full VLA for 2 epochs on **668K nuPlan** trajectories with $\mathcal{L}_{\mathrm{CE}}$ (cosine lr $5\times 10^{-6}$, batch 64, 500 warmup steps).
- **Stage 4 — Simulator-Guided GRPO (Post-Training, 1.5B params)**: Performs online RL for 0.5 epoch on **103K NAVSIM** scenes (batch 32, cosine lr $1\times 10^{-6}$, group size $G=3$) with KL regularization to the SFT reference policy and composite reward $R(\tau) = (s_{\mathrm{NC}} \cdot s_{\mathrm{DAC}}) \cdot \frac{5 s_{\mathrm{EP}} + 5 s_{\mathrm{TTC}} + 2 s_{\mathrm{C}}}{12}$, trained on $4\times 8$ Ascend 910B NPUs.

## Engineering Takeaways & Limitations
- **Single-Camera SOTA on NAVSIM-v1 and NAVSIM-v2**: Despite using only a **1x front-view camera** and a 1.5B backbone, 5-step WAM-Flow reaches **90.3 PDMS** on NAVSIM-v1 (NC 99.2, DAC 98.3, TTC 97.0, Comf. 99.7, EP 82.3)—surpassing multi-camera/LiDAR baselines including ReCogDrive (InternVL3-8B, 3x Cam: 89.6), AutoVLA (Qwen2.5-3B, 3x Cam: 89.1), DiffusionDrive (3x Cam + LiDAR: 88.1), and Hydra-MDP++ (86.5)—and achieves **84.7 EPDMS** on NAVSIM-v2 (beating ReCogDrive 83.6 and Artemis 83.1). On nuScenes open-loop evaluation, it achieves **0.12%** avg collision rate (ST-P3 metrics) and **0.23%** avg collision rate (UniAD metrics; 0.00% at 1s).
- **Tunable Slow-Fast Parallel Inference**: With **1 denoising step**, WAM-Flow already attains **89.1 PDMS in 0.09s** (**3x faster** than Janus-1.5B autoregressive decoding at 0.27s and 117x faster than FSDrive at 10.58s), scaling monotonically to 89.7 (2 steps, 0.19s), 90.0 (3 steps, 0.29s), and **90.3 PDMS** (5 steps, 0.48s), saturating at 10 steps (90.2 PDMS, 0.94s).
- **Every Curriculum Stage Compounds**: Ablations on NAVSIM-v1 show steady gains from the Janus text tokenizer (76.2 PDMS) to a dedicated numerical tokenizer (81.1, +4.9), metric-aligned triplet embeddings (83.4, +2.3), 6.5M VQA pre-training (86.7, +3.3), and simulator-guided GRPO (90.3, +3.6). VQA pre-training alone adds +3.4 PDMS even on top of GRPO (86.9 -> 90.3).
- **Limitations**: Extended Comfort (EC) on NAVSIM-v2 drops to **73.9** (versus ReCogDrive's 87.7 and TransFuser's 87.2), reflecting temporal smoothness sensitivity under discrete per-frame parallel sampling. Furthermore, 5-step inference still takes 0.48s (requiring 1-2 steps for tighter real-time budgets), and single-front-camera input limits surround-view awareness in dense urban maneuvers.

## Graph Links
- Techniques: [[flow-matching-e2e-driving]], [[closed-loop-rl-post-training]], [[vla-cot-adaptation]]
- Failure modes: [[inference-latency-bottleneck]], [[open-loop-closed-loop-gap]]
- Benchmarks & baselines: [[navsim]], [[nuscenes]], [[diffusiondrive]], [[hydra-mdp]], [[uniad]], [[vad]]
