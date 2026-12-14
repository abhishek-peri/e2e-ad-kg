---
id: paper/agentic-teacher
type: paper
title: "Agentic-Teacher: An Agentic Data Engine for Failure-Driven VLA Post-Training"
date: "2026-11-12"
venue: "arXiv 2026"
arxiv_id: "2611.17394"
url: "https://arxiv.org/abs/2611.17394"
authors: "Gongyue Teng, Yuqing Xie, Yixian Zhang, Feng Gao, Shu'ang Yu, Wenhao Tang, Jiaji Rao, Sukai Wang, Guanghui Ren, Ya Zhang, Maoqing Yao, Yu Wang, Chao Yu, Xinlei Chen"
stage: [post-training]
paradigm: [vla, imitation-learning]
read_status: deep-read
tags: [arxiv-2026, agentic-data-engine, failure-driven-post-training, code-policy-repair, flow-matching-filtering, vla-post-training]
summary: "Replaces human interactive teleoperation with VLM agents that localize VLA failure intervention states, synthesize closed-loop code-policy repairs, and curate corrective data via noise injection, idle-frame removal, and flow-matching loss filtering."
edges:
  uses_technique: [technique/agentic-self-improvement-harness, technique/real-synthetic-data-mixing]
  addresses_failure_mode: [failure_mode/causal-confusion, failure_mode/long-tail-data-scarcity]
  implements_practice: [practice/agentic-closed-loop-flywheel, practice/shadow-mode-data-engine]
---

## Core Idea
Interactive VLA post-training (DAgger / HG-DAgger) relies on expensive human teleoperation to correct deployment failures, while RFT and sparse-reward RL stall when base VLA success is near zero. **Agentic-Teacher** introduces a failure-driven agentic data engine that replaces human experts with a VLM agent (evaluated on robotic manipulation with $\pi_0$, offering a directly transferable blueprint for driving VLA post-training). Given failed VLA rollouts, the agent traces each error back to a recoverable **intervention state**, clusters recurring failure modes, and iteratively synthesizes and validates closed-loop executable **code policies** using perception/control APIs and a growing skill library to complete the task from the failure point. Because raw deterministic code trajectories fail completely when used directly for VLA fine-tuning (0% SR), Agentic-Teacher introduces a three-step trajectory adaptation pipeline—temporally correlated action noise injection, idle-frame removal, and base-VLA flow-matching loss filtering—before SFT into a standalone VLA requiring zero agent or tool overhead at deployment.

## Pre / Mid / Post-Training Breakdown
- **Failure Diagnosis & Intervention Localization**: Rolls out the frozen pretrained VLA ($\pi_0$), compares failed multi-view videos and action traces against successful references or stage transitions, rewinds from the causal error frame to an earlier recoverable intervention state, and clusters failures into shared modes.
- **Iterative Code-Policy Repair & Skill Accumulation**: Retrieves primitives from an open skill library (CaP-X / ASPIRE), writes closed-loop Python policies calling perception/control APIs (e.g., SAM3, pyroki, Graspnet), debugs via execution feedback on representative states, and scales verified scripts across parallel workers—or runs from the initial state on 0%-success cold-start tasks.
- **Trajectory Curation & Standalone VLA SFT**: Broadens state coverage via temporally correlated arm-action noise while the closed-loop repair corrects perturbations, strips stationary command pauses while preserving gripper transitions, drops extreme distribution outliers scored by the frozen base VLA's flow-matching velocity error, truncates chunks at prefix-repair seams, and fine-tunes a standalone VLA.

## Engineering Takeaways & Limitations
- **Why Raw Code Trajectories Fail (0% to 95% Ablation)**: Fine-tuning $\pi_0$ directly on 120 successful raw code-policy rollouts yields **0.0% SR** due to narrow deterministic state coverage and pause artifacts. Adding action noise jumps SR to 81.0%, idle-frame removal raises it to 89.0%, and flow-matching loss filtering brings it to **95.0%**.
- **Strong Simulation & Real-World Gains**: Lifts $\pi_0$ average SR by +8.4 pp on LIBERO-10 (79.4% to 87.8%, vs. 81.4% RFT and 76.0% full code-policy replacement), +10.2 pp on MetaWorld-10 (80.4% to 90.6%), +30.0 pp on 0%-start RoboCasa kitchen tasks (where RFT stays at 0% and PPO finds 0 successes in 400 attempts vs. 139 for Agentic-Teacher), and to 90%–100% on three long-horizon real-world Franka tasks using only ~15 corrective rollouts per task.
- **Direct Lesson for E2E Driving Flywheels**: Demonstrates that an offline agentic teacher + distribution-aligned data curation can distill tool-assisted recoveries into a fast standalone VLA—avoiding test-time agent latency—though transferring to AV requires handling non-reversible physical scenes and multi-task negative transfer.
- **Limitations**: Bounded by available perception/motion APIs (struggling on contact-rich or deformable skills), relies on reversible state restoration (trivial in sim, hard after irreversible physical events), and exhibits mild multi-task negative transfer on some already-strong LIBERO tasks (e.g., `mug-microwave` -22 pp).

## Graph Links
- Techniques: [[agentic-self-improvement-harness]], [[real-synthetic-data-mixing]]
- Practices: [[agentic-closed-loop-flywheel]], [[shadow-mode-data-engine]]
- Failure modes: [[causal-confusion]], [[long-tail-data-scarcity]]
