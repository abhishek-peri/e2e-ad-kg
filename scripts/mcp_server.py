#!/usr/bin/env python3
"""Pure-Python Model Context Protocol (MCP) server for e2e-ad-kg.

Exposes the End-to-End Autonomous Driving Knowledge Graph (papers, engineering blogs,
techniques, practices, failure modes, benchmarks, lineage, and 6-slide visual briefs)
as native MCP tools and resources over stdio JSON-RPC 2.0.

Zero external dependencies (Python 3.11+ stdlib only).
Supports both newline-delimited JSON-RPC (MCP 2024-11-05 / 2025-03-26) and
Content-Length framed messages.

Usage:
  python3 /path/to/e2e-ad-kg/scripts/mcp_server.py
"""

from __future__ import annotations

import collections
import json
import os
import sqlite3
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import kg  # noqa: E402
from kg_lib import kg_root, load_ontology  # noqa: E402

SERVER_NAME = "e2e-ad-kg"
SERVER_VERSION = "1.0.0"
DEFAULT_PROTOCOL_VERSION = "2024-11-05"
SUPPORTED_PROTOCOL_VERSIONS = {"2024-11-05", "2025-03-26", "2025-06-18"}


def _root() -> Path:
    env_root = os.environ.get("E2E_AD_KG_ROOT", "").strip()
    if env_root:
        return Path(env_root).expanduser().resolve()
    return kg_root()


def _ensure_db(root: Path) -> sqlite3.Connection:
    db_path = root / "built" / "graph.db"
    if not db_path.exists():
        kg.build_graph(root)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def _node_summary_dict(row: sqlite3.Row, root: Path) -> dict[str, Any]:
    nid = row["id"]
    slug = nid.split("/")[-1]
    has_deck = (root / "decks" / f"{slug}.json").exists()
    return {
        "id": nid,
        "type": row["type"],
        "title": row["title"],
        "date": row["date"] or "",
        "venue": row["venue"] or "",
        "arxiv_id": row["arxiv_id"] or "",
        "url": row["url"] or "",
        "code_url": row["code_url"] or "",
        "stage": json.loads(row["stages_json"] or "[]"),
        "paradigm": json.loads(row["paradigms_json"] or "[]"),
        "eng_area": json.loads(row["eng_areas_json"] or "[]"),
        "tags": json.loads(row["tags_json"] or "[]"),
        "summary": row["summary"] or "",
        "has_6slide_deck": has_deck,
        "path": row["path"] or "",
    }


# ---------------------------------------------------------------------------
# Tool Implementations
# ---------------------------------------------------------------------------


def tool_kg_overview(root: Path, _args: dict[str, Any]) -> dict[str, Any]:
    conn = _ensure_db(root)
    try:
        total_nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        total_edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        by_type = {
            r["type"]: r["c"]
            for r in conn.execute("SELECT type, COUNT(*) AS c FROM nodes GROUP BY type ORDER BY c DESC")
        }
        stage_counts: dict[str, int] = collections.Counter()
        for r in conn.execute("SELECT stages_json FROM nodes WHERE type IN ('paper', 'blog')"):
            for st in json.loads(r["stages_json"] or "[]"):
                stage_counts[st] += 1

        top_hubs = [
            {"id": r["id"], "type": r["type"], "title": r["title"], "degree": r["deg"]}
            for r in conn.execute(
                """
                SELECT n.id, n.type, n.title,
                       (SELECT COUNT(*) FROM edges e WHERE e.source = n.id OR e.target = n.id) AS deg
                FROM nodes n
                ORDER BY deg DESC, n.id ASC
                LIMIT 12
                """
            )
        ]

        canonical: dict[str, list[dict[str, str]]] = {}
        for ntype in ("technique", "practice", "benchmark", "failure_mode", "org"):
            canonical[ntype] = [
                {"id": r["id"], "title": r["title"]}
                for r in conn.execute("SELECT id, title FROM nodes WHERE type = ? ORDER BY id", (ntype,))
            ]

        deck_count = len(list((root / "decks").glob("*.json"))) if (root / "decks").exists() else 0
        return {
            "total_nodes": total_nodes,
            "total_edges": total_edges,
            "total_6slide_decks": deck_count,
            "counts_by_type": by_type,
            "papers_and_blogs_by_stage": dict(stage_counts),
            "top_hubs": top_hubs,
            "canonical_entities": canonical,
        }
    finally:
        conn.close()


