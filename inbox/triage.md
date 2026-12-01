# Triage Queue — E2E Autonomous Driving KG

> New candidate papers and engineering blog posts harvested from arXiv, Semantic Scholar, and curated AV engineering feeds land here.
>
> **How to process with your agent:**
> 1. Run `python3 e2e-ad-kg/scripts/harvest.py --days 14` (or set up a weekly recurring job via `/schedule`).
> 2. Tell your agent: *"Review `inbox/triage.md` and ingest the top post-training RL papers and engineering blogs into the KG."*
> 3. After ingestion, check off `[x]` or remove processed items.

## Seed Ideas to Consider Next
- [ ] **DriveVLM / DriveVLM-Dual** — Dual-system slow VLM + fast planning pipeline (`mid-training` / `dual-system`)
- [ ] **Para-Drive / SparseDrive** — Parallelized / sparse-centric E2E driving architectures (`mid-training`)
- [ ] **AlphaDrive / AutoVLA / CarPlanner** — GRPO / RL post-training for VLA and E2E trajectory planners (`post-training`)
- [ ] **NeuroNCAP / ReSim** — Closed-loop photorealistic neural rendering evaluators (`eval-harness`)
