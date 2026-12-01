# E2E Autonomous Driving Knowledge Graph (`e2e-ad-kg`)

This directory is a Git-backed, agent-native knowledge graph for **End-to-End Autonomous Driving** covering **Pre-training**, **Mid-training**, **Post-training** research papers and **Engineering Blogs / Production Practices**.

## Quick Orientation for Agents
1. Read `built/INDEX.md` first for a 1-shot overview of all nodes, stages, and hubs.
2. Use `python3 scripts/kg.py <command>` for structured queries, lineage tracing, gap analysis, validation, and compilation.
3. Follow `schema/ontology.json` strictly when creating or editing nodes under `nodes/`.
4. Always run `python3 scripts/kg.py validate && python3 scripts/kg.py build` after any edit.