def tool_kg_search(root: Path, args: dict[str, Any]) -> dict[str, Any]:
    query = str(args.get("query") or "").strip()
    if not query:
        raise ValueError("Missing required argument: 'query'")
    limit = max(1, min(50, int(args.get("limit", 15))))
    conn = _ensure_db(root)
    try:
        # Build safe FTS5 query (escape punctuation by quoting tokens)
        tokens = [t.replace('"', "") for t in query.split() if t.strip()]
        fts_q = " ".join(f'"{t}"' for t in tokens) if tokens else '""'
        rows = conn.execute(
            """
            SELECT n.*
            FROM nodes_fts f
            JOIN nodes n ON n.id = f.id
            WHERE nodes_fts MATCH ?
            ORDER BY bm25(nodes_fts)
            LIMIT ?
            """,
            (fts_q, limit),
        ).fetchall()
        if not rows:
            like = f"%{query}%"
            rows = conn.execute(
                """
                SELECT * FROM nodes
                WHERE title LIKE ? OR summary LIKE ? OR tags_json LIKE ? OR body LIKE ? OR venue LIKE ?
                ORDER BY date DESC, id ASC
                LIMIT ?
                """,
                (like, like, like, like, like, limit),
            ).fetchall()
        return {
            "query": query,
            "count": len(rows),
            "results": [_node_summary_dict(r, root) for r in rows],
        }
    finally:
        conn.close()


def tool_kg_query(root: Path, args: dict[str, Any]) -> dict[str, Any]:
    node_type = str(args.get("node_type") or "").strip()
    stage = str(args.get("stage") or "").strip().lower()
    paradigm = str(args.get("paradigm") or "").strip().lower()
    eng_area = str(args.get("eng_area") or "").strip().lower()
    venue = str(args.get("venue") or "").strip().lower()
    tag = str(args.get("tag") or "").strip().lower()
    year = str(args.get("year") or "").strip()
    org = str(args.get("org") or "").strip().lower()
    limit = max(1, min(100, int(args.get("limit", 30))))

    conn = _ensure_db(root)
    try:
        org_node_ids: set[str] | None = None
        if org:
            org_id = org if org.startswith("org/") else f"org/{org}"
            org_node_ids = {
                r["source"]
                for r in conn.execute(
                    "SELECT source FROM edges WHERE edge_type = 'authored_by_org' AND lower(target) = ?",
                    (org_id,),
                )
            }

        sql = "SELECT * FROM nodes"
        params: list[Any] = []
        if node_type:
            sql += " WHERE type = ?"
            params.append(node_type)
        sql += " ORDER BY date DESC, id ASC"

        matched: list[dict[str, Any]] = []
        for r in conn.execute(sql, params):
            if org_node_ids is not None and r["id"] not in org_node_ids:
                continue
            item = _node_summary_dict(r, root)
            if stage and stage not in [s.lower() for s in item["stage"]]:
                continue
            if paradigm and paradigm not in [p.lower() for p in item["paradigm"]]:
                continue
            if eng_area and eng_area not in [e.lower() for e in item["eng_area"]]:
                continue
            if venue and venue not in item["venue"].lower():
                continue
            if tag and tag not in [t.lower() for t in item["tags"]]:
                continue
            if year:
                blob = f"{item['date']} {item['venue']} {' '.join(item['tags'])}"
                if year not in blob:
                    continue
            matched.append(item)
            if len(matched) >= limit:
                break

        return {"count": len(matched), "results": matched}
    finally:
        conn.close()


def _resolve_node_row(conn: sqlite3.Connection, node_id: str) -> sqlite3.Row:
    nid = str(node_id or "").strip()
    if not nid or ".." in nid or nid.startswith("/"):
        raise ValueError(f"Invalid node_id: {node_id!r}")
    row = conn.execute("SELECT * FROM nodes WHERE id = ?", (nid,)).fetchone()
    if row is None and "/" not in nid:
        row = conn.execute("SELECT * FROM nodes WHERE id LIKE ?", (f"%/{nid}",)).fetchone()
    if row is None:
        raise ValueError(f"Node not found: {node_id!r}")
    return row


