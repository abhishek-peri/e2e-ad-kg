"""Unit tests for e2e-ad-kg parser, validator, compiler, and harvester helpers."""

from __future__ import annotations

import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import harvest  # noqa: E402
import kg  # noqa: E402
import kg_lib  # noqa: E402


class TestYamlAndGraph(unittest.TestCase):
    def test_yaml_utf8_and_nested_edges(self) -> None:
        sample = '''
id: paper/demo
type: paper
title: "Demo: 10–20 Hz End-to-End Planner"
stage: [mid-training, post-training]
edges:
  builds_on: [paper/a]
  evaluated_on:
    - target: benchmark/navsim
      metrics: { PDMS: 88.1, FPS: 45 }
'''
        parsed = kg_lib.parse_yaml(sample)
        self.assertEqual(parsed["title"], "Demo: 10–20 Hz End-to-End Planner")
        self.assertEqual(parsed["stage"], ["mid-training", "post-training"])
        edges = kg_lib.normalize_edges(parsed)
        self.assertEqual(len(edges), 2)
        self.assertEqual(edges[1][0], "evaluated_on")
        self.assertEqual(edges[1][1], "benchmark/navsim")
        self.assertEqual(edges[1][2]["metrics"]["PDMS"], 88.1)

    def test_graph_validates_strictly(self) -> None:
        errors, warnings = kg.validate_graph(ROOT, strict=True)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_graph_builds_and_fts_works(self) -> None:
        stats = kg.build_graph(ROOT)
        self.assertGreaterEqual(stats["total_nodes"], 35)
        self.assertGreaterEqual(stats["total_edges"], 80)
        db = sqlite3.connect(ROOT / "built" / "graph.db")
        row = db.execute(
            "SELECT summary FROM nodes WHERE id = 'failure_mode/inference-latency-bottleneck'"
        ).fetchone()
        db.close()
        self.assertIsNotNone(row)
        self.assertIn("10–20 Hz", row[0])

    def test_harvest_stage_inference(self) -> None:
        self.assertEqual(harvest._infer_stage_hint("GRPO for Closed-Loop Driving", ""), "post-training")
        self.assertEqual(harvest._infer_stage_hint("4D World Model Pre-Training", ""), "pre-training")
        self.assertEqual(harvest._infer_stage_hint("VLA with Chain-of-Thought", ""), "mid-training")


if __name__ == "__main__":
    unittest.main()
