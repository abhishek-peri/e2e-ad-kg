---
id: blog/comma-ml-bugs-driving
type: blog
title: "comma.ai Engineering: Bugs That Broke Driving (Machine Learning Edition)"
date: "2026-09-16"
url: "https://blog.comma.ai/ml-bugs/"
authors: ["Yassine Yousfi", "comma.ai Team"]
stage: [pre-training, mid-training, post-training, cross-cutting]
paradigm: [world-model, rl-e2e, imitation-learning]
eng_area: [training-infra, distillation-deployment, architecture, eval-harness]
read_status: deep-read
tags: [ml-debugging, mixed-precision, fp16-overflow, ddp-drift, fsdp2, nccl-timeout, allnorm, cuda-graphs, openpilot]
summary: "Candid production post-mortem from comma.ai dissecting 11 subtle ML engineering bugs across mixed-precision quantization, memory aliasing/leaks, and distributed training (DDP/FSDP2/NCCL/CUDA graphs) that silently degraded world-model and E2E driving policies."
edges:
  uses_technique: [technique/world-model-pretraining, technique/closed-loop-rl-post-training]
  documents_practice: [practice/closed-loop-eval-harness]
  addresses_failure_mode: [failure_mode/inference-latency-bottleneck, failure_mode/long-tail-data-scarcity]
  authored_by_org: [org/comma-ai]
  related_to: [blog/comma-openpilot-world-model-rl, paper/comma-world-model-driving]
---

## Problem & Production Context
In production end-to-end driving, silent ML systems bugs routinely masquerade as algorithmic limitations—corrupting world-model rollouts, causing erratic real-world braking/steering, leaking host RAM, or silently desynchronizing distributed replicas while unit tests and aggregate training losses still look healthy. **comma.ai** documents 11 real ML bugs encountered while scaling `openpilot`'s ConvNeXt vision encoders, mixed-precision DiT world models, and distributed RL training clusters across three recurring root-cause classes: **numerical precision**, **memory leaks/reuse**, and **distributed training / runtime capture**.

## System / Engineering Pattern
- **Numerical Precision & Normalization Defenses**:
  - *World-Model Plan Head in FP32 (`bf16_fp8_nvfp4`)*: Running the DiT plan output head in `BF16` quantized highway speeds (`~30 m/s`) into `0.125 m/s` staircases, which finite-difference acceleration (`a_desired = 2*(v_target - v_now)/dt - a_now`) severely magnified. Fix: promote `plan_head` and its input features to `FP32` *before* the linear layer (casting afterward only adds decimals to the staircase).
  - *ConvNeXt `FP16` Residual Overflow*: Pretrained residual multipliers (`gamma ~ 54` at `stages[2].blocks[29]`) pushed rare fine-tuned activations past `FP16`'s `65,504` ceiling (`inf`) despite passing export checks. Fix: divide stage 2's residual stream (weights, biases, `gamma`) by 4 and scale `LayerNorm.eps` by `/16`.
  - *`AllNorm` for Rare Multi-Task Channels*: Standard `BatchNorm` running variance collapses on channels specialized for rare events (e.g., hard braking), exploding at inference when the event recurs. `AllNorm` (`BatchNorm1d(1)` pooling batch, channels, and spatial dims) kept conv-folding on edge SoCs until `chestnut` enabled `LayerNorm`.
  - *NaN Masking Before `argmax`*: `torch.nan` desire targets passed to `.argmax(-1)` silently became class `0` ("no desire") with normal cross-entropy (`2.0794`). Fix: mask NaNs to zero and zero-out invalid per-sample losses explicitly.
- **Distributed Training & Optimizer Correctness (`DDP` / `FSDP2` / `NCCL`)**:
  - *`torch.compile` + DDP Redundant Bias Drift*: Compiler-merged bias `.grad` buffers caused `clip_grad_norm_`'s foreach CUDA blocks to double-clip entries asynchronously across ranks (rank 0 clipped 8,192 once; rank 1 clipped 384 twice -> `0.0056` weight drift in 50 steps that DDP never repairs). Fix: remove redundant biases (later avoided in PyTorch 2.13.0).
  - *DDP Identical Seeds*: `torchtitan` kept identical replicate seeds post-init, duplicating dropout masks and diffusion noise across ranks on standard tensors. Fix: reseed `seed + dp_rank` after weight initialization.
  - *Silent `dist.barrier(timeout=1h)` No-Op on NCCL*: `ProcessGroupNCCL::barrier` forwarded only `asyncOp` to `allreduce_impl`, silently falling back to the 10-minute group timeout during slow RL rollout waits. Fix: create a dedicated `Gloo` group with a 1-hour timeout.
  - *FSDP2 `meta` + `to_empty()` Garbage Weights*: Forgetting custom post-allocation init left uninitialized memory garbage in parameters.
- **Memory Management & Runtime Capture**:
  - *PyTorch 2.10-2.12.1 AdamW Foreach + DTensor CPU Leak*: C++ `DTensor_OpSchema_recompute_comparison_key_impl` called `.release()` inside `PyTuple_Pack`, leaking CPU RAM every optimizer step (fixed in PyTorch 2.13.0).
  - *Shared-Memory Loader Aliasing*: `Gigashuffle`'s reusable CPU buffers overwrote accumulated microbatches before GPU transfer; fixed by `.clone()`ing each microbatch.
  - *CUDA Allocator Warmup Order & CUDA Graphs*: Warming up Triton dynamic batching in ascending order (`[3, 4]` -> `28 MiB`) doubled reserved VRAM vs descending (`[4, 3, 4]` -> `16 MiB`); capturing eager `Adam` in a CUDA graph froze CPU-side `step` bias corrections (`1 - beta^step`) until `capturable=True` or moving the optimizer outside the graph.

## Trade-offs & Gotchas
- **Loss Curves Hide Catastrophic Bugs**: NaN-to-class-0 labels, DDP rank bias drift, frozen Adam bias corrections, and rare-activation `FP16` overflows all passed standard CI checks and only surfaced through output visualization, per-rank state inspection, or field telemetry.
- **Edge Quantization & Compiler Stacks Multiply Failure Surface**: Combining `NVFP4`/`FP8`/`BF16`/`FP16` mixed precision with `torch.compile`, `FSDP2` DTensors, and CUDA graphs unlocks massive throughput but requires explicit precision boundaries on control outputs and paranoid invariant checks on rank parity and memory ownership.

## Graph Links
- Organization: [[comma-ai]]
- Techniques: [[world-model-pretraining]], [[closed-loop-rl-post-training]]
- Practices: [[closed-loop-eval-harness]]
- Addresses: [[inference-latency-bottleneck]], [[long-tail-data-scarcity]]
- Related: [[comma-openpilot-world-model-rl]], [[comma-world-model-driving]]