def tool_kg_get_node(root: Path, args: dict[str, Any]) -> dict[str, Any]:
    node_id = str(args.get("node_id") or "").strip()
    include_md = bool(args.get("include_markdown", True))
    conn = _ensure_db(root)
    try:
        row = _resolve_node_row(conn, node_id)
        nid = row["id"]
        out = _node_summary_dict(row, root)

        outgoing = [
            {
                "edge_type": r["edge_type"],
                "target": r["target"],
                "target_title": r["title"],
                "payload": json.loads(r["payload_json"] or "{}"),
            }
            for r in conn.execute(
                """
                SELECT e.edge_type, e.target, e.payload_json, n.title
                FROM edges e LEFT JOIN nodes n ON n.id = e.target
                WHERE e.source = ?
                ORDER BY e.edge_type, e.target
                """,
                (nid,),
            )
        ]
        incoming = [
            {
                "edge_type": r["edge_type"],
                "source": r["source"],
                "source_title": r["title"],
                "payload": json.loads(r["payload_json"] or "{}"),
            }
            for r in conn.execute(
                """
                SELECT e.edge_type, e.source, e.payload_json, n.title
                FROM edges e LEFT JOIN nodes n ON n.id = e.source
                WHERE e.target = ?
                ORDER BY e.edge_type, e.source
                """,
                (nid,),
            )
        ]
        out["outgoing_edges"] = outgoing
        out["incoming_edges"] = incoming
        if include_md:
            out["notes_markdown"] = row["body"] or ""
        return out
    finally:
        conn.close()


def tool_kg_get_deck(root: Path, args: dict[str, Any]) -> dict[str, Any]:
    node_id = str(args.get("node_id") or "").strip()
    conn = _ensure_db(root)
    try:
        row = _resolve_node_row(conn, node_id)
        nid = row["id"]
    finally:
        conn.close()

    slug = nid.split("/")[-1]
    deck_path = (root / "decks" / f"{slug}.json").resolve()
    decks_dir = (root / "decks").resolve()
    if decks_dir not in deck_path.parents or not deck_path.exists():
        raise ValueError(f"No 6-slide visual brief found for {nid!r}")
    return json.loads(deck_path.read_text(encoding="utf-8"))


def tool_kg_neighbors(root: Path, args: dict[str, Any]) -> dict[str, Any]:
    node_id = str(args.get("node_id") or "").strip()
    hops = max(1, min(3, int(args.get("hops", 1))))
    edge_filter = str(args.get("edge_type") or "").strip()

    conn = _ensure_db(root)
    try:
        start_row = _resolve_node_row(conn, node_id)
        start_id = start_row["id"]
        visited: dict[str, int] = {start_id: 0}
        frontier = [start_id]
        collected_edges: list[dict[str, Any]] = []
        seen_edges: set[tuple[str, str, str]] = set()

        for depth in range(1, hops + 1):
            next_frontier: list[str] = []
            for cur in frontier:
                q = "SELECT source, target, edge_type FROM edges WHERE source = ? OR target = ?"
                rows = conn.execute(q, (cur, cur)).fetchall()
                for r in rows:
                    if edge_filter and r["edge_type"] != edge_filter:
                        continue
                    ek = (r["source"], r["edge_type"], r["target"])
                    if ek not in seen_edges:
                        seen_edges.add(ek)
                        collected_edges.append({"source": r["source"], "edge_type": r["edge_type"], "target": r["target"]})
                    other = r["target"] if r["source"] == cur else r["source"]
                    if other not in visited:
                        visited[other] = depth
                        next_frontier.append(other)
            frontier = next_frontier

        neighbors = []
        for nid, dist in sorted(visited.items(), key=lambda kv: (kv[1], kv[0])):
            if nid == start_id:
                continue
            nrow = conn.execute("SELECT * FROM nodes WHERE id = ?", (nid,)).fetchone()
            if nrow:
                d = _node_summary_dict(nrow, root)
                d["hops"] = dist
                neighbors.append(d)

        return {
            "root": start_id,
            "hops": hops,
            "neighbor_count": len(neighbors),
            "neighbors": neighbors,
            "edges": collected_edges,
        }
    finally:
        conn.close()


def tool_kg_lineage(root: Path, args: dict[str, Any]) -> dict[str, Any]:
    node_id = str(args.get("node_id") or "").strip()
    depth = max(1, min(6, int(args.get("depth", 4))))
    lineage_types = ("builds_on", "distills_from")

    conn = _ensure_db(root)
    try:
        start_row = _resolve_node_row(conn, node_id)
        start_id = start_row["id"]
        titles = {r["id"]: r["title"] for r in conn.execute("SELECT id, title FROM nodes")}

        def walk(direction: str) -> list[dict[str, Any]]:
            seen = {start_id}
            queue: collections.deque[tuple[str, int]] = collections.deque([(start_id, 0)])
            out: list[dict[str, Any]] = []
            while queue:
                cur, d = queue.popleft()
                if d >= depth:
                    continue
                if direction == "ancestors":
                    rows = conn.execute(
                        "SELECT target AS nxt, edge_type FROM edges WHERE source = ? AND edge_type IN ('builds_on', 'distills_from')",
                        (cur,),
                    ).fetchall()
                else:
                    rows = conn.execute(
                        "SELECT source AS nxt, edge_type FROM edges WHERE target = ? AND edge_type IN ('builds_on', 'distills_from')",
                        (cur,),
                    ).fetchall()
                for r in rows:
                    nxt = r["nxt"]
                    out.append({
                        "depth": d + 1,
                        "from": cur,
                        "edge_type": r["edge_type"],
                        "to": nxt,
                        "title": titles.get(nxt, nxt),
                    })
                    if nxt not in seen:
                        seen.add(nxt)
                        queue.append((nxt, d + 1))
            return out

        return {
            "node_id": start_id,
            "title": titles.get(start_id, start_id),
            "edge_types": list(lineage_types),
            "ancestors": walk("ancestors"),
            "descendants": walk("descendants"),
        }
    finally:
        conn.close()


def tool_kg_shortest_path(root: Path, args: dict[str, Any]) -> dict[str, Any]:
    src_arg = str(args.get("source_id") or "").strip()
    dst_arg = str(args.get("target_id") or "").strip()
    conn = _ensure_db(root)
    try:
        src = _resolve_node_row(conn, src_arg)["id"]
        dst = _resolve_node_row(conn, dst_arg)["id"]
        if src == dst:
            return {"source": src, "target": dst, "hops": 0, "steps": []}

        adj: dict[str, list[tuple[str, str, str]]] = collections.defaultdict(list)
        for r in conn.execute("SELECT source, target, edge_type FROM edges"):
            adj[r["source"]].append((r["target"], r["edge_type"], "->"))
            adj[r["target"]].append((r["source"], r["edge_type"], "<-"))

        queue: collections.deque[str] = collections.deque([src])
        parent: dict[str, tuple[str, str, str] | None] = {src: None}
        while queue:
            cur = queue.popleft()
            if cur == dst:
                break
            for nxt, etype, direction in adj.get(cur, []):
                if nxt not in parent:
                    parent[nxt] = (cur, etype, direction)
                    queue.append(nxt)

        if dst not in parent:
            return {"source": src, "target": dst, "connected": False, "steps": []}

        titles = {r["id"]: r["title"] for r in conn.execute("SELECT id, title FROM nodes")}
        steps: list[dict[str, str]] = []
        cur = dst
        while parent[cur] is not None:
            prev, etype, direction = parent[cur]  # type: ignore[misc]
            steps.append({
                "from": prev,
                "from_title": titles.get(prev, prev),
                "direction": direction,
                "edge_type": etype,
                "to": cur,
                "to_title": titles.get(cur, cur),
            })
            cur = prev
        steps.reverse()
        return {"source": src, "target": dst, "connected": True, "hops": len(steps), "steps": steps}
    finally:
        conn.close()


def tool_kg_benchmark(root: Path, args: dict[str, Any]) -> dict[str, Any]:
    bid_arg = str(args.get("benchmark_id") or "").strip()
    if not bid_arg:
        raise ValueError("Missing required argument: 'benchmark_id'")
    if "/" not in bid_arg:
        bid_arg = f"benchmark/{bid_arg}"
    conn = _ensure_db(root)
    try:
        brow = _resolve_node_row(conn, bid_arg)
        bid = brow["id"]
        entries = []
        for r in conn.execute(
            """
            SELECT n.id, n.title, n.date, n.venue, n.url, e.payload_json
            FROM edges e JOIN nodes n ON n.id = e.source
            WHERE e.edge_type = 'evaluated_on' AND e.target = ?
            ORDER BY n.date DESC, n.id ASC
            """,
            (bid,),
        ):
            payload = json.loads(r["payload_json"] or "{}")
            entries.append({
                "node_id": r["id"],
                "title": r["title"],
                "date": r["date"] or "",
                "venue": r["venue"] or "",
                "url": r["url"] or "",
                "metrics": payload.get("metrics", payload),
            })
        return {
            "benchmark_id": bid,
            "title": brow["title"],
            "summary": brow["summary"] or "",
            "evaluated_count": len(entries),
            "entries": entries,
        }
    finally:
        conn.close()


def tool_kg_gaps(root: Path, _args: dict[str, Any]) -> dict[str, Any]:
    conn = _ensure_db(root)
    try:
        fm_cov = [
            {"id": r["id"], "title": r["title"], "addressed_by_count": r["c"]}
            for r in conn.execute(
                """
                SELECT n.id, n.title,
                       (SELECT COUNT(*) FROM edges e WHERE e.target = n.id AND e.edge_type = 'addresses_failure_mode') AS c
                FROM nodes n WHERE n.type = 'failure_mode'
                ORDER BY c ASC, n.id ASC
                """
            )
        ]
        missing_decks = []
        for r in conn.execute("SELECT id, title FROM nodes WHERE type IN ('paper', 'blog') ORDER BY id"):
            slug = r["id"].split("/")[-1]
            if not (root / "decks" / f"{slug}.json").exists():
                missing_decks.append({"id": r["id"], "title": r["title"]})

        stage_counts: dict[str, int] = collections.Counter()
        for r in conn.execute("SELECT stages_json FROM nodes WHERE type IN ('paper', 'blog')"):
            for st in json.loads(r["stages_json"] or "[]"):
                stage_counts[st] += 1

        return {
            "failure_mode_coverage": fm_cov,
            "stage_distribution": dict(stage_counts),
            "nodes_missing_6slide_deck": missing_decks,
        }
    finally:
        conn.close()


def tool_kg_validate_and_rebuild(root: Path, _args: dict[str, Any]) -> dict[str, Any]:
    errors, warnings = kg.validate_graph(root, strict=True)
    if errors:
        return {"ok": False, "errors": errors, "warnings": warnings}
    stats = kg.build_graph(root)
    return {
        "ok": True,
        "errors": [],
        "warnings": warnings,
        "total_nodes": stats["total_nodes"],
        "total_edges": stats["total_edges"],
    }


# ---------------------------------------------------------------------------
# Tool Registry (JSON Schemas)
# ---------------------------------------------------------------------------

TOOLS: list[dict[str, Any]] = [
    {
        "name": "kg_overview",
        "description": "Get an orientation overview of the End-to-End Autonomous Driving Knowledge Graph: total papers/blogs/decks, breakdown by pre/mid/post-training stage, top hubs, and canonical entity IDs.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "kg_search",
        "description": "Full-text SQLite FTS5 search across all E2E autonomous driving papers, engineering blogs, techniques, practices, failure modes, and benchmarks.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search keywords (e.g. 'self-play', 'world model', 'GRPO', 'ROSE-Drive', 'optimistic bias')."},
                "limit": {"type": "integer", "description": "Maximum results to return (1-50, default 15).", "default": 15},
            },
            "required": ["query"],
        },
    },
    {
        "name": "kg_query",
        "description": "Structured multi-facet filter over the E2E autonomous driving KG by node type, training stage, paradigm, engineering area, venue, tag, year, or organization.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "node_type": {"type": "string", "enum": ["paper", "blog", "technique", "practice", "benchmark", "failure_mode", "org"]},
                "stage": {"type": "string", "enum": ["pre-training", "mid-training", "post-training", "full-stack", "cross-cutting"]},
                "paradigm": {"type": "string", "enum": ["modular-e2e", "vla", "world-model", "diffusion-policy", "rl-e2e", "occupancy-e2e", "dual-system", "imitation-learning"]},
                "eng_area": {"type": "string", "enum": ["data-engine", "simulation", "training-infra", "eval-harness", "distillation-deployment", "safety-guardrails", "labeling-curation", "architecture"]},
                "venue": {"type": "string", "description": "Substring match on venue (e.g. 'NeurIPS 2026', 'CoRL 2026', 'CVPR')."},
                "tag": {"type": "string", "description": "Exact tag match (e.g. 'neurips-2026', 'self-play', 'agentic-harness')."},
                "year": {"type": "string", "description": "Year filter (e.g. '2026', '2025')."},
                "org": {"type": "string", "description": "Organization ID or slug (e.g. 'kesai', 'nvidia', 'waymo', 'comma-ai', 'waabi')."},
                "limit": {"type": "integer", "default": 30},
            },
        },
    },
    {
        "name": "kg_get_node",
        "description": "Fetch full metadata, typed incoming/outgoing graph edges, benchmark metrics, and Markdown research notes for a specific node ID or slug.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "node_id": {"type": "string", "description": "Canonical node ID (e.g. 'paper/rose-drive', 'technique/agentic-self-improvement-harness') or slug (e.g. 'rose-drive')."},
                "include_markdown": {"type": "boolean", "default": True},
            },
            "required": ["node_id"],
        },
    },
    {
        "name": "kg_get_deck",
        "description": "Retrieve the structured 6-Slide Visual Brief (Guiding Question, Motivation, Method Overview + Equation, Training Stages & Losses, Experimental Table & Insights, Strengths/Limitations & Verdict) for any paper or engineering blog.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "node_id": {"type": "string", "description": "Paper or blog ID/slug (e.g. 'paper/diffusiondrive', 'rose-drive', 'blog/kesai-opengigaflow')."},
            },
            "required": ["node_id"],
        },
    },
    {
        "name": "kg_neighbors",
        "description": "Explore the 1-to-3-hop neighborhood around any paper, technique, failure mode, practice, benchmark, or organization.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "node_id": {"type": "string"},
                "hops": {"type": "integer", "default": 1, "description": "Number of graph hops (1-3)."},
                "edge_type": {"type": "string", "description": "Optional edge type filter (e.g. 'uses_technique', 'addresses_failure_mode', 'builds_on')."},
            },
            "required": ["node_id"],
        },
    },
    {
        "name": "kg_lineage",
        "description": "Trace architectural ancestry (builds_on / distills_from) and downstream descendants of an E2E autonomous driving paper.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "node_id": {"type": "string"},
                "depth": {"type": "integer", "default": 4},
            },
            "required": ["node_id"],
        },
    },
    {
        "name": "kg_shortest_path",
        "description": "Find the shortest semantic path connecting any two nodes in the E2E autonomous driving knowledge graph.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "source_id": {"type": "string"},
                "target_id": {"type": "string"},
            },
            "required": ["source_id", "target_id"],
        },
    },
    {
        "name": "kg_benchmark",
        "description": "List all papers evaluated on a driving benchmark (e.g. 'navsim', 'bench2drive', 'nuscenes', 'wod-e2e') with recorded quantitative metrics.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "benchmark_id": {"type": "string", "description": "Benchmark ID or slug ('navsim', 'bench2drive', 'nuscenes', 'wod-e2e')."},
            },
            "required": ["benchmark_id"],
        },
    },
    {
        "name": "kg_gaps",
        "description": "Analyze research gaps and blind spots in the knowledge graph: failure modes with lowest coverage, stage distribution, and nodes missing 6-slide briefs.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "kg_validate_and_rebuild",
        "description": "Run strict schema, edge, deck, and security validation on the local KG and rebuild built/graph.db, graph.json, INDEX.md, and graph.html.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
]

TOOL_HANDLERS = {
    "kg_overview": tool_kg_overview,
    "kg_search": tool_kg_search,
    "kg_query": tool_kg_query,
    "kg_get_node": tool_kg_get_node,
    "kg_get_deck": tool_kg_get_deck,
    "kg_neighbors": tool_kg_neighbors,
    "kg_lineage": tool_kg_lineage,
    "kg_shortest_path": tool_kg_shortest_path,
    "kg_benchmark": tool_kg_benchmark,
    "kg_gaps": tool_kg_gaps,
    "kg_validate_and_rebuild": tool_kg_validate_and_rebuild,
}

RESOURCES = [
    {
        "uri": "kg://index",
        "name": "E2E AD Knowledge Graph Index",
        "description": "Compact orientation map of all papers, blogs, techniques, practices, benchmarks, and failure modes.",
        "mimeType": "text/markdown",
    },
    {
        "uri": "kg://ontology",
        "name": "Knowledge Graph Ontology",
        "description": "Strict schema of node types, training stages, paradigms, engineering areas, and typed edges.",
        "mimeType": "application/json",
    },
    {
        "uri": "kg://deck-schema",
        "name": "6-Slide Visual Brief Schema",
        "description": "Strict schema for 6-slide reading-group visual briefs.",
        "mimeType": "application/json",
    },
]


def _read_resource(root: Path, uri: str) -> dict[str, Any]:
    if uri == "kg://index":
        p = root / "built" / "INDEX.md"
        if not p.exists():
            kg.build_graph(root)
        return {"uri": uri, "mimeType": "text/markdown", "text": p.read_text(encoding="utf-8")}
    if uri == "kg://ontology":
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(load_ontology(root), indent=2)}
    if uri == "kg://deck-schema":
        p = root / "schema" / "deck_schema.json"
        return {"uri": uri, "mimeType": "application/json", "text": p.read_text(encoding="utf-8")}
    raise ValueError(f"Unknown resource URI: {uri!r}")


# ---------------------------------------------------------------------------
# JSON-RPC 2.0 Stdio Transport (Newline + Content-Length Compatible)
# ---------------------------------------------------------------------------


def _read_message(stream: Any) -> tuple[dict[str, Any] | None, str]:
    """Read one JSON-RPC message. Returns (msg, mode) where mode is 'jsonl' or 'lsp'."""
    while True:
        line = stream.readline()
        if not line:
            return None, "jsonl"
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(b"{"):
            return json.loads(stripped.decode("utf-8")), "jsonl"
        # Content-Length header framing
        headers: dict[str, str] = {}
        cur = line.decode("ascii", errors="replace").strip()
        while cur:
            if ":" in cur:
                k, v = cur.split(":", 1)
                headers[k.strip().lower()] = v.strip()
            nxt = stream.readline()
            if not nxt:
                return None, "lsp"
            cur = nxt.decode("ascii", errors="replace").strip()
        length = int(headers.get("content-length", "0"))
        if length <= 0:
            continue
        body = stream.read(length)
        return json.loads(body.decode("utf-8")), "lsp"


def _write_message(stream: Any, payload: dict[str, Any], mode: str) -> None:
    encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if mode == "lsp":
        header = f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii")
        stream.write(header + encoded)
    else:
        stream.write(encoded + b"\n")
    stream.flush()


def handle_request(root: Path, msg: dict[str, Any]) -> dict[str, Any] | None:
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    # Notifications (no id) get no response
    if req_id is None and method in ("notifications/initialized", "notifications/cancelled"):
        return None

    try:
        if method == "initialize":
            client_proto = str(params.get("protocolVersion") or DEFAULT_PROTOCOL_VERSION)
            proto = client_proto if client_proto in SUPPORTED_PROTOCOL_VERSIONS else DEFAULT_PROTOCOL_VERSION
            result = {
                "protocolVersion": proto,
                "capabilities": {
                    "tools": {"listChanged": False},
                    "resources": {"subscribe": False, "listChanged": False},
                },
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                "instructions": (
                    "Use e2e-ad-kg tools to search, filter, inspect 6-slide briefs, trace paper lineage, "
                    "compare benchmarks, and analyze gaps in End-to-End Autonomous Driving research and engineering."
                ),
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            tname = str(params.get("name") or "")
            targs = params.get("arguments") or {}
            handler = TOOL_HANDLERS.get(tname)
            if handler is None:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {tname}"},
                }
            try:
                data = handler(root, targs)
                result = {
                    "content": [{"type": "text", "text": json.dumps(data, indent=2, ensure_ascii=False)}],
                    "isError": False,
                }
            except Exception as exc:
                result = {
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                    "isError": True,
                }
        elif method == "resources/list":
            result = {"resources": RESOURCES}
        elif method == "resources/read":
            uri = str(params.get("uri") or "")
            content = _read_resource(root, uri)
            result = {"contents": [content]}
        else:
            if req_id is None:
                return None
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            }
        return {"jsonrpc": "2.0", "id": req_id, "result": result}
    except Exception as exc:
        if req_id is None:
            return None
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32603, "message": str(exc)},
        }


def serve_stdio() -> None:
    root = _root()
    stdin = sys.stdin.buffer
    stdout = sys.stdout.buffer
    while True:
        try:
            msg, mode = _read_message(stdin)
        except Exception as exc:
            print(f"[e2e-ad-kg-mcp] parse error: {exc}", file=sys.stderr, flush=True)
            continue
        if msg is None:
            break
        resp = handle_request(root, msg)
        if resp is not None:
            _write_message(stdout, resp, mode)


if __name__ == "__main__":
    serve_stdio()
