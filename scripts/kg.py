#!/usr/bin/env python3
"""CLI for the End-to-End Autonomous Driving Knowledge Graph.

Subcommands:
  validate   Check all Markdown nodes against schema/ontology.json & edge integrity
  build      Compile Markdown nodes into built/graph.db (SQLite+FTS5), graph.json, INDEX.md
  stats      Show graph statistics and top hubs
  search     Full-text search across nodes
  query      Filter nodes by type, stage, paradigm, eng_area, org, status, or tag
  show       Display full details and incoming/outgoing edges for a node
  lineage    Trace builds_on / distills_from ancestry and descendants
  neighbors  Explore multi-hop neighborhood around a node
  path       Find shortest path connecting two nodes
  benchmark  Generate a comparison table for all models evaluated on a benchmark
  gaps       Surface knowledge gaps, unmitigated failure modes, and sparse areas
  new        Scaffold a new properly-typed Markdown node
  viz        Generate a self-contained offline interactive HTML graph explorer
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

from kg_lib import (
    ensure_list,
    is_safe_http_url,
    iter_node_files,
    kg_root,
    load_ontology,
    normalize_edges,
    parse_markdown_node,
    scan_text_security,
)


# ---------------------------------------------------------------------------
# Loading & Validation
# ---------------------------------------------------------------------------

def load_all_nodes(root: Path) -> tuple[list[dict[str, Any]], list[str]]:
    errors: list[str] = []
    records: list[dict[str, Any]] = []
    for path in iter_node_files(root):
        try:
            meta, body = parse_markdown_node(path)
        except Exception as exc:
            errors.append(f"[PARSE] {path.relative_to(root)}: {exc}")
            continue
        records.append({
            "path": path,
            "rel_path": str(path.relative_to(root)),
            "meta": meta,
            "body": body,
        })
    return records, errors


def validate_graph(root: Path, strict: bool = False) -> tuple[list[str], list[str]]:
    ontology = load_ontology(root)
    node_types = ontology["node_types"]
    enums = ontology["enums"]
    edge_types = ontology["edge_types"]

    records, errors = load_all_nodes(root)
    warnings: list[str] = []

    seen_ids: dict[str, str] = {}
    seen_arxiv: dict[str, str] = {}
    all_edges: list[tuple[str, str, str, str]] = []  # (src, etype, tgt, rel_path)
    degree: dict[str, int] = collections.Counter()

    for rec in records:
        meta = rec["meta"]
        rel = rec["rel_path"]
        path: Path = rec["path"]

        ntype = meta.get("type")
        nid = meta.get("id")

        if ntype not in node_types:
            errors.append(f"[TYPE] {rel}: invalid or missing type {ntype!r}")
            continue

        spec = node_types[ntype]
        expected_dir = spec["dir"]
        if path.parent.name != expected_dir:
            errors.append(
                f"[PATH] {rel}: node of type {ntype!r} must live in nodes/{expected_dir}/"
            )

        expected_id = f"{ntype}/{path.stem}"
        if nid != expected_id:
            errors.append(f"[ID] {rel}: id {nid!r} must match {expected_id!r}")

        if nid in seen_ids:
            errors.append(f"[DUP] {rel}: duplicate id {nid!r} (also in {seen_ids[nid]})")
        else:
            seen_ids[nid] = rel

        arxiv_id = meta.get("arxiv_id")
        if arxiv_id:
            arxiv_norm = str(arxiv_id).strip()
            if arxiv_norm in seen_arxiv:
                errors.append(
                    f"[DUP-ARXIV] {rel}: duplicate arxiv_id {arxiv_norm!r} (also in {seen_arxiv[arxiv_norm]})"
                )
            else:
                seen_arxiv[arxiv_norm] = rel

        for req in spec["required_fields"]:
            if req not in meta or meta[req] in (None, "", []):
                errors.append(f"[REQ] {rel}: missing required field {req!r}")

        allowed_fields = set(spec["required_fields"]) | set(spec["optional_fields"])
        for k in meta:
            if k not in allowed_fields:
                warnings.append(f"[FIELD] {rel}: unrecognized frontmatter field {k!r}")

        # Enum validation
        for enum_field, allowed_vals in enums.items():
            if enum_field in meta and meta[enum_field] is not None:
                for val in ensure_list(meta[enum_field]):
                    if val not in allowed_vals:
                        errors.append(
                            f"[ENUM] {rel}: invalid {enum_field}={val!r}; allowed={allowed_vals}"
                        )

        # Security: URL scheme allowlist (blocks javascript:, data:, file:, etc.)
        for url_field in ("url", "code_url"):
            uval = meta.get(url_field)
            if uval and not is_safe_http_url(str(uval)):
                errors.append(
                    f"[SEC-URL] {rel}: unsafe {url_field}={uval!r}; only http:// or https:// URLs are allowed"
                )

        # Security: invisible Unicode, hidden HTML comments, external image beacons, prompt injection
        raw_content = path.read_text(encoding="utf-8")
        for finding in scan_text_security(raw_content):
            errors.append(f"[SEC-CONTENT] {rel}: {finding}")

        # Edges
        edges_raw = meta.get("edges")
        if edges_raw is not None and not isinstance(edges_raw, dict):
            errors.append(f"[EDGES] {rel}: 'edges' must be a mapping")
        else:
            for etype, target, _payload in normalize_edges(meta):
                if etype not in edge_types:
                    errors.append(f"[EDGE-TYPE] {rel}: unknown edge type {etype!r}")
                all_edges.append((str(nid), etype, target, rel))
                degree[str(nid)] += 1
                degree[target] += 1

        if strict and not meta.get("summary"):
            warnings.append(f"[SUMMARY] {rel}: missing 'summary' field")

    # Dangling edge check
    for src, etype, tgt, rel in all_edges:
        if tgt not in seen_ids:
            errors.append(f"[DANGLING] {rel}: edge {src} -[{etype}]-> {tgt!r} points to nonexistent node")

    if strict:
        for nid, rel in seen_ids.items():
            if degree[nid] == 0:
                warnings.append(f"[ORPHAN] {rel}: node {nid!r} has 0 edges")

    # Validate 6-slide decks if present
    decks_dir = root / "decks"
    deck_schema_path = root / "schema" / "deck_schema.json"
    if decks_dir.exists() and deck_schema_path.exists():
        deck_schema = json.loads(deck_schema_path.read_text(encoding="utf-8"))
        for dp in sorted(decks_dir.glob("*.json")):
            drel = str(dp.relative_to(root))
            try:
                deck = json.loads(dp.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"[DECK-JSON] {drel}: {exc}")
                continue
            dnid = str(deck.get("node_id") or "")
            if dnid not in seen_ids:
                errors.append(f"[DECK-NODE] {drel}: node_id {dnid!r} not found in graph")
            slides = deck.get("slides")
            if not isinstance(slides, dict):
                errors.append(f"[DECK-SLIDES] {drel}: missing 'slides' mapping")
                continue
            for sspec in deck_schema["slides"]:
                skey = sspec["key"]
                sdata = slides.get(skey)
                if not isinstance(sdata, dict):
                    errors.append(f"[DECK-SLIDE] {drel}: missing slide {skey!r}")
                    continue
                for req in sspec["required_fields"]:
                    if req not in sdata or sdata[req] in (None, "", []):
                        errors.append(f"[DECK-REQ] {drel}: slide {skey!r} missing {req!r}")
                fig = sdata.get("figure")
                if fig:
                    fpath = str((fig or {}).get("path") or "")
                    if ".." in fpath or fpath.startswith("/") or not fpath.startswith("assets/decks/"):
                        errors.append(f"[DECK-FIG] {drel}: unsafe figure path {fpath!r}")
                    elif not (root / fpath).exists():
                        errors.append(f"[DECK-FIG] {drel}: missing figure file {fpath!r}")
            for finding in scan_text_security(dp.read_text(encoding="utf-8")):
                errors.append(f"[DECK-SEC] {drel}: {finding}")

    return errors, warnings


def _load_decks_map(root: Path) -> dict[str, dict[str, Any]]:
    decks_dir = root / "decks"
    if not decks_dir.exists():
        return {}
    out: dict[str, dict[str, Any]] = {}
    for dp in sorted(decks_dir.glob("*.json")):
        try:
            d = json.loads(dp.read_text(encoding="utf-8"))
            if d.get("node_id"):
                out[str(d["node_id"])] = d
        except Exception:
            continue
    return out


# ---------------------------------------------------------------------------
# Compilation (SQLite + FTS5, graph.json, INDEX.md)
# ---------------------------------------------------------------------------

def build_graph(root: Path, repo_url: str = "") -> dict[str, Any]:
    errors, _ = validate_graph(root, strict=False)
    if errors:
        print("Validation failed; fix errors before building:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    records, _ = load_all_nodes(root)
    built_dir = root / "built"
    built_dir.mkdir(parents=True, exist_ok=True)
    db_path = built_dir / "graph.db"
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE nodes (
            id TEXT PRIMARY KEY,
            type TEXT NOT NULL,
            title TEXT NOT NULL,
            date TEXT,
            venue TEXT,
            arxiv_id TEXT,
            url TEXT,
            code_url TEXT,
            read_status TEXT,
            summary TEXT,
            path TEXT NOT NULL,
            stages_json TEXT NOT NULL,
            paradigms_json TEXT NOT NULL,
            eng_areas_json TEXT NOT NULL,
            tags_json TEXT NOT NULL,
            meta_json TEXT NOT NULL,
            body TEXT NOT NULL
        );

        CREATE TABLE edges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            edge_type TEXT NOT NULL,
            target TEXT NOT NULL,
            payload_json TEXT NOT NULL
        );

        CREATE INDEX idx_edges_source ON edges(source);
        CREATE INDEX idx_edges_target ON edges(target);
        CREATE INDEX idx_edges_type ON edges(edge_type);
        CREATE INDEX idx_nodes_type ON nodes(type);

        CREATE VIRTUAL TABLE nodes_fts USING fts5(
            id,
            title,
            summary,
            tags,
            body,
            tokenize='porter unicode61'
        );
        """
    )

    json_nodes: list[dict[str, Any]] = []
    json_edges: list[dict[str, Any]] = []

    for rec in records:
        meta = rec["meta"]
        body = rec["body"]
        nid = str(meta["id"])
        ntype = str(meta["type"])
        title = str(meta["title"])
        date_val = str(meta["date"]) if meta.get("date") is not None else ""
        venue = str(meta.get("venue") or "")
        arxiv_id = str(meta.get("arxiv_id") or "")
        url = str(meta.get("url") or "")
        code_url = str(meta.get("code_url") or "")
        read_status = str(meta.get("read_status") or "")
        summary = str(meta.get("summary") or "")
        stages = [str(x) for x in ensure_list(meta.get("stage"))]
        paradigms = [str(x) for x in ensure_list(meta.get("paradigm"))]
        eng_areas = [str(x) for x in ensure_list(meta.get("eng_area"))]
        tags = [str(x) for x in ensure_list(meta.get("tags"))]

        cur.execute(
            """
            INSERT INTO nodes (
                id, type, title, date, venue, arxiv_id, url, code_url,
                read_status, summary, path, stages_json, paradigms_json,
                eng_areas_json, tags_json, meta_json, body
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                nid, ntype, title, date_val, venue, arxiv_id, url, code_url,
                read_status, summary, rec["rel_path"],
                json.dumps(stages), json.dumps(paradigms),
                json.dumps(eng_areas), json.dumps(tags),
                json.dumps(meta, default=str), body,
            ),
        )
        cur.execute(
            "INSERT INTO nodes_fts (id, title, summary, tags, body) VALUES (?, ?, ?, ?, ?)",
            (nid, title, summary, " ".join(tags), body),
        )

        json_nodes.append({
            "id": nid,
            "type": ntype,
            "title": title,
            "date": date_val,
            "venue": venue,
            "arxiv_id": arxiv_id,
            "url": url,
            "code_url": code_url,
            "read_status": read_status,
            "summary": summary,
            "path": rec["rel_path"],
            "stage": stages,
            "paradigm": paradigms,
            "eng_area": eng_areas,
            "tags": tags,
        })

        for etype, target, payload in normalize_edges(meta):
            cur.execute(
                "INSERT INTO edges (source, edge_type, target, payload_json) VALUES (?, ?, ?, ?)",
                (nid, etype, target, json.dumps(payload, default=str)),
            )
            json_edges.append({
                "source": nid,
                "type": etype,
                "target": target,
                "payload": payload,
            })

    conn.commit()
    conn.close()

    # Compute summary stats
    type_counts = collections.Counter(n["type"] for n in json_nodes)
    stage_counts: dict[str, int] = collections.Counter()
    for n in json_nodes:
        for s in n["stage"]:
            stage_counts[s] += 1
    edge_counts = collections.Counter(e["type"] for e in json_edges)
    degree: dict[str, int] = collections.Counter()
    for e in json_edges:
        degree[e["source"]] += 1
        degree[e["target"]] += 1

    graph_payload = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "stats": {
            "total_nodes": len(json_nodes),
            "total_edges": len(json_edges),
            "by_type": dict(sorted(type_counts.items())),
            "by_stage": dict(sorted(stage_counts.items())),
            "by_edge_type": dict(sorted(edge_counts.items())),
        },
        "nodes": json_nodes,
        "edges": json_edges,
    }
    (built_dir / "graph.json").write_text(
        json.dumps(graph_payload, indent=2), encoding="utf-8"
    )

    # Generate INDEX.md (1-read agent orientation map)
    _write_index_md(built_dir / "INDEX.md", json_nodes, json_edges, degree)

    # Also regenerate default interactive HTML explorer so it stays in sync
    viz_nodes = []
    body_map = {str(r["meta"]["id"]): r["body"] for r in records}
    decks_map = _load_decks_map(root)
    for n in json_nodes:
        viz_nodes.append({**n, "body": body_map.get(n["id"], ""), "deck": decks_map.get(n["id"])})
    (built_dir / "graph.html").write_text(
        _render_interactive_html({"nodes": viz_nodes, "edges": json_edges}, repo_url=repo_url),
        encoding="utf-8",
    )
    return graph_payload["stats"]


def _write_index_md(
    out_path: Path,
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    degree: dict[str, int],
) -> None:
    node_map = {n["id"]: n for n in nodes}
    by_type: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for n in nodes:
        by_type[n["type"]].append(n)

    out_edges: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for e in edges:
        out_edges[e["source"]].append(e)

    lines: list[str] = [
        "# E2E Autonomous Driving Knowledge Graph — INDEX",
        "",
        f"> Auto-generated orientation map (`{len(nodes)}` nodes, `{len(edges)}` typed edges). Read this first, then query with `python3 e2e-ad-kg/scripts/kg.py`.",
        "",
        "## Overview Counts",
        "",
        "| Node Type | Count |",
        "| :--- | ---: |",
    ]
    for ntype in ["paper", "blog", "technique", "practice", "benchmark", "failure_mode", "org"]:
        lines.append(f"| `{ntype}` | {len(by_type[ntype])} |")

    # Papers grouped by training stage
    lines.extend(["", "## Papers by Training Stage", ""])
    stage_order = ["pre-training", "mid-training", "post-training", "full-stack", "cross-cutting"]
    papers = sorted(by_type["paper"], key=lambda x: (x["date"] or "0000", x["id"]), reverse=True)
    for st in stage_order:
        matching = [p for p in papers if st in p["stage"]]
        if not matching:
            continue
        lines.append(f"### `{st}` ({len(matching)})")
        lines.append("")
        lines.append("| ID | Date | Title & Sources | Paradigm | Key Techniques |")
        lines.append("| :--- | :--- | :--- | :--- | :--- |")
        for p in matching:
            techs = [
                e["target"].split("/", 1)[1]
                for e in out_edges[p["id"]]
                if e["type"] == "uses_technique"
            ]
            paradigm_str = ", ".join(p["paradigm"]) or "-"
            tech_str = ", ".join(techs[:4]) or "-"
            src_url = p["url"] or (f"https://arxiv.org/abs/{p['arxiv_id']}" if p["arxiv_id"] else "")
            title_cell = f"[{p['title']}]({src_url})" if src_url else p["title"]
            extras = []
            if p["arxiv_id"]:
                extras.append(f"[pdf](https://arxiv.org/pdf/{p['arxiv_id']})")
            if p["code_url"]:
                extras.append(f"[code]({p['code_url']})")
            if extras:
                title_cell += " (" + " · ".join(extras) + ")"
            lines.append(
                f"| [`{p['id']}`](../{p['path']}) | {p['date'] or '-'} | {title_cell} | {paradigm_str} | {tech_str} |"
            )
        lines.append("")

    # Engineering Blogs & Practices
    blogs = sorted(by_type["blog"], key=lambda x: (x["date"] or "0000", x["id"]), reverse=True)
    if blogs:
        lines.extend([
            "## Engineering Blogs & Tech Reports",
            "",
            "| ID | Date | Title & Source | Eng Area | Summary |",
            "| :--- | :--- | :--- | :--- | :--- |",
        ])
        for b in blogs:
            areas = ", ".join(b["eng_area"]) or "-"
            summ = (b["summary"] or "").replace("|", "\\|")
            title_cell = f"[{b['title']}]({b['url']})" if b["url"] else b["title"]
            lines.append(
                f"| [`{b['id']}`](../{b['path']}) | {b['date'] or '-'} | {title_cell} | {areas} | {summ} |"
            )
        lines.append("")

    # Canonical ID Registry (crucial for agent entity resolution!)
    lines.extend(["## Canonical Entity Registry (Reuse These IDs!)", ""])
    for ntype, heading in [
        ("technique", "Techniques"),
        ("practice", "Engineering Practices"),
        ("benchmark", "Benchmarks & Datasets"),
        ("failure_mode", "Failure Modes"),
        ("org", "Organizations & Labs"),
    ]:
        items = sorted(by_type[ntype], key=lambda x: x["id"])
        if not items:
            continue
        lines.append(f"### {heading} ({len(items)})")
        for item in items:
            extra = ""
            if item["stage"]:
                extra = f" _[{', '.join(item['stage'])}]_"
            elif item["eng_area"]:
                extra = f" _[{', '.join(item['eng_area'])}]_"
            summ = f" — {item['summary']}" if item["summary"] else ""
            lines.append(f"- `{item['id']}`: **{item['title']}**{extra}{summ}")
        lines.append("")

    # Top Hubs
    top_hubs = sorted(degree.items(), key=lambda kv: (-kv[1], kv[0]))[:12]
    if top_hubs:
        lines.extend([
            "## Most Connected Hubs",
            "",
            "| Node ID | Type | Degree | Title |",
            "| :--- | :--- | ---: | :--- |",
        ])
        for nid, deg in top_hubs:
            n = node_map.get(nid)
            if n:
                lines.append(f"| `{nid}` | `{n['type']}` | {deg} | {n['title']} |")
        lines.append("")

    out_path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Querying & Exploration Commands
# ---------------------------------------------------------------------------

def _connect_db(root: Path) -> sqlite3.Connection:
    db_path = root / "built" / "graph.db"
    if not db_path.exists():
        print("built/graph.db not found; building index first...", file=sys.stderr)
        build_graph(root)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def cmd_stats(root: Path, _args: argparse.Namespace) -> None:
    conn = _connect_db(root)
    total_nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
    total_edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    print(f"Nodes: {total_nodes} | Edges: {total_edges}\n")

    print("By Node Type:")
    for row in conn.execute("SELECT type, COUNT(*) c FROM nodes GROUP BY type ORDER BY c DESC"):
        print(f"  {row['type']:<14} {row['c']}")

    stage_counts: dict[str, int] = collections.Counter()
    for row in conn.execute("SELECT stages_json FROM nodes"):
        for s in json.loads(row["stages_json"]):
            stage_counts[s] += 1
    print("\nBy Training Stage:")
    for st, c in sorted(stage_counts.items(), key=lambda kv: -kv[1]):
        print(f"  {st:<16} {c}")

    print("\nBy Edge Type:")
    for row in conn.execute("SELECT edge_type, COUNT(*) c FROM edges GROUP BY edge_type ORDER BY c DESC"):
        print(f"  {row['edge_type']:<24} {row['c']}")

    print("\nTop 10 Connected Hubs:")
    hubs = conn.execute(
        """
        SELECT n.id, n.type, n.title,
               (SELECT COUNT(*) FROM edges e WHERE e.source = n.id OR e.target = n.id) AS deg
        FROM nodes n
        ORDER BY deg DESC, n.id ASC
        LIMIT 10
        """
    ).fetchall()
    for h in hubs:
        print(f"  [{h['deg']:>2}] {h['id']:<38} {h['title']}")
    conn.close()


def cmd_search(root: Path, args: argparse.Namespace) -> None:
    conn = _connect_db(root)
    q = args.query.strip()
    rows = []
    try:
        sql = """
            SELECT n.id, n.type, n.title, n.date, n.summary, n.path
            FROM nodes_fts f
            JOIN nodes n ON n.id = f.id
            WHERE nodes_fts MATCH ?
        """
        params: list[Any] = [q]
        if args.type:
            sql += " AND n.type = ?"
            params.append(args.type)
        sql += " ORDER BY rank LIMIT ?"
        params.append(args.limit)
        rows = conn.execute(sql, params).fetchall()
    except sqlite3.OperationalError:
        rows = []

    if not rows:
        like = f"%{q}%"
        sql = """
            SELECT id, type, title, date, summary, path
            FROM nodes
            WHERE (id LIKE ? OR title LIKE ? OR arxiv_id LIKE ? OR summary LIKE ? OR body LIKE ?)
        """
        params = [like, like, like, like, like]
        if args.type:
            sql += " AND type = ?"
            params.append(args.type)
        sql += " ORDER BY date DESC, id ASC LIMIT ?"
        params.append(args.limit)
        rows = conn.execute(sql, params).fetchall()

    if not rows:
        print(f"No matches for {q!r}.")
        return
    for r in rows:
        date_s = f" ({r['date']})" if r["date"] else ""
        print(f"- {r['id']}{date_s}: {r['title']}")
        if r["summary"]:
            print(f"    {r['summary']}")
        print(f"    file: {r['path']}")
    conn.close()


def cmd_query(root: Path, args: argparse.Namespace) -> None:
    conn = _connect_db(root)
    rows = conn.execute("SELECT * FROM nodes ORDER BY date DESC, id ASC").fetchall()

    org_members: set[str] | None = None
    if args.org:
        org_id = args.org if "/" in args.org else f"org/{args.org}"
        org_members = {
            r["source"]
            for r in conn.execute(
                "SELECT source FROM edges WHERE edge_type = 'authored_by_org' AND target = ?",
                (org_id,),
            ).fetchall()
        }

    matched: list[dict[str, Any]] = []
    for r in rows:
        if args.type and r["type"] != args.type:
            continue
        stages = json.loads(r["stages_json"])
        paradigms = json.loads(r["paradigms_json"])
        eng_areas = json.loads(r["eng_areas_json"])
        tags = json.loads(r["tags_json"])

        if args.stage and args.stage not in stages:
            continue
        if args.paradigm and args.paradigm not in paradigms:
            continue
        if args.eng_area and args.eng_area not in eng_areas:
            continue
        if args.status and r["read_status"] != args.status:
            continue
        if args.tag and args.tag not in tags:
            continue
        if org_members is not None and r["id"] not in org_members:
            continue

        matched.append({
            "id": r["id"],
            "type": r["type"],
            "title": r["title"],
            "date": r["date"],
            "stage": stages,
            "paradigm": paradigms,
            "eng_area": eng_areas,
            "read_status": r["read_status"],
            "summary": r["summary"],
            "path": r["path"],
        })

    if args.json:
        print(json.dumps(matched, indent=2))
    else:
        print(f"Found {len(matched)} node(s):")
        for m in matched:
            bits = []
            if m["date"]:
                bits.append(m["date"])
            if m["stage"]:
                bits.append("stage=" + ",".join(m["stage"]))
            if m["paradigm"]:
                bits.append("paradigm=" + ",".join(m["paradigm"]))
            if m["eng_area"]:
                bits.append("eng=" + ",".join(m["eng_area"]))
            meta_str = f" [{' | '.join(bits)}]" if bits else ""
            print(f"- {m['id']}: {m['title']}{meta_str}")
            if m["summary"]:
                print(f"    {m['summary']}")
    conn.close()


def cmd_show(root: Path, args: argparse.Namespace) -> None:
    conn = _connect_db(root)
    row = conn.execute("SELECT * FROM nodes WHERE id = ?", (args.node_id,)).fetchone()
    if not row:
        print(f"Node not found: {args.node_id}", file=sys.stderr)
        sys.exit(1)

    print(f"# {row['id']} — {row['title']}")
    print(f"Type: {row['type']} | Date: {row['date'] or '-'} | Status: {row['read_status'] or '-'}")
    print(f"Path: {row['path']}")
    if row["arxiv_id"]:
        print(f"arXiv: {row['arxiv_id']}")
    if row["url"]:
        print(f"URL: {row['url']}")
    if row["code_url"]:
        print(f"Code: {row['code_url']}")
    stages = json.loads(row["stages_json"])
    paradigms = json.loads(row["paradigms_json"])
    eng_areas = json.loads(row["eng_areas_json"])
    if stages:
        print(f"Stage: {', '.join(stages)}")
    if paradigms:
        print(f"Paradigm: {', '.join(paradigms)}")
    if eng_areas:
        print(f"Eng Area: {', '.join(eng_areas)}")
    if row["summary"]:
        print(f"Summary: {row['summary']}")

    out_edges = conn.execute(
        "SELECT edge_type, target, payload_json FROM edges WHERE source = ? ORDER BY edge_type, target",
        (args.node_id,),
    ).fetchall()
    if out_edges:
        print("\nOutgoing Edges:")
        for e in out_edges:
            payload = json.loads(e["payload_json"])
            extra = f" {payload}" if payload else ""
            print(f"  --[{e['edge_type']}]--> {e['target']}{extra}")

    in_edges = conn.execute(
        "SELECT source, edge_type, payload_json FROM edges WHERE target = ? ORDER BY edge_type, source",
        (args.node_id,),
    ).fetchall()
    if in_edges:
        print("\nIncoming Edges:")
        for e in in_edges:
            payload = json.loads(e["payload_json"])
            extra = f" {payload}" if payload else ""
            print(f"  <--[{e['edge_type']}]-- {e['source']}{extra}")
    conn.close()


def cmd_lineage(root: Path, args: argparse.Namespace) -> None:
    conn = _connect_db(root)
    titles = {r["id"]: r["title"] for r in conn.execute("SELECT id, title FROM nodes")}
    if args.node_id not in titles:
        print(f"Node not found: {args.node_id}", file=sys.stderr)
        sys.exit(1)

    lineage_types = ("builds_on", "distills_from")
    up_adj: dict[str, list[tuple[str, str]]] = collections.defaultdict(list)
    down_adj: dict[str, list[tuple[str, str]]] = collections.defaultdict(list)
    for r in conn.execute(
        "SELECT source, edge_type, target FROM edges WHERE edge_type IN ('builds_on', 'distills_from')"
    ):
        up_adj[r["source"]].append((r["edge_type"], r["target"]))
        down_adj[r["target"]].append((r["edge_type"], r["source"]))

    def render(nid: str, adj: dict[str, list[tuple[str, str]]], depth: int, prefix: str, seen: set[str]) -> None:
        if depth <= 0:
            return
        children = adj.get(nid, [])
        for i, (etype, nxt) in enumerate(children):
            branch = "└── " if i == len(children) - 1 else "├── "
            next_prefix = prefix + ("    " if i == len(children) - 1 else "│   ")
            cyc = " (cycle)" if nxt in seen else ""
            print(f"{prefix}{branch}[{etype}] {nxt} — {titles.get(nxt, '')}{cyc}")
            if nxt not in seen:
                render(nxt, adj, depth - 1, next_prefix, seen | {nxt})

    print(f"Lineage for {args.node_id} ({titles[args.node_id]}):")
    if args.direction in ("both", "up"):
        print("\nAncestors (builds_on / distills_from):")
        if up_adj.get(args.node_id):
            render(args.node_id, up_adj, args.depth, "  ", {args.node_id})
        else:
            print("  (none)")
    if args.direction in ("both", "down"):
        print("\nDescendants (built upon by / distilled into):")
        if down_adj.get(args.node_id):
            render(args.node_id, down_adj, args.depth, "  ", {args.node_id})
        else:
            print("  (none)")
    conn.close()


def cmd_neighbors(root: Path, args: argparse.Namespace) -> None:
    conn = _connect_db(root)
    titles = {r["id"]: r["title"] for r in conn.execute("SELECT id, title FROM nodes")}
    if args.node_id not in titles:
        print(f"Node not found: {args.node_id}", file=sys.stderr)
        sys.exit(1)

    adj: dict[str, list[tuple[str, str, str]]] = collections.defaultdict(list)
    for r in conn.execute("SELECT source, edge_type, target FROM edges"):
        if args.edge_type and r["edge_type"] != args.edge_type:
            continue
        adj[r["source"]].append(("out", r["edge_type"], r["target"]))
        adj[r["target"]].append(("in", r["edge_type"], r["source"]))

    visited = {args.node_id: 0}
    queue = collections.deque([args.node_id])
    by_hop: dict[int, list[tuple[str, str, str, str]]] = collections.defaultdict(list)

    while queue:
        cur = queue.popleft()
        d = visited[cur]
        if d >= args.hops:
            continue
        for direction, etype, nxt in adj[cur]:
            by_hop[d + 1].append((cur, direction, etype, nxt))
            if nxt not in visited:
                visited[nxt] = d + 1
                queue.append(nxt)

    print(f"Neighborhood of {args.node_id} (hops <= {args.hops}):")
    for h in range(1, args.hops + 1):
        rels = by_hop.get(h, [])
        if not rels:
            continue
        print(f"\nHop {h}:")
        seen_rel = set()
        for src, direction, etype, nxt in rels:
            key = (src, direction, etype, nxt)
            if key in seen_rel:
                continue
            seen_rel.add(key)
            arrow = f"--[{etype}]-->" if direction == "out" else f"<--[{etype}]--"
            print(f"  {src} {arrow} {nxt} ({titles.get(nxt, '')})")
    conn.close()


def cmd_path(root: Path, args: argparse.Namespace) -> None:
    conn = _connect_db(root)
    titles = {r["id"]: r["title"] for r in conn.execute("SELECT id, title FROM nodes")}
    for nid in (args.source, args.target):
        if nid not in titles:
            print(f"Node not found: {nid}", file=sys.stderr)
            sys.exit(1)

    adj: dict[str, list[tuple[str, str, str]]] = collections.defaultdict(list)
    for r in conn.execute("SELECT source, edge_type, target FROM edges"):
        adj[r["source"]].append(("out", r["edge_type"], r["target"]))
        adj[r["target"]].append(("in", r["edge_type"], r["source"]))

    queue = collections.deque([(args.source, [])])
    seen = {args.source}
    while queue:
        cur, trail = queue.popleft()
        if cur == args.target:
            print(f"Shortest path ({len(trail)} hops):")
            print(f"  {args.source} ({titles[args.source]})")
            for direction, etype, nxt in trail:
                arrow = f"--[{etype}]-->" if direction == "out" else f"<--[{etype}]--"
                print(f"    {arrow} {nxt} ({titles[nxt]})")
            conn.close()
            return
        for direction, etype, nxt in adj[cur]:
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, trail + [(direction, etype, nxt)]))

    print(f"No path found between {args.source} and {args.target}.")
    conn.close()


def cmd_benchmark(root: Path, args: argparse.Namespace) -> None:
    conn = _connect_db(root)
    bid = args.benchmark_id if "/" in args.benchmark_id else f"benchmark/{args.benchmark_id}"
    brow = conn.execute("SELECT * FROM nodes WHERE id = ?", (bid,)).fetchone()
    if not brow:
        print(f"Benchmark not found: {bid}", file=sys.stderr)
        sys.exit(1)

    rows = conn.execute(
        """
        SELECT n.id, n.title, n.date, n.stages_json, n.paradigms_json, e.payload_json
        FROM edges e
        JOIN nodes n ON n.id = e.source
        WHERE e.edge_type = 'evaluated_on' AND e.target = ?
        ORDER BY n.date DESC, n.id ASC
        """,
        (bid,),
    ).fetchall()

    print(f"# Benchmark Comparison: {brow['title']} (`{bid}`)")
    if brow["summary"]:
        print(f"{brow['summary']}\n")
    if not rows:
        print("No models currently linked via `evaluated_on`.")
        return

    print("| Model ID | Date | Stage | Paradigm | Reported Metrics |")
    print("| :--- | :--- | :--- | :--- | :--- |")
    for r in rows:
        payload = json.loads(r["payload_json"])
        metrics = payload.get("metrics") or payload
        metric_str = ", ".join(f"{k}={v}" for k, v in metrics.items()) if metrics else "-"
        stages = ", ".join(json.loads(r["stages_json"])) or "-"
        paradigms = ", ".join(json.loads(r["paradigms_json"])) or "-"
        print(f"| `{r['id']}` | {r['date'] or '-'} | {stages} | {paradigms} | {metric_str} |")
    conn.close()


def cmd_gaps(root: Path, _args: argparse.Namespace) -> None:
    conn = _connect_db(root)
    nodes = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM nodes")}
    edges = [dict(r) for r in conn.execute("SELECT * FROM edges")]

    print("# Knowledge Graph Gap & Blind-Spot Analysis\n")

    # 1. Failure modes lacking engineering practice/blog mitigations
    fm_mitigated_by_eng: set[str] = set()
    fm_mitigated_by_paper: set[str] = set()
    for e in edges:
        if e["edge_type"] == "addresses_failure_mode":
            src_type = nodes[e["source"]]["type"]
            if src_type in ("blog", "practice"):
                fm_mitigated_by_eng.add(e["target"])
            elif src_type == "paper":
                fm_mitigated_by_paper.add(e["target"])

    print("## 1. Failure Modes Missing Documented Production/Engineering Practices")
    fms = [n for n in nodes.values() if n["type"] == "failure_mode"]
    found_gap = False
    for fm in sorted(fms, key=lambda x: x["id"]):
        if fm["id"] not in fm_mitigated_by_eng:
            found_gap = True
            papers_note = " (addressed in papers)" if fm["id"] in fm_mitigated_by_paper else " (no papers OR practices linked yet!)"
            print(f"  - {fm['id']}: {fm['title']}{papers_note}")
    if not found_gap:
        print("  (All tracked failure modes have engineering practices/blogs linked!)")

    # 2. Techniques used in papers without engineering practices/blogs
    tech_in_eng: set[str] = set()
    tech_in_paper: dict[str, int] = collections.Counter()
    for e in edges:
        if e["edge_type"] == "uses_technique":
            src_type = nodes[e["source"]]["type"]
            if src_type in ("blog", "practice"):
                tech_in_eng.add(e["target"])
            elif src_type == "paper":
                tech_in_paper[e["target"]] += 1

    print("\n## 2. Paper Techniques Without Engineering Blog / Practice Coverage")
    techs = [n for n in nodes.values() if n["type"] == "technique"]
    found_tgap = False
    for t in sorted(techs, key=lambda x: -tech_in_paper[x["id"]]):
        if tech_in_paper[t["id"]] > 0 and t["id"] not in tech_in_eng:
            found_tgap = True
            print(f"  - {t['id']} (used by {tech_in_paper[t['id']]} paper(s)): {t['title']}")
    if not found_tgap:
        print("  (All active techniques also have engineering coverage!)")

    # 3. Training stage balance
    print("\n## 3. Paper & Blog Coverage Across Training Stages")
    for st in ("pre-training", "mid-training", "post-training", "full-stack"):
        p_cnt = sum(
            1 for n in nodes.values()
            if n["type"] == "paper" and st in json.loads(n["stages_json"])
        )
        b_cnt = sum(
            1 for n in nodes.values()
            if n["type"] == "blog" and st in json.loads(n["stages_json"])
        )
        print(f"  - {st:<15} papers={p_cnt:<3} blogs={b_cnt:<3}")

    # 4. Papers / blogs not yet deep-read
    unread = [
        n for n in nodes.values()
        if n["type"] in ("paper", "blog") and n["read_status"] in ("triage", "skimmed", "")
    ]
    print(f"\n## 4. Papers & Blogs Needing Deep-Read ({len(unread)})")
    for n in sorted(unread, key=lambda x: x["id"]):
        print(f"  - {n['id']} [{n['read_status'] or 'unset'}]: {n['title']}")

    conn.close()


def cmd_new(root: Path, args: argparse.Namespace) -> None:
    ontology = load_ontology(root)
    if args.type not in ontology["node_types"]:
        print(f"Invalid type {args.type!r}. Allowed: {list(ontology['node_types'])}", file=sys.stderr)
        sys.exit(1)

    slug = args.slug.strip().lower().replace(" ", "-")
    node_dir = root / "nodes" / ontology["node_types"][args.type]["dir"]
    node_dir.mkdir(parents=True, exist_ok=True)
    target = node_dir / f"{slug}.md"
    if target.exists() and not args.force:
        print(f"File already exists: {target}", file=sys.stderr)
        sys.exit(1)

    today = dt.date.today().isoformat()
    nid = f"{args.type}/{slug}"
    if args.type == "paper":
        content = f"""---
id: {nid}
type: paper
title: "{args.title}"
date: "{today}"
venue: ""
arxiv_id: ""
url: ""
code_url: ""
stage: [mid-training]
paradigm: [modular-e2e]
read_status: skimmed
tags: []
summary: ""
edges:
  builds_on: []
  uses_technique: []
  addresses_failure_mode: []
  evaluated_on: []
  authored_by_org: []
---

## Core Idea

## Pre / Mid / Post-Training Breakdown

## Key Ablations & Metrics

## Engineering Takeaways & Limitations

## Graph Links
"""
    elif args.type == "blog":
        content = f"""---
id: {nid}
type: blog
title: "{args.title}"
date: "{today}"
url: ""
stage: [full-stack]
eng_area: [data-engine]
read_status: skimmed
tags: []
summary: ""
edges:
  documents_practice: []
  uses_technique: []
  addresses_failure_mode: []
  authored_by_org: []
---

## Problem & Production Context

## System / Engineering Pattern

## Trade-offs & Gotchas

## Graph Links
"""
    else:
        stage_line = "stage: [cross-cutting]\n" if args.type in ("technique", "failure_mode") else ""
        eng_line = "eng_area: [architecture]\n" if args.type == "practice" else ""
        content = f"""---
id: {nid}
type: {args.type}
title: "{args.title}"
{stage_line}{eng_line}tags: []
summary: ""
edges: {{}}
---

## Overview

## Key Details

## Graph Links
"""
    target.write_text(content, encoding="utf-8")
    print(f"Created {target.relative_to(root)}")


def cmd_viz(root: Path, args: argparse.Namespace) -> None:
    graph_json_path = root / "built" / "graph.json"
    if not graph_json_path.exists():
        build_graph(root)
    graph_data = json.loads(graph_json_path.read_text(encoding="utf-8"))

    # Attach Markdown body and 6-slide decks so users can inspect full notes & slides inline
    conn = _connect_db(root)
    body_map = {r["id"]: r["body"] for r in conn.execute("SELECT id, body FROM nodes")}
    conn.close()
    decks_map = _load_decks_map(root)

    # Optional filtering
    allowed_ids = {n["id"] for n in graph_data["nodes"]}
    if args.stage:
        allowed_ids = {
            n["id"]
            for n in graph_data["nodes"]
            if args.stage in n["stage"] or n["type"] in ("benchmark", "failure_mode", "org")
        }
    if args.type:
        allowed_ids = {n["id"] for n in graph_data["nodes"] if n["type"] == args.type}

    filtered = {
        "nodes": [
            {**n, "body": body_map.get(n["id"], ""), "deck": decks_map.get(n["id"])}
            for n in graph_data["nodes"]
            if n["id"] in allowed_ids
        ],
        "edges": [
            e for e in graph_data["edges"]
            if e["source"] in allowed_ids and e["target"] in allowed_ids
        ],
    }

    html = _render_interactive_html(filtered, repo_url=getattr(args, "repo_url", ""))
    out_path = Path(args.out) if args.out else (root / "built" / "graph.html")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    print(f"Wrote interactive graph explorer to {out_path}")


def _render_interactive_html(data: dict[str, Any], repo_url: str = "") -> str:
    payload = json.dumps(data).replace("</", "<\\/")
    repo_url_json = json.dumps(repo_url.rstrip("/"))
    template = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' data:; connect-src 'none'; frame-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none';">
<title>E2E Autonomous Driving — Knowledge Graph</title>
<style>
  :root {
    --bg: #f5f5f7;
    --bg-dot: rgba(0, 0, 0, 0.055);
    --surface: rgba(255, 255, 255, 0.78);
    --surface-solid: #ffffff;
    --surface-elevated: rgba(255, 255, 255, 0.92);
    --surface-subtle: rgba(0, 0, 0, 0.035);
    --surface-hover: rgba(0, 0, 0, 0.06);
    --border: rgba(0, 0, 0, 0.085);
    --border-strong: rgba(0, 0, 0, 0.14);
    --text: #1d1d1f;
    --text-secondary: #6e6e73;
    --text-tertiary: #86868b;
    --accent: #007aff;
    --accent-hover: #0066d6;
    --accent-soft: rgba(0, 122, 255, 0.11);
    --accent-text: #0066cc;
    --metric-bg: rgba(255, 149, 0, 0.12);
    --metric-text: #b25900;
    --wiki-bg: rgba(175, 82, 222, 0.10);
    --wiki-text: #8944ab;
    --shadow-lg: 0 12px 40px rgba(0, 0, 0, 0.09), 0 1px 3px rgba(0, 0, 0, 0.05);
    --shadow-sm: 0 2px 10px rgba(0, 0, 0, 0.06), 0 0.5px 1px rgba(0, 0, 0, 0.04);
    --seg-bg: rgba(0, 0, 0, 0.06);
    --seg-active: #ffffff;
    --seg-shadow: 0 1px 4px rgba(0, 0, 0, 0.12), 0 0.5px 1px rgba(0, 0, 0, 0.06);
    --canvas-label: #1d1d1f;
    --canvas-halo: rgba(245, 245, 247, 0.92);
    --edge-base: rgba(29, 29, 31, 0.14);
    --edge-dim: rgba(29, 29, 31, 0.045);
    --edge-hi: rgba(0, 122, 255, 0.78);
    --edge-pill-bg: rgba(255, 255, 255, 0.92);
    --edge-pill-text: #3a3a3c;
    --ring: #ffffff;
  }

  [data-theme="dark"] {
    --bg: #0b0b0d;
    --bg-dot: rgba(255, 255, 255, 0.055);
    --surface: rgba(28, 28, 32, 0.76);
    --surface-solid: #1c1c1e;
    --surface-elevated: rgba(38, 38, 42, 0.92);
    --surface-subtle: rgba(255, 255, 255, 0.055);
    --surface-hover: rgba(255, 255, 255, 0.095);
    --border: rgba(255, 255, 255, 0.10);
    --border-strong: rgba(255, 255, 255, 0.18);
    --text: #f5f5f7;
    --text-secondary: #a1a1a6;
    --text-tertiary: #6e6e73;
    --accent: #0a84ff;
    --accent-hover: #409cff;
    --accent-soft: rgba(10, 132, 255, 0.18);
    --accent-text: #64b5ff;
    --metric-bg: rgba(255, 214, 10, 0.14);
    --metric-text: #ffd60a;
    --wiki-bg: rgba(191, 90, 242, 0.16);
    --wiki-text: #da8fff;
    --shadow-lg: 0 18px 48px rgba(0, 0, 0, 0.55), 0 1px 3px rgba(0, 0, 0, 0.35);
    --shadow-sm: 0 4px 16px rgba(0, 0, 0, 0.35);
    --seg-bg: rgba(255, 255, 255, 0.08);
    --seg-active: rgba(255, 255, 255, 0.16);
    --seg-shadow: 0 1px 4px rgba(0, 0, 0, 0.35);
    --canvas-label: #f5f5f7;
    --canvas-halo: rgba(11, 11, 13, 0.88);
    --edge-base: rgba(255, 255, 255, 0.14);
    --edge-dim: rgba(255, 255, 255, 0.045);
    --edge-hi: rgba(10, 132, 255, 0.88);
    --edge-pill-bg: rgba(28, 28, 32, 0.92);
    --edge-pill-text: #d1d1d6;
    --ring: #ffffff;
  }

  * { box-sizing: border-box; -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; }
  html, body {
    margin: 0; height: 100%; width: 100%; overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Inter", system-ui, sans-serif;
    background-color: var(--bg);
    color: var(--text);
    transition: background-color 0.25s ease, color 0.25s ease;
  }

  /* Full-bleed Studio Canvas */
  #canvas-wrap {
    position: fixed; inset: 0;
    background-color: var(--bg);
    background-image: radial-gradient(var(--bg-dot) 1px, transparent 1px);
    background-size: 24px 24px;
    transition: background-color 0.25s ease;
  }
  canvas { width: 100%; height: 100%; display: block; cursor: grab; }
  canvas:active { cursor: grabbing; }

  /* Floating Frosted Glass Surfaces */
  .glass {
    background: var(--surface);
    backdrop-filter: blur(26px) saturate(185%);
    -webkit-backdrop-filter: blur(26px) saturate(185%);
    border: 1px solid var(--border);
    box-shadow: var(--shadow-lg);
  }

  /* Left Floating Inspector */
  #sidebar {
    position: fixed;
    top: 16px; left: 16px; bottom: 16px;
    width: 400px;
    max-width: calc(100vw - 32px);
    border-radius: 20px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    z-index: 20;
    transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.25s ease;
  }
  #sidebar.collapsed {
    transform: translateX(calc(-100% - 24px));
    opacity: 0;
    pointer-events: none;
  }

  .sidebar-top {
    padding: 16px 16px 12px;
    border-bottom: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    gap: 10px;
    flex-shrink: 0;
  }
  .brand-row {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
  }
  .brand-title {
    display: flex; align-items: center; gap: 8px; min-width: 0;
  }
  .brand-title h1 {
    font-size: 14.5px; font-weight: 650; margin: 0; letter-spacing: -0.02em;
    color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }
  .count-badge {
    font-size: 11px; font-weight: 500; color: var(--text-secondary);
    background: var(--surface-subtle); padding: 3px 8px; border-radius: 999px;
    white-space: nowrap; flex-shrink: 0;
  }
  .icon-btn {
    width: 28px; height: 28px; border-radius: 8px; border: none;
    background: transparent; color: var(--text-secondary);
    display: inline-flex; align-items: center; justify-content: center;
    cursor: pointer; font-size: 14px; transition: background 0.15s, color 0.15s;
    flex-shrink: 0;
  }
  .icon-btn:hover { background: var(--surface-hover); color: var(--text); }

  /* Spotlight Search */
  .search-wrap {
    position: relative; display: flex; align-items: center;
  }
  .search-icon {
    position: absolute; left: 11px; color: var(--text-tertiary);
    pointer-events: none; width: 14px; height: 14px;
  }
  #search {
    width: 100%;
    padding: 8px 54px 8px 32px;
    border-radius: 11px;
    border: 1px solid var(--border);
    background: var(--surface-subtle);
    color: var(--text);
    font-size: 13px;
    font-family: inherit;
    outline: none;
    transition: background 0.15s, border-color 0.15s, box-shadow 0.15s;
  }
  #search::placeholder { color: var(--text-tertiary); }
  #search:focus {
    background: var(--surface-solid);
    border-color: var(--accent);
    box-shadow: 0 0 0 3px var(--accent-soft);
  }
  .search-kbd {
    position: absolute; right: 9px;
    font-size: 10.5px; font-weight: 500; color: var(--text-tertiary);
    background: var(--surface-subtle); border: 1px solid var(--border);
    border-radius: 5px; padding: 1px 5px; pointer-events: none;
  }
  .search-clear {
    position: absolute; right: 8px; display: none;
    width: 18px; height: 18px; border-radius: 50%; border: none;
    background: var(--text-tertiary); color: var(--surface-solid);
    font-size: 12px; line-height: 1; cursor: pointer;
    align-items: center; justify-content: center; padding: 0;
  }
  .search-clear.show { display: inline-flex; }

  /* Category Filter Pills */
  .legend {
    display: flex; flex-wrap: wrap; gap: 5px;
  }
  .pill {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 4px 9px; border-radius: 999px;
    background: var(--surface-subtle);
    border: 1px solid transparent;
    font-size: 11.5px; font-weight: 500; color: var(--text);
    cursor: pointer; user-select: none;
    transition: opacity 0.18s ease, background 0.15s ease, transform 0.12s ease, border-color 0.15s ease;
  }
  .pill:hover { background: var(--surface-hover); }
  .pill:active { transform: scale(0.96); }
  .pill.dim { opacity: 0.34; }
  .pill.solo { border-color: var(--border-strong); background: var(--surface-solid); box-shadow: var(--shadow-sm); }
  .dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }

  /* Top-Center Floating Apple Segmented Control */
  #stage-bar {
    position: fixed;
    top: 16px;
    left: calc(50% + 208px);
    transform: translateX(-50%);
    z-index: 15;
    padding: 4px;
    border-radius: 13px;
    display: inline-flex;
    align-items: center;
    gap: 2px;
    transition: left 0.32s cubic-bezier(0.22, 1, 0.36, 1);
  }
  body.sidebar-hidden #stage-bar { left: 50%; }
  .seg-btn {
    border: none; background: transparent; color: var(--text-secondary);
    font-family: inherit; font-size: 12.5px; font-weight: 500;
    padding: 6px 13px; border-radius: 9px; cursor: pointer;
    transition: background 0.18s ease, color 0.18s ease, box-shadow 0.18s ease;
    white-space: nowrap;
  }
  .seg-btn:hover { color: var(--text); }
  .seg-btn.active {
    background: var(--seg-active);
    color: var(--text);
    font-weight: 600;
    box-shadow: var(--seg-shadow);
  }

  /* Top-Left Uncollapse Button (visible only when sidebar collapsed) */
  #openSidebarBtn {
    position: fixed; top: 16px; left: 16px; z-index: 18;
    height: 38px; padding: 0 13px; border-radius: 12px;
    display: none; align-items: center; gap: 7px;
    font-family: inherit; font-size: 12.5px; font-weight: 550; color: var(--text);
    cursor: pointer;
  }
  body.sidebar-hidden #openSidebarBtn { display: inline-flex; }

  /* Top-Right Floating Utility Capsule */
  #canvas-toolbar {
    position: fixed; top: 16px; right: 16px; z-index: 15;
    padding: 4px; border-radius: 13px;
    display: inline-flex; align-items: center; gap: 2px;
  }
  .tool-btn {
    border: none; background: transparent; color: var(--text-secondary);
    font-family: inherit; font-size: 12px; font-weight: 500;
    padding: 6px 10px; border-radius: 9px; cursor: pointer;
    display: inline-flex; align-items: center; gap: 5px;
    transition: background 0.15s, color 0.15s;
  }
  .tool-btn:hover { background: var(--surface-hover); color: var(--text); }
  .tool-sep { width: 1px; height: 16px; background: var(--border); margin: 0 2px; }

  /* Hover Preview Tooltip on Canvas */
  #tooltip {
    position: fixed; z-index: 30; pointer-events: none;
    max-width: 290px; padding: 10px 12px; border-radius: 13px;
    opacity: 0; transform: translateY(4px) scale(0.98);
    transition: opacity 0.14s ease, transform 0.14s ease;
  }
  #tooltip.show { opacity: 1; transform: translateY(0) scale(1); }
  .tt-head { display: flex; align-items: center; gap: 6px; font-size: 10.5px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; color: var(--text-secondary); margin-bottom: 3px; }
  .tt-title { font-size: 13px; font-weight: 600; color: var(--text); line-height: 1.3; margin-bottom: 4px; }
  .tt-sum { font-size: 11.5px; color: var(--text-secondary); line-height: 1.45; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .tt-hint { font-size: 10.5px; color: var(--text-tertiary); margin-top: 5px; }

  /* Inspector Body */
  #details {
    flex: 1;
    overflow-y: auto;
    padding: 14px 16px 20px;
    font-size: 13px;
    line-height: 1.55;
  }
  #details::-webkit-scrollbar { width: 6px; }
  #details::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 999px; }

  .back-btn {
    display: inline-flex; align-items: center; gap: 4px;
    background: none; border: none; color: var(--accent-text);
    padding: 0; margin: 0 0 10px; font-family: inherit;
    font-size: 12.5px; font-weight: 500; cursor: pointer;
  }
  .back-btn:hover { opacity: 0.78; }

  .node-type-badge {
    display: inline-flex; align-items: center; gap: 6px;
    font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;
    color: var(--text-secondary); margin-bottom: 5px;
  }
  .node-title {
    font-size: 17px; font-weight: 700; letter-spacing: -0.02em;
    margin: 0 0 5px; color: var(--text); line-height: 1.3;
  }
  .node-title a { color: inherit; text-decoration: none; }
  .node-title a:hover { color: var(--accent-text); }
  .meta-line { color: var(--text-secondary); font-size: 12px; margin-bottom: 10px; }

  .tags-row { display: flex; flex-wrap: wrap; gap: 5px; margin-bottom: 12px; }
  .tag {
    display: inline-block; background: var(--surface-subtle); color: var(--text-secondary);
    padding: 2px 8px; border-radius: 6px; font-size: 11px; font-weight: 500;
  }

  /* Apple-style Action Bar */
  .source-section {
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    border-radius: 13px;
    padding: 11px 12px;
    margin: 2px 0 14px;
  }
  .source-section-head {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    margin-bottom: 8px;
  }
  .source-label {
    font-size: 10.5px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;
    color: var(--text-secondary);
  }
  .source-domain {
    font-size: 11px; color: var(--text-tertiary);
    text-decoration: none; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  }
  .source-domain:hover { color: var(--accent-text); text-decoration: underline; }
  .links-bar { display: flex; flex-wrap: wrap; gap: 6px; }
  .btn-primary {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 6px 12px; border-radius: 9px;
    background: var(--accent); color: #ffffff;
    border: none; text-decoration: none;
    font-family: inherit; font-size: 12px; font-weight: 600;
    cursor: pointer; transition: background 0.15s, transform 0.1s;
  }
  .btn-primary:hover { background: var(--accent-hover); }
  .btn-primary:active { transform: scale(0.97); }
  .btn-soft {
    display: inline-flex; align-items: center; gap: 4px;
    padding: 6px 10px; border-radius: 9px;
    background: var(--surface-solid); color: var(--text);
    border: 1px solid var(--border); text-decoration: none;
    font-family: inherit; font-size: 12px; font-weight: 500;
    cursor: pointer; transition: background 0.15s, border-color 0.15s;
  }
  .btn-soft:hover { background: var(--surface-hover); border-color: var(--border-strong); }

  .summary-text {
    margin: 0 0 14px;
    color: var(--text);
    font-size: 13.5px;
    line-height: 1.58;
  }

  /* Editorial Notes */
  details.notes {
    margin: 0 0 16px;
    border-top: 1px solid var(--border);
    padding-top: 12px;
  }
  details.notes summary {
    cursor: pointer; color: var(--text-secondary); font-weight: 600; font-size: 11.5px;
    text-transform: uppercase; letter-spacing: 0.05em;
    list-style: none; display: flex; align-items: center; justify-content: space-between;
    user-select: none;
  }
  details.notes summary::-webkit-details-marker { display: none; }
  details.notes summary::after { content: "Show"; font-weight: 500; text-transform: none; letter-spacing: 0; color: var(--accent-text); }
  details.notes[open] summary::after { content: "Hide"; }
  .md-body { margin-top: 10px; color: var(--text); font-size: 13px; line-height: 1.65; }
  .md-body h4 { font-size: 13px; font-weight: 650; color: var(--text); margin: 14px 0 5px; letter-spacing: -0.01em; }
  .md-body h4:first-child { margin-top: 2px; }
  .md-body p { margin: 0 0 9px; color: var(--text-secondary); }
  .md-body ul, .md-body ol { margin: 4px 0 10px; padding-left: 18px; color: var(--text-secondary); }
  .md-body li { margin: 5px 0; }
  .md-body strong { color: var(--text); font-weight: 600; }
  .md-body code {
    background: var(--surface-subtle); color: var(--text);
    padding: 1px 5px; border-radius: 5px;
    font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, monospace; font-size: 11.5px;
  }
  .wiki-jump {
    display: inline-block; background: var(--wiki-bg); color: var(--wiki-text);
    padding: 0 6px; border-radius: 5px; font-size: 12px; font-weight: 500;
    cursor: pointer; text-decoration: none; transition: opacity 0.15s;
  }
  .wiki-jump:hover { opacity: 0.78; }

  /* Connections List (Clean Apple Inset List Style) */
  .conn-section {
    margin-top: 16px;
    padding-top: 12px;
    border-top: 1px solid var(--border);
  }
  .conn-section-title {
    font-size: 11px; font-weight: 650; text-transform: uppercase; letter-spacing: 0.055em;
    color: var(--text-secondary); margin: 0 0 10px;
  }
  .rel-group { margin-bottom: 12px; }
  .rel-label {
    font-size: 11.5px; font-weight: 600; color: var(--text-tertiary); margin: 0 0 5px 2px;
  }
  .rel-card {
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    padding: 9px 10px; margin: 3px 0;
    border-radius: 11px;
    background: transparent;
    cursor: pointer;
    transition: background 0.14s ease;
  }
  .rel-card:hover { background: var(--surface-hover); }
  .rel-card-main { display: flex; align-items: flex-start; gap: 9px; min-width: 0; flex: 1; }
  .rel-card-main .dot { margin-top: 5px; }
  .rel-card-title { font-size: 13px; font-weight: 550; color: var(--text); line-height: 1.35; letter-spacing: -0.01em; }
  .rel-card-sub { font-size: 11.5px; color: var(--text-secondary); margin-top: 2px; }
  .metric-chip {
    display: inline-block; background: var(--metric-bg); color: var(--metric-text);
    border-radius: 5px; padding: 1px 6px; font-size: 10.5px; font-weight: 600; margin: 4px 4px 0 0;
  }
  .ext-mini {
    flex-shrink: 0; font-size: 11.5px; font-weight: 600;
    padding: 4px 9px; border-radius: 7px;
    background: var(--accent-soft); color: var(--accent-text);
    text-decoration: none; white-space: nowrap;
    transition: background 0.14s, color 0.14s;
  }
  .ext-mini:hover { background: var(--accent); color: #ffffff; }

  .empty-hint {
    color: var(--text-secondary); font-size: 12.5px; line-height: 1.5;
    margin-bottom: 12px;
  }
  .kbd-row {
    display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px;
    font-size: 11px; color: var(--text-tertiary);
  }
  .kbd {
    font-family: inherit; font-size: 10.5px; font-weight: 600;
    background: var(--surface-subtle); border: 1px solid var(--border);
    padding: 1px 5px; border-radius: 4px; color: var(--text-secondary);
  }

  /* Responsive: stack stage bar gracefully on narrow viewports */
  @media (max-width: 980px) {
    #sidebar { width: 340px; }
    #stage-bar { left: auto; right: 16px; top: 64px; transform: none; }
  }

  /* Keynote-Style 6-Slide Deck Modal */
  .deck-badge {
    display: inline-flex; align-items: center; gap: 3px;
    font-size: 10.5px; font-weight: 600; padding: 1px 6px; border-radius: 5px;
    background: var(--wiki-bg); color: var(--wiki-text); margin-left: 5px; vertical-align: middle;
  }
  .btn-deck {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 6px 12px; border-radius: 9px;
    background: linear-gradient(135deg, #af52de 0%, #007aff 100%);
    color: #ffffff; border: none; text-decoration: none;
    font-family: inherit; font-size: 12px; font-weight: 600;
    cursor: pointer; transition: opacity 0.15s, transform 0.1s;
  }
  .btn-deck:hover { opacity: 0.92; }
  .btn-deck:active { transform: scale(0.97); }

  #deck-modal {
    position: fixed; inset: 0; z-index: 60;
    background: rgba(0, 0, 0, 0.56);
    backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    display: none; align-items: center; justify-content: center;
    padding: 24px;
  }
  #deck-modal.open { display: flex; }
  .deck-shell {
    width: min(1140px, 96vw);
    height: min(690px, 92vh);
    background: var(--surface-solid);
    border: 1px solid var(--border-strong);
    border-radius: 22px;
    box-shadow: 0 28px 80px rgba(0, 0, 0, 0.42);
    display: flex; flex-direction: column; overflow: hidden;
  }
  .deck-topbar {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 12px 18px;
    border-bottom: 1px solid var(--border);
    background: var(--surface);
    flex-shrink: 0;
  }
  .deck-steps { display: flex; align-items: center; gap: 4px; flex-wrap: wrap; }
  .deck-step-btn {
    border: none; background: transparent; color: var(--text-secondary);
    font-family: inherit; font-size: 12px; font-weight: 500;
    padding: 5px 10px; border-radius: 8px; cursor: pointer;
    transition: background 0.15s, color 0.15s;
  }
  .deck-step-btn:hover { background: var(--surface-hover); color: var(--text); }
  .deck-step-btn.active { background: var(--accent-soft); color: var(--accent-text); font-weight: 650; }
  .deck-actions { display: flex; align-items: center; gap: 8px; flex-shrink: 0; }

  .deck-stage {
    flex: 1; overflow-y: auto; padding: 28px 36px 24px;
    display: flex; flex-direction: column;
  }
  .deck-slide-kicker {
    font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em;
    color: var(--accent-text); margin-bottom: 6px;
  }
  .deck-slide-h {
    font-size: 26px; font-weight: 700; letter-spacing: -0.025em;
    color: var(--text); margin: 0 0 18px; line-height: 1.22;
  }
  .deck-hero-wrap {
    flex: 1; display: flex; flex-direction: column; justify-content: center; max-width: 920px;
  }
  .deck-hero-title {
    font-size: 34px; font-weight: 750; letter-spacing: -0.03em;
    line-height: 1.16; margin: 10px 0 12px; color: var(--text);
  }
  .deck-hero-sub { font-size: 18px; color: var(--text-secondary); line-height: 1.45; margin: 0 0 14px; }
  .deck-hero-authors { font-size: 13.5px; color: var(--text-tertiary); margin-bottom: 26px; }
  .deck-callout {
    background: var(--surface-subtle); border: 1px solid var(--border);
    border-left: 4px solid var(--accent);
    border-radius: 14px; padding: 16px 20px;
  }
  .deck-callout-label {
    font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.07em;
    color: var(--accent-text); margin-bottom: 6px;
  }
  .deck-callout-text { font-size: 18px; font-weight: 600; color: var(--text); line-height: 1.4; }

  .deck-grid-2 {
    display: grid; grid-template-columns: 1fr 1fr; gap: 22px; flex: 1; align-items: start;
  }
  .deck-grid-2.wide-fig { grid-template-columns: 0.92fr 1.08fr; }
  @media (max-width: 820px) { .deck-grid-2, .deck-grid-2.wide-fig { grid-template-columns: 1fr; } }

  .deck-card {
    background: var(--surface-subtle); border: 1px solid var(--border);
    border-radius: 15px; padding: 16px 18px;
  }
  .deck-card + .deck-card { margin-top: 12px; }
  .deck-card h4 {
    font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em;
    margin: 0 0 8px; color: var(--accent-text);
  }
  .deck-card h4.red { color: #ff453a; }
  .deck-card h4.green { color: #30d158; }
  .deck-card h4.purple { color: #bf5af2; }
  .deck-card h4.orange { color: #ff9f0a; }
  .deck-list { margin: 0; padding-left: 18px; color: var(--text); font-size: 14px; line-height: 1.55; }
  .deck-list li { margin: 6px 0; }
  .deck-io { display: flex; flex-direction: column; gap: 6px; margin: 10px 0 12px; font-size: 13.5px; color: var(--text-secondary); }
  .deck-io strong { color: var(--text); }
  .deck-eq {
    margin-top: 14px; padding: 12px 16px; border-radius: 12px;
    background: var(--wiki-bg); color: var(--text);
    border: 1px solid var(--border); border-left: 3px solid var(--accent);
    font-family: "STIX Two Math", "Cambria Math", "Times New Roman", Georgia, serif;
    font-size: 15px; line-height: 1.75; overflow-x: auto; letter-spacing: 0.01em;
  }
  .deck-eq-label {
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif;
    font-size: 10px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
    color: var(--accent); margin-bottom: 4px;
  }
  .deck-eq sub, .deck-eq sup, .deck-list sub, .deck-list sup {
    font-size: 0.74em; line-height: 0; position: relative; vertical-align: baseline;
  }
  .deck-eq sup, .deck-list sup { top: -0.42em; }
  .deck-eq sub, .deck-list sub { bottom: -0.24em; }
  .deck-fig-box {
    background: #ffffff; border: 1px solid var(--border);
    border-radius: 15px; padding: 12px; text-align: center;
  }
  .deck-fig-box img {
    max-width: 100%; max-height: 410px; object-fit: contain; border-radius: 8px;
    cursor: zoom-in; display: block; margin: 0 auto;
  }
  .deck-fig-cap {
    font-size: 11.5px; color: #52525b; margin-top: 8px; line-height: 1.4; text-align: left;
  }

  .deck-table-wrap { overflow-x: auto; margin-top: 12px; border-radius: 12px; border: 1px solid var(--border); }
  .deck-table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  .deck-table th {
    background: var(--surface-hover); color: var(--text); font-weight: 650;
    text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--border-strong);
  }
  .deck-table td {
    padding: 7px 10px; border-bottom: 1px solid var(--border); color: var(--text-secondary);
  }
  .deck-table tr:last-child td { border-bottom: none; }
  .deck-table tr.ours td { color: var(--text); font-weight: 650; background: var(--accent-soft); }

  .deck-footer {
    display: flex; align-items: center; justify-content: space-between;
    padding: 10px 18px; border-top: 1px solid var(--border);
    background: var(--surface); font-size: 12px; color: var(--text-secondary);
    flex-shrink: 0;
  }
  .deck-nav-btns { display: flex; align-items: center; gap: 8px; }
  #img-lightbox {
    position: fixed; inset: 0; z-index: 80; display: none;
    align-items: center; justify-content: center; padding: 24px;
    background: rgba(0, 0, 0, 0.85); cursor: zoom-out;
  }
  #img-lightbox.open { display: flex; }
  #img-lightbox img { max-width: 94vw; max-height: 92vh; border-radius: 12px; background: #ffffff; padding: 10px; }
</style>
</head>
<body>
<div id="canvas-wrap"><canvas id="c"></canvas></div>

<button type="button" id="openSidebarBtn" class="glass" title="Show inspector (H)">☰ Explorer</button>

<aside id="sidebar" class="glass">
  <div class="sidebar-top">
    <div class="brand-row">
      <div class="brand-title">
        <h1>E2E Driving Graph</h1>
        <span class="count-badge" id="countBadge"></span>
      </div>
      <button type="button" class="icon-btn" id="hideSidebarBtn" title="Hide inspector (H)">✕</button>
    </div>
    <div class="search-wrap">
      <svg class="search-icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6">
        <circle cx="7" cy="7" r="4.8"></circle>
        <path d="M10.8 10.8L14 14" stroke-linecap="round"></path>
      </svg>
      <input id="search" placeholder="Search papers, blogs, techniques..." autocomplete="off" />
      <span class="search-kbd" id="searchKbd">⌘K</span>
      <button type="button" class="search-clear" id="searchClear" title="Clear search">×</button>
    </div>
    <div class="legend" id="legend"></div>
  </div>
  <div id="details"></div>
</aside>

<nav id="stage-bar" class="glass" aria-label="Training stage filter">
  <button type="button" class="seg-btn active" data-stage="">All</button>
  <button type="button" class="seg-btn" data-stage="pre-training">Pre-training</button>
  <button type="button" class="seg-btn" data-stage="mid-training">Mid-training</button>
  <button type="button" class="seg-btn" data-stage="post-training">Post-training</button>
  <button type="button" class="seg-btn" data-stage="full-stack">Full-stack</button>
</nav>

<div id="canvas-toolbar" class="glass">
  <button type="button" class="tool-btn" id="zoomOutBtn" title="Zoom out">−</button>
  <button type="button" class="tool-btn" id="zoomInBtn" title="Zoom in">+</button>
  <div class="tool-sep"></div>
  <button type="button" class="tool-btn" id="fitBtn" title="Fit visible nodes (F)">Fit</button>
  <button type="button" class="tool-btn" id="resetBtn" title="Reset all filters (R)">Reset</button>
  <div class="tool-sep"></div>
  <button type="button" class="tool-btn" id="themeBtn" title="Toggle light / dark mode">◐</button>
</div>

<div id="tooltip" class="glass"></div>

<div id="deck-modal" role="dialog" aria-modal="true" aria-label="6-Slide Paper Brief">
  <div class="deck-shell">
    <div class="deck-topbar">
      <div class="deck-steps" id="deckSteps"></div>
      <div class="deck-actions">
        <a class="btn-soft" id="deckPptxLink" download style="display:none">↓ .pptx</a>
        <a class="btn-soft" id="deckSrcLink" target="_blank" rel="noopener noreferrer" style="display:none">Paper ↗</a>
        <button type="button" class="icon-btn" id="deckCloseBtn" title="Close (Esc)">✕</button>
      </div>
    </div>
    <div class="deck-stage" id="deckStage"></div>
    <div class="deck-footer">
      <span id="deckFooterTitle"></span>
      <div class="deck-nav-btns">
        <span style="color:var(--text-tertiary);margin-right:6px">← / → keys</span>
        <button type="button" class="btn-soft" id="deckPrevBtn">‹ Prev</button>
        <span id="deckCounter" style="min-width:44px;text-align:center;font-weight:600">1 / 6</span>
        <button type="button" class="btn-primary" id="deckNextBtn">Next ›</button>
      </div>
    </div>
  </div>
</div>
<div id="img-lightbox"><img id="lightboxImg" alt="Zoomed figure" /></div>

<script>
const GRAPH = __GRAPH_PAYLOAD__;
const REPO_URL = __REPO_URL__;

// Theme initialization (respects macOS/browser preference, persisted in localStorage)
const savedTheme = (() => { try { return localStorage.getItem("e2e-ad-kg-theme"); } catch { return null; } })();
const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
let currentTheme = savedTheme || (prefersDark ? "dark" : "light");
document.documentElement.setAttribute("data-theme", currentTheme);

const PALETTE = {
  light: {
    paper: "#007aff",
    blog: "#ff9500",
    technique: "#af52de",
    practice: "#34c759",
    benchmark: "#d99b00",
    failure_mode: "#ff3b30",
    org: "#8e8e93"
  },
  dark: {
    paper: "#0a84ff",
    blog: "#ff9f0a",
    technique: "#bf5af2",
    practice: "#30d158",
    benchmark: "#ffd60a",
    failure_mode: "#ff453a",
    org: "#98989d"
  }
};
function nodeColor(type) {
  return (PALETTE[currentTheme] || PALETTE.dark)[type] || "#8e8e93";
}
function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

const TYPE_LABELS = {
  paper: "Paper",
  blog: "Blog",
  technique: "Technique",
  practice: "Practice",
  benchmark: "Benchmark",
  failure_mode: "Failure Mode",
  org: "Org"
};
const TYPE_LONG = {
  paper: "Research Paper",
  blog: "Engineering Blog",
  technique: "Technique",
  practice: "Engineering Practice",
  benchmark: "Benchmark",
  failure_mode: "Failure Mode",
  org: "Organization"
};
const OUT_EDGE_LABELS = {
  builds_on: "Builds On",
  uses_technique: "Uses Technique",
  addresses_failure_mode: "Addresses Failure Mode",
  evaluated_on: "Evaluated On",
  compares_against: "Compares Against",
  contradicts: "Critiques / Contradicts",
  documents_practice: "Documents Practice",
  implements_practice: "Implements Practice",
  distills_from: "Distills From",
  authored_by_org: "Organization",
  related_to: "Related To"
};
const IN_EDGE_LABELS = {
  builds_on: "Extended By",
  uses_technique: "Used In",
  addresses_failure_mode: "Mitigated / Analyzed By",
  evaluated_on: "Models Evaluated Here",
  compares_against: "Compared Against By",
  contradicts: "Critiqued By",
  documents_practice: "Documented In",
  implements_practice: "Implemented By",
  distills_from: "Distilled Into",
  authored_by_org: "Work From This Org",
  related_to: "Related To"
};
const SHORT_EDGE_LABELS = {
  builds_on: "builds on",
  uses_technique: "uses",
  addresses_failure_mode: "addresses",
  evaluated_on: "eval on",
  compares_against: "vs",
  contradicts: "critiques",
  documents_practice: "documents",
  implements_practice: "implements",
  distills_from: "distills",
  authored_by_org: "by",
  related_to: "related"
};

const ALL_TYPES = Object.keys(TYPE_LABELS);
const enabledTypes = new Set(ALL_TYPES);
let activeStage = "";

const canvas = document.getElementById("c");
const ctx = canvas.getContext("2d");
const tooltip = document.getElementById("tooltip");
const sidebar = document.getElementById("sidebar");
const searchInput = document.getElementById("search");
const searchClear = document.getElementById("searchClear");
const searchKbd = document.getElementById("searchKbd");

let W = 0, H = 0, camX = 0, camY = 0, zoom = 1;
function resize() {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  W = canvas.width = window.innerWidth * dpr;
  H = canvas.height = window.innerHeight * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
window.addEventListener("resize", resize);
resize();

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
}
function safeHttpUrl(u) {
  if (!u || typeof u !== "string") return "";
  const trimmed = u.trim();
  return /^https?:\/\/[^\s]+$/i.test(trimmed) ? trimmed : "";
}
function sourceUrl(n) {
  if (n.url) return safeHttpUrl(n.url);
  if (n.arxiv_id && /^[0-9]{4}\.[0-9]{4,5}(v\d+)?$/i.test(String(n.arxiv_id).trim())) {
    return "https://arxiv.org/abs/" + String(n.arxiv_id).trim();
  }
  return "";
}
function noteUrl(n) {
  if (!n.path) return "";
  if (REPO_URL) {
    const safeBase = safeHttpUrl(REPO_URL);
    return safeBase ? (safeBase + "/" + n.path) : "";
  }
  return "../" + n.path;
}
function assetUrl(relPath) {
  if (!relPath || relPath.includes("..")) return "";
  return REPO_URL ? ("./" + relPath) : ("../" + relPath);
}
function pptxUrl(slug) {
  return REPO_URL ? ("./pptx/" + slug + ".pptx") : ("./pptx/" + slug + ".pptx");
}
function shortDomain(url) {
  try { return new URL(url).hostname.replace(/^www\./, ""); } catch { return url; }
}
function viewportCenterOffset() {
  if (sidebar.classList.contains("collapsed") || window.innerWidth < 760) return 0;
  return (sidebar.offsetWidth + 24) / 2;
}

const nodes = GRAPH.nodes.map((n, i) => {
  const angle = (i / Math.max(1, GRAPH.nodes.length)) * Math.PI * 2;
  const r = 190 + (i % 4) * 55;
  return { ...n, x: Math.cos(angle) * r, y: Math.sin(angle) * r, vx: 0, vy: 0, deg: 0 };
});
const nodeById = Object.fromEntries(nodes.map(n => [n.id, n]));
const nodeBySlug = Object.fromEntries(nodes.map(n => [n.id.split("/")[1], n]));
const edges = GRAPH.edges.map(e => {
  const s = nodeById[e.source], t = nodeById[e.target];
  if (s) s.deg++;
  if (t) t.deg++;
  return { ...e, s, t };
}).filter(e => e.s && e.t);

// Legend (click to toggle, double-click to isolate / restore all)
const legend = document.getElementById("legend");
const legendPills = {};
function syncLegendUI() {
  const isSolo = enabledTypes.size === 1;
  for (const [t, pill] of Object.entries(legendPills)) {
    const on = enabledTypes.has(t);
    pill.classList.toggle("dim", !on);
    pill.classList.toggle("solo", isSolo && on);
    const dot = pill.querySelector(".dot");
    if (dot) dot.style.background = nodeColor(t);
  }
}
for (const type of ALL_TYPES) {
  const el = document.createElement("div");
  el.className = "pill";
  el.title = "Click to toggle · Double-click to isolate";
  el.innerHTML = `<span class="dot" style="background:${nodeColor(type)}"></span>${TYPE_LABELS[type]}`;
  let clickTimer = null;
  el.addEventListener("click", () => {
    clearTimeout(clickTimer);
    clickTimer = setTimeout(() => {
      if (enabledTypes.has(type)) enabledTypes.delete(type); else enabledTypes.add(type);
      syncLegendUI();
      applyFilters(false, true);
    }, 180);
  });
  el.addEventListener("dblclick", ev => {
    ev.preventDefault();
    clearTimeout(clickTimer);
    const alreadySolo = enabledTypes.size === 1 && enabledTypes.has(type);
    enabledTypes.clear();
    if (alreadySolo) {
      for (const t of ALL_TYPES) enabledTypes.add(t);
    } else {
      enabledTypes.add(type);
    }
    syncLegendUI();
    applyFilters(true, true);
  });
  legend.appendChild(el);
  legendPills[type] = el;
}

// Markdown renderer for notes
function renderWikiChip(slug) {
  const target = nodeBySlug[slug];
  const label = target ? target.title.split(":")[0] : slug;
  const idAttr = target ? esc(target.id) : "";
  return `<a class="wiki-jump" data-jump="${idAttr}" title="${esc(target ? target.title : slug)}">${esc(label)}</a>`;
}
function renderInlineMd(text) {
  let s = esc(text);
  s = s.replace(/`\[\[([a-z0-9-]+)\]\]`/gi, (_, slug) => renderWikiChip(slug));
  s = s.replace(/\[\[([a-z0-9-]+)\]\]/gi, (_, slug) => renderWikiChip(slug));
  s = s.replace(/`([^`]+)`/g, "<code>$1</code>");
  s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  s = s.replace(/\*([^*]+)\*/g, "<em>$1</em>");
  return s;
}
function renderMarkdown(md) {
  if (!md) return "";
  const cleaned = md.replace(/\n##\s+Graph Links[\s\S]*$/i, "").trim();
  const lines = cleaned.split(/\r?\n/);
  const out = [];
  let inUl = false, inOl = false;
  const closeLists = () => {
    if (inUl) { out.push("</ul>"); inUl = false; }
    if (inOl) { out.push("</ol>"); inOl = false; }
  };
  for (const raw of lines) {
    const line = raw.trim();
    if (!line) { closeLists(); continue; }
    const hMatch = line.match(/^#{2,4}\s+(.*)$/);
    if (hMatch) { closeLists(); out.push(`<h4>${renderInlineMd(hMatch[1])}</h4>`); continue; }
    const ulMatch = line.match(/^[-*]\s+(.*)$/);
    if (ulMatch) {
      if (inOl) { out.push("</ol>"); inOl = false; }
      if (!inUl) { out.push("<ul>"); inUl = true; }
      out.push(`<li>${renderInlineMd(ulMatch[1])}</li>`);
      continue;
    }
    const olMatch = line.match(/^\d+\.\s+(.*)$/);
    if (olMatch) {
      if (inUl) { out.push("</ul>"); inUl = false; }
      if (!inOl) { out.push("<ol>"); inOl = true; }
      out.push(`<li>${renderInlineMd(olMatch[1])}</li>`);
      continue;
    }
    closeLists();
    out.push(`<p>${renderInlineMd(line)}</p>`);
  }
  closeLists();
  return out.join("");
}

let selected = null, hovered = null, dragging = null, panning = false;
let didDrag = false, downX = 0, downY = 0, lastX = 0, lastY = 0;
let visibleIds = new Set(nodes.map(n => n.id));
let targetCamX = 0, targetCamY = 0, targetZoom = 1, animatingCamera = false;
let simAlpha = 1.0;

function matchesSearch(n, q) {
  if (!q) return true;
  const hay = [
    n.id, n.title, n.venue || "", n.summary || "",
    ...(n.stage || []), ...(n.paradigm || []), ...(n.eng_area || []), ...(n.tags || [])
  ].join(" ").toLowerCase();
  return hay.includes(q);
}

function conferenceVenue(n) {
  const v = String(n.venue || "").trim();
  if (!v || /^arxiv\b/i.test(v)) return "";
  return v;
}

function recomputeVisibility() {
  const st = activeStage;
  const q = searchInput.value.trim().toLowerCase();
  searchClear.classList.toggle("show", Boolean(q));
  searchKbd.style.display = q ? "none" : "inline";
  const next = new Set();

  if (!st) {
    for (const n of nodes) {
      if (enabledTypes.has(n.type) && matchesSearch(n, q)) next.add(n.id);
    }
  } else {
    const core = new Set();
    for (const n of nodes) {
      if (!enabledTypes.has(n.type)) continue;
      if (n.stage && n.stage.includes(st) && matchesSearch(n, q)) {
        core.add(n.id);
        next.add(n.id);
      }
    }
    for (const e of edges) {
      const sIn = core.has(e.source), tIn = core.has(e.target);
      if (sIn && (!e.t.stage || !e.t.stage.length) && enabledTypes.has(e.t.type) && matchesSearch(e.t, q)) {
        next.add(e.target);
      }
      if (tIn && (!e.s.stage || !e.s.stage.length) && enabledTypes.has(e.s.type) && matchesSearch(e.s, q)) {
        next.add(e.source);
      }
    }
  }

  visibleIds = next;
  const badge = document.getElementById("countBadge");
  badge.textContent = visibleIds.size === nodes.length
    ? `${nodes.length} nodes`
    : `${visibleIds.size} of ${nodes.length}`;
}

function visible(n) { return visibleIds.has(n.id); }

function relayoutVisible() {
  const vis = nodes.filter(n => visibleIds.has(n.id));
  const count = vis.length;
  if (!count) return;
  const baseR = count <= 4 ? 95 : Math.min(235, 85 + count * 6.2);
  vis.forEach((n, i) => {
    const angle = (i / count) * Math.PI * 2 - Math.PI / 2;
    const r = count === 1 ? 0 : baseR * (0.76 + (i % 3) * 0.18);
    n.x = Math.cos(angle) * r;
    n.y = Math.sin(angle) * r;
    n.vx = 0;
    n.vy = 0;
  });
  simAlpha = 1.0;
}

function fitView(instant = false) {
  const vis = nodes.filter(n => visibleIds.has(n.id));
  const xOff = viewportCenterOffset();
  const availW = Math.max(320, window.innerWidth - xOff * 2);
  const availH = Math.max(320, window.innerHeight - 100);
  if (!vis.length) {
    targetCamX = 0; targetCamY = 0; targetZoom = 1;
  } else if (vis.length === 1) {
    targetCamX = -vis[0].x; targetCamY = -vis[0].y; targetZoom = 1.25;
  } else {
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    for (const n of vis) {
      if (n.x < minX) minX = n.x;
      if (n.x > maxX) maxX = n.x;
      if (n.y < minY) minY = n.y;
      if (n.y > maxY) maxY = n.y;
    }
    const cx = (minX + maxX) / 2;
    const cy = (minY + maxY) / 2;
    const spanX = Math.max(200, (maxX - minX) + 190);
    const spanY = Math.max(200, (maxY - minY) + 150);
    targetCamX = -cx;
    targetCamY = -cy;
    targetZoom = Math.max(0.48, Math.min(1.38, Math.min(availW / spanX, availH / spanY) * 0.86));
  }
  if (instant) {
    camX = targetCamX; camY = targetCamY; zoom = targetZoom;
    animatingCamera = false;
  } else {
    animatingCamera = true;
  }
}

function focusNodeOnCanvas(n) {
  if (!n) return;
  targetCamX = -n.x;
  targetCamY = -n.y;
  targetZoom = Math.max(zoom, 1.02);
  animatingCamera = true;
}

function applyFilters(resetSelection = true, doRelayout = true) {
  recomputeVisibility();
  if (resetSelection || (selected && !visibleIds.has(selected.id))) {
    selected = null;
  }
  if (doRelayout) relayoutVisible();
  fitView(false);
  if (selected) showDetails(selected, false);
  else renderFilteredList();
}

function resetAll() {
  searchInput.value = "";
  activeStage = "";
  document.querySelectorAll(".seg-btn").forEach(b => b.classList.toggle("active", b.dataset.stage === ""));
  for (const t of ALL_TYPES) enabledTypes.add(t);
  syncLegendUI();
  selected = null;
  applyFilters(true, true);
}

function screenToWorld(sx, sy) {
  const cx = window.innerWidth / 2 + viewportCenterOffset();
  const cy = window.innerHeight / 2;
  return [(sx - cx) / zoom - camX, (sy - cy) / zoom - camY];
}

function formatPayloadChips(p) {
  if (!p || !Object.keys(p).length) return "";
  const m = p.metrics || p;
  return Object.entries(m)
    .map(([k, v]) => `<span class="metric-chip">${esc(k)}: ${esc(v)}</span>`)
    .join("");
}

function renderEdgeGroups(edgeList, isOutgoing) {
  if (!edgeList.length) return "";
  const labelMap = isOutgoing ? OUT_EDGE_LABELS : IN_EDGE_LABELS;
  const grouped = {};
  for (const e of edgeList) {
    if (!grouped[e.type]) grouped[e.type] = [];
    grouped[e.type].push(e);
  }
  return Object.entries(grouped).map(([etype, list]) => {
    const cards = list.map(e => {
      const other = isOutgoing ? e.t : e.s;
      const otherUrl = sourceUrl(other);
      const subBits = [TYPE_LONG[other.type] || other.type, other.date].filter(Boolean).join(" · ");
      const extBtn = otherUrl
        ? `<a class="ext-mini" href="${esc(otherUrl)}" target="_blank" rel="noopener noreferrer" onclick="event.stopPropagation()" title="Open ${esc(otherUrl)}">Open ↗</a>`
        : "";
      return `
        <div class="rel-card" data-jump="${esc(other.id)}">
          <div class="rel-card-main">
            <span class="dot" style="background:${nodeColor(other.type)}"></span>
            <div style="min-width:0">
              <div class="rel-card-title">${esc(other.title)}</div>
              <div class="rel-card-sub">${esc(subBits)}</div>
              <div>${formatPayloadChips(e.payload)}</div>
            </div>
          </div>
          ${extBtn}
        </div>`;
    }).join("");
    return `<div class="rel-group"><div class="rel-label">${esc(labelMap[etype] || etype)}</div>${cards}</div>`;
  }).join("");
}

function bindInteractiveLinks(container) {
  container.querySelectorAll("[data-jump]").forEach(el => {
    el.addEventListener("click", ev => {
      const id = el.getAttribute("data-jump");
      if (id && nodeById[id]) {
        ev.preventDefault();
        showDetails(nodeById[id], true);
      }
    });
  });
  container.querySelectorAll("[data-open-deck]").forEach(btn => {
    btn.addEventListener("click", () => {
      const id = btn.getAttribute("data-open-deck");
      if (id && nodeById[id] && nodeById[id].deck) openDeck(nodeById[id]);
    });
  });
  container.querySelectorAll("[data-copy-url]").forEach(btn => {
    btn.addEventListener("click", () => {
      const url = btn.getAttribute("data-copy-url");
      if (navigator.clipboard) {
        navigator.clipboard.writeText(url).then(() => {
          const old = btn.textContent;
          btn.textContent = "Copied ✓";
          setTimeout(() => { btn.textContent = old; }, 1300);
        });
      }
    });
  });
}

function renderFilteredList() {
  const st = activeStage;
  const q = searchInput.value.trim();
  const isFiltered = Boolean(st || q || enabledTypes.size < ALL_TYPES.length);

  const typeRank = { paper: 0, blog: 1, technique: 2, practice: 3, failure_mode: 4, benchmark: 5, org: 6 };
  const listNodes = nodes
    .filter(n => visibleIds.has(n.id) && (isFiltered || n.type === "paper" || n.type === "blog"))
    .sort((a, b) => {
      if (typeRank[a.type] !== typeRank[b.type]) return typeRank[a.type] - typeRank[b.type];
      return (b.date || "").localeCompare(a.date || "") || a.title.localeCompare(b.title);
    });

  const heading = isFiltered
    ? `Matching (${listNodes.length})${st ? " · " + st : ""}`
    : `Papers & Blogs (${listNodes.length})`;

  const cards = listNodes.length
    ? listNodes.map(n => {
        const url = sourceUrl(n);
        const venueOrType = conferenceVenue(n) || TYPE_LABELS[n.type];
        const subBits = [venueOrType, n.date, ...(n.stage || [])].filter(Boolean).join(" · ");
        return `
          <div class="rel-card" data-jump="${esc(n.id)}">
            <div class="rel-card-main">
              <span class="dot" style="background:${nodeColor(n.type)}"></span>
              <div style="min-width:0">
                <div class="rel-card-title">${esc(n.title)}${n.deck ? '<span class="deck-badge">6-Slide</span>' : ''}</div>
                <div class="rel-card-sub">${esc(subBits)}</div>
              </div>
            </div>
            ${url ? `<a class="ext-mini" href="${esc(url)}" target="_blank" rel="noopener noreferrer" onclick="event.stopPropagation()">Open ↗</a>` : ""}
          </div>`;
      }).join("")
    : `<div class="empty-hint">No matching nodes. Press <strong>Reset</strong> or clear your search to view the full graph.</div>`;

  const el = document.getElementById("details");
  el.innerHTML = `
    <div class="conn-section-title">${heading}</div>
    ${cards}
    <div class="kbd-row">
      <span><span class="kbd">⌘K</span> Search</span>
      <span><span class="kbd">2× click</span> Open source / Solo pill</span>
      <span><span class="kbd">F</span> Fit</span>
      <span><span class="kbd">H</span> Inspector</span>
    </div>
  `;
  bindInteractiveLinks(el);
}

function showDetails(n, panToNode = false) {
  selected = n;
  if (panToNode && visibleIds.has(n.id)) focusNodeOnCanvas(n);

  const outE = edges.filter(e => e.source === n.id);
  const inE = edges.filter(e => e.target === n.id);
  const conf = conferenceVenue(n);
  const confPill = conf
    ? `<span class="tag" style="background:var(--accent-soft);color:var(--accent-text);font-weight:600">${esc(conf)}</span>`
    : (n.arxiv_id ? `<span class="tag">arXiv:${esc(n.arxiv_id)}</span>` : "");
  const tags = confPill + [...(n.stage || []), ...(n.paradigm || []), ...(n.eng_area || [])].map(t => `<span class="tag">${esc(t)}</span>`).join("");
  const src = sourceUrl(n);
  const titleHtml = src
    ? `<a href="${esc(src)}" target="_blank" rel="noopener noreferrer">${esc(n.title)}</a>`
    : esc(n.title);

  let sourceBoxHtml = "";
  if (src) {
    const primaryLabel = n.type === "paper" ? "Read Paper ↗" : (n.type === "blog" ? "Read Blog ↗" : "Visit Source ↗");
    const btns = [];
    if (n.deck) {
      btns.push(`<button type="button" class="btn-deck" data-open-deck="${esc(n.id)}">▶ 6-Slide Brief</button>`);
    }
    btns.push(`<a class="btn-primary" href="${esc(src)}" target="_blank" rel="noopener noreferrer">${primaryLabel}</a>`);
    if (n.arxiv_id) {
      btns.push(`<a class="btn-soft" href="https://arxiv.org/pdf/${esc(n.arxiv_id)}" target="_blank" rel="noopener noreferrer">PDF ↗</a>`);
    }
    if (n.code_url && safeHttpUrl(n.code_url)) {
      btns.push(`<a class="btn-soft" href="${esc(safeHttpUrl(n.code_url))}" target="_blank" rel="noopener noreferrer">Code ↗</a>`);
    }
    btns.push(`<button type="button" class="btn-soft" data-copy-url="${esc(src)}">Copy URL</button>`);
    if (n.path) {
      btns.push(`<a class="btn-soft" href="${esc(noteUrl(n))}" target="_blank" rel="noopener noreferrer">${REPO_URL ? "GitHub Note ↗" : "Note"}</a>`);
    }
    sourceBoxHtml = `
      <div class="source-section">
        <div class="source-section-head">
          <span class="source-label">Source</span>
          <a class="source-domain" href="${esc(src)}" target="_blank" rel="noopener noreferrer">${esc(shortDomain(src))}</a>
        </div>
        <div class="links-bar">${btns.join("")}</div>
      </div>`;
  } else {
    const linkedSources = [];
    const seenSrc = new Set();
    for (const e of [...inE, ...outE]) {
      const other = e.source === n.id ? e.t : e.s;
      const u = sourceUrl(other);
      if (u && (other.type === "paper" || other.type === "blog") && !seenSrc.has(other.id)) {
        seenSrc.add(other.id);
        linkedSources.push({ node: other, url: u });
      }
    }
    const refLinks = linkedSources.map(item =>
      `<a class="btn-primary" href="${esc(item.url)}" target="_blank" rel="noopener noreferrer">${esc(item.node.id.split("/")[1])} ↗</a>`
    );
    if (n.path) {
      refLinks.push(`<a class="btn-soft" href="${esc(noteUrl(n))}" target="_blank" rel="noopener noreferrer">${REPO_URL ? "GitHub Note ↗" : "Local Note"}</a>`);
    }
    sourceBoxHtml = `
      <div class="source-section">
        <div class="source-section-head">
          <span class="source-label">${linkedSources.length ? "Primary Sources" : "Concept Note"}</span>
        </div>
        <div class="links-bar">${refLinks.join("")}</div>
      </div>`;
  }

  // Prefer accepted conference venue over arXiv preprint tag
  const venueLabel = conf || n.venue || (n.arxiv_id ? "arXiv:" + n.arxiv_id : "");
  const metaBits = [venueLabel, n.date].filter(Boolean).join(" · ");
  const renderedMd = renderMarkdown(n.body);
  const notesHtml = renderedMd
    ? `<details class="notes" open><summary>Notes & Key Takeaways</summary><div class="md-body">${renderedMd}</div></details>`
    : "";

  const outHtml = outE.length
    ? `<div class="conn-section"><div class="conn-section-title">References & Uses (${outE.length})</div>${renderEdgeGroups(outE, true)}</div>`
    : "";
  const inHtml = inE.length
    ? `<div class="conn-section"><div class="conn-section-title">Referenced By (${inE.length})</div>${renderEdgeGroups(inE, false)}</div>`
    : "";

  const el = document.getElementById("details");
  el.innerHTML = `
    <button type="button" class="back-btn" id="backToListBtn">‹ Back to list</button>
    <div class="node-type-badge"><span class="dot" style="background:${nodeColor(n.type)}"></span>${esc(TYPE_LONG[n.type] || n.type)}</div>
    <h2 class="node-title">${titleHtml}</h2>
    ${metaBits ? `<div class="meta-line">${esc(metaBits)}</div>` : ""}
    ${tags ? `<div class="tags-row">${tags}</div>` : ""}
    ${sourceBoxHtml}
    <p class="summary-text">${esc(n.summary || "")}</p>
    ${notesHtml}
    ${outHtml}
    ${inHtml}
  `;
  el.scrollTop = 0;
  document.getElementById("backToListBtn").onclick = () => {
    selected = null;
    renderFilteredList();
  };
  bindInteractiveLinks(el);
}

function hitNode(clientX, clientY) {
  const rect = canvas.getBoundingClientRect();
  const [wx, wy] = screenToWorld(clientX - rect.left, clientY - rect.top);
  return nodes.find(n => visible(n) && Math.hypot(n.x - wx, n.y - wy) < 12 + Math.min(n.deg, 10));
}

function updateTooltip(n, clientX, clientY) {
  if (!n || dragging || panning) {
    tooltip.classList.remove("show");
    return;
  }
  const src = sourceUrl(n);
  const headVenue = conferenceVenue(n) || (TYPE_LONG[n.type] || n.type);
  tooltip.innerHTML = `
    <div class="tt-head"><span class="dot" style="background:${nodeColor(n.type)}"></span>${esc(headVenue)}${n.date ? " · " + esc(n.date) : ""}</div>
    <div class="tt-title">${esc(n.title)}</div>
    ${n.summary ? `<div class="tt-sum">${esc(n.summary)}</div>` : ""}
    <div class="tt-hint">Click to inspect${src ? " · Double-click to open source ↗" : ""}</div>
  `;
  const pad = 16;
  let tx = clientX + 16;
  let ty = clientY + 16;
  if (tx + 300 > window.innerWidth) tx = clientX - 306;
  if (ty + 140 > window.innerHeight) ty = clientY - 130;
  tooltip.style.left = Math.max(pad, tx) + "px";
  tooltip.style.top = Math.max(pad, ty) + "px";
  tooltip.classList.add("show");
}

canvas.addEventListener("mousedown", e => {
  animatingCamera = false;
  didDrag = false;
  downX = e.clientX; downY = e.clientY;
  const hit = hitNode(e.clientX, e.clientY);
  if (hit) {
    dragging = hit;
    simAlpha = Math.max(simAlpha, 0.35);
    tooltip.classList.remove("show");
    showDetails(hit, false);
  } else {
    panning = true; lastX = e.clientX; lastY = e.clientY;
  }
});
canvas.addEventListener("dblclick", e => {
  const hit = hitNode(e.clientX, e.clientY);
  if (hit) {
    const src = sourceUrl(hit);
    if (src) window.open(src, "_blank", "noopener,noreferrer");
  }
});
window.addEventListener("mousemove", e => {
  if (dragging) {
    didDrag = true;
    const rect = canvas.getBoundingClientRect();
    const [wx, wy] = screenToWorld(e.clientX - rect.left, e.clientY - rect.top);
    dragging.x = wx; dragging.y = wy; dragging.vx = 0; dragging.vy = 0;
    simAlpha = Math.max(simAlpha, 0.25);
  } else if (panning) {
    if (Math.hypot(e.clientX - downX, e.clientY - downY) > 4) didDrag = true;
    camX += (e.clientX - lastX) / zoom; camY += (e.clientY - lastY) / zoom;
    lastX = e.clientX; lastY = e.clientY;
  } else if (e.target === canvas) {
    const hit = hitNode(e.clientX, e.clientY);
    hovered = hit || null;
    canvas.style.cursor = hit ? "pointer" : "grab";
    updateTooltip(hovered, e.clientX, e.clientY);
  } else {
    hovered = null;
    tooltip.classList.remove("show");
  }
});
window.addEventListener("mouseup", e => {
  if (panning && !didDrag && e.target === canvas && selected) {
    selected = null;
    renderFilteredList();
  }
  dragging = null; panning = false;
});
canvas.addEventListener("wheel", e => {
  e.preventDefault();
  animatingCamera = false;
  zoom = Math.max(0.3, Math.min(3.2, zoom * (e.deltaY < 0 ? 1.09 : 0.92)));
}, { passive: false });

// Segmented stage control
document.querySelectorAll(".seg-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    activeStage = btn.dataset.stage || "";
    document.querySelectorAll(".seg-btn").forEach(b => b.classList.toggle("active", b === btn));
    applyFilters(true, true);
  });
});

// Search controls
searchInput.addEventListener("input", () => applyFilters(true, true));
searchClear.addEventListener("click", () => {
  searchInput.value = "";
  searchInput.focus();
  applyFilters(true, true);
});

// Toolbar controls
document.getElementById("zoomInBtn").addEventListener("click", () => {
  targetCamX = camX; targetCamY = camY; targetZoom = Math.min(3.2, zoom * 1.22); animatingCamera = true;
});
document.getElementById("zoomOutBtn").addEventListener("click", () => {
  targetCamX = camX; targetCamY = camY; targetZoom = Math.max(0.3, zoom * 0.82); animatingCamera = true;
});
document.getElementById("fitBtn").addEventListener("click", () => fitView(false));
document.getElementById("resetBtn").addEventListener("click", () => resetAll());
document.getElementById("themeBtn").addEventListener("click", () => {
  currentTheme = currentTheme === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", currentTheme);
  try { localStorage.setItem("e2e-ad-kg-theme", currentTheme); } catch {}
  syncLegendUI();
  if (selected) showDetails(selected, false); else renderFilteredList();
});

function toggleSidebar(collapse) {
  const next = typeof collapse === "boolean" ? collapse : !sidebar.classList.contains("collapsed");
  sidebar.classList.toggle("collapsed", next);
  document.body.classList.toggle("sidebar-hidden", next);
  setTimeout(() => fitView(false), 60);
}
document.getElementById("hideSidebarBtn").addEventListener("click", () => toggleSidebar(true));
document.getElementById("openSidebarBtn").addEventListener("click", () => toggleSidebar(false));

// Keynote-Style 6-Slide Deck Viewer
const deckModal = document.getElementById("deck-modal");
const deckStepsEl = document.getElementById("deckSteps");
const deckStageEl = document.getElementById("deckStage");
const deckCounterEl = document.getElementById("deckCounter");
const deckFooterTitleEl = document.getElementById("deckFooterTitle");
const deckPptxLink = document.getElementById("deckPptxLink");
const deckSrcLink = document.getElementById("deckSrcLink");
const lightbox = document.getElementById("img-lightbox");
const lightboxImg = document.getElementById("lightboxImg");
const SLIDE_NAMES = ["1 · Title", "2 · Motivation", "3 · Method", "4 · Details", "5 · Experiments", "6 · Takeaways"];
let activeDeckNode = null, activeSlideIdx = 0;

function renderFigHtml(fig) {
  if (!fig || !fig.path) return "";
  const url = assetUrl(fig.path);
  if (!url) return "";
  return `<div class="deck-fig-box"><img src="${esc(url)}" alt="${esc(fig.caption || 'Paper figure')}" data-zoom-img="${esc(url)}" />${fig.caption ? `<div class="deck-fig-cap">${esc(fig.caption)}</div>` : ""}</div>`;
}

const MATH_GREEK = {
  alpha: "α", beta: "β", gamma: "γ", delta: "δ", epsilon: "ε", eps: "ε",
  zeta: "ζ", eta: "η", theta: "θ", iota: "ι", kappa: "κ", lambda: "λ",
  mu: "μ", nu: "ν", xi: "ξ", pi: "π", rho: "ρ", sigma: "σ", tau: "τ",
  phi: "φ", chi: "χ", psi: "ψ", omega: "ω",
  Gamma: "Γ", Delta: "Δ", Theta: "Θ", Lambda: "Λ", Xi: "Ξ",
  Pi: "Π", Sigma: "Σ", Phi: "Φ", Psi: "Ψ", Omega: "Ω",
};
const MATH_GREEK_RE = new RegExp("(?<![A-Za-z])(" + Object.keys(MATH_GREEK).sort((a,b) => b.length - a.length).join("|") + ")(?![A-Za-z])", "g");
const MATH_ACCENTS = { hat: "\u0302", bar: "\u0304", tilde: "\u0303", dot: "\u0307" };
const MATH_ACCENT_RE = /(?<![A-Za-z])([A-Za-z]+|[α-ωΑ-Ω])_(hat|bar|tilde|dot)(?![A-Za-z])/g;

function normalizeMathSymbols(expr, fullEq) {
  let s = String(expr || "");
  s = s.replace(/\\mathbb\{E\}/g, "𝔼").replace(/\\mathbb\{R\}/g, "ℝ").replace(/\\mathcal\{N\}/g, "𝒩")
       .replace(/\\mathcal\{([A-Za-z])\}/g, "$1").replace(/\\(?:text|mathrm|operatorname)\{([^}]*)\}/g, "$1")
       .replace(/\\(hat|bar|tilde|dot)\{([^}]+)\}/g, "$2_$1").replace(/\\frac\{([^}]+)\}\{([^}]+)\}/g, "($1) / ($2)")
       .replace(/\\sum/g, "∑").replace(/\\prod/g, "∏").replace(/\\sqrt/g, "√")
       .replace(/\\leq|\\le/g, "≤").replace(/\\geq|\\ge/g, "≥").replace(/\\neq/g, "≠")
       .replace(/\\approx/g, "≈").replace(/\\sim/g, "∼").replace(/\\in/g, "∈")
       .replace(/\\cup/g, "∪").replace(/\\cap/g, "∩").replace(/\\rightarrow|\\to/g, "→")
       .replace(/\\leftarrow/g, "←").replace(/\\times/g, "×").replace(/\\cdot/g, "·").replace(/\\Vert|\\\|/g, "‖");
  s = s.replace(/<->/g, "↔").replace(/->/g, "→").replace(/<-/g, "←")
       .replace(/<=/g, "≤").replace(/>=/g, "≥").replace(/!=/g, "≠").replace(/\|\|/g, "‖")
       .replace(/\bsqrt\(/g, "√(").replace(/\bsum(?=[_\s(])/g, "∑").replace(/\bprod(?=[_\s(])/g, "∏");
  if (fullEq) {
    s = s.replace(/\s+\*\s+/g, " · ").replace(/(?<=[A-Za-z0-9α-ωΑ-Ω)\]])\*(?=[A-Za-z0-9α-ωΑ-Ω(\[])/g, " · ")
         .replace(/\s+in\s+/g, " ∈ ").replace(/\s+U\s+/g, " ∪ ")
         .replace(/(?<![A-Za-z0-9_])~\s*/g, " ∼ ").replace(/\s+-\s+/g, " − ")
         .replace(/(?<![A-Za-z])E(?=\[|_\{)/g, "𝔼").replace(/(?<=[=\s])N\(/g, "𝒩(");
  }
  s = s.replace(MATH_GREEK_RE, (_, g) => MATH_GREEK[g]);
  s = s.replace(MATH_ACCENT_RE, (_, base, acc) => base.length === 1 ? (base + MATH_ACCENTS[acc]) : `${acc}(${base})`);
  return s;
}

function formatMathHtml(expr, fullEq = true) {
  const s = normalizeMathSymbols(expr, fullEq);
  let out = "";
  let buf = "";
  const flush = () => { if (buf) { out += esc(buf); buf = ""; } };
  const n = s.length;
  let i = 0;
  while (i < n) {
    const ch = s[i];
    if (ch === "*" && i > 0 && /[A-Za-zα-ωΑ-Ω]/.test(s[i - 1]) && (i + 1 === n || !/[A-Za-z0-9]/.test(s[i + 1]))) {
      flush();
      out += "<sup>∗</sup>";
      i++;
      continue;
    }
    if ((ch === "_" || ch === "^") && i + 1 < n && !/[\s)\]}]/.test(s[i + 1])) {
      if (!fullEq && ch === "_" && /[a-z]{4,}$/.test(buf)) {
        buf += ch; i++; continue;
      }
      flush();
      const tag = ch === "_" ? "sub" : "sup";
      let grp = "";
      let j = i + 1;
      if (s[j] === "{") {
        let depth = 1; j++;
        const start = j;
        while (j < n && depth > 0) { if (s[j] === "{") depth++; else if (s[j] === "}") depth--; j++; }
        grp = s.slice(start, j - 1);
      } else if (s[j] === "*") {
        grp = "∗"; j++;
      } else {
        const m = s.slice(j).match(/^([+-]?[A-Za-z0-9α-ωΑ-Ω]+(?:[:\-][A-Za-z0-9α-ωΑ-Ω]+)*)/);
        if (m) { grp = m[1]; j += m[1].length; }
        else if (s[j] === "(" && s.indexOf(")", j + 1) !== -1 && s.indexOf(")", j + 1) - j <= 8) {
          const end = s.indexOf(")", j + 1); grp = s.slice(j, end + 1); j = end + 1;
        } else { grp = s[j]; j++; }
      }
      const grpClean = normalizeMathSymbols(grp, true).replace(/[{}]/g, "");
      if (grpClean) out += `<${tag}>${esc(grpClean)}</${tag}>`;
      i = j;
      continue;
    }
    buf += ch;
    i++;
  }
  flush();
  return out;
}

function renderListHtml(items, withMath = false) {
  if (!items || !items.length) return "";
  return `<ul class="deck-list">${items.map(x => `<li>${withMath ? formatMathHtml(x, false) : esc(x)}</li>`).join("")}</ul>`;
}

function renderDeckSlide() {
  if (!activeDeckNode || !activeDeckNode.deck) return;
  const s = activeDeckNode.deck.slides;
  const i = activeSlideIdx;
  deckCounterEl.textContent = `${i + 1} / 6`;
  document.getElementById("deckPrevBtn").disabled = i === 0;
  document.getElementById("deckNextBtn").textContent = i === 5 ? "Done" : "Next ›";
  deckStepsEl.querySelectorAll(".deck-step-btn").forEach((b, idx) => b.classList.toggle("active", idx === i));

  let html = "";
  if (i === 0) {
    const d = s.title || {};
    html = `
      <div class="deck-hero-wrap">
        <div class="deck-slide-kicker">${esc(d.venue || conferenceVenue(activeDeckNode) || "Research Brief")}</div>
        <h2 class="deck-hero-title">${esc(d.title || activeDeckNode.title)}</h2>
        <p class="deck-hero-sub">${esc(d.subtitle || activeDeckNode.summary || "")}</p>
        ${d.authors ? `<div class="deck-hero-authors">${esc(d.authors)}</div>` : ""}
        <div class="deck-callout">
          <div class="deck-callout-label">Guiding Question</div>
          <div class="deck-callout-text">${esc(d.guiding_question || "")}</div>
        </div>
      </div>`;
  } else if (i === 1) {
    const d = s.motivation || {};
    const figHtml = renderFigHtml(d.figure);
    const bodyCol = `
      <div>
        <div class="deck-card"><h4>Why This Problem Matters</h4>${renderListHtml(d.why_important)}</div>
        <div class="deck-card"><h4 class="red">Where Prior Work Breaks</h4>${renderListHtml(d.prior_limitations)}</div>
        <div class="deck-card"><h4 class="green">What's Different Here</h4>${renderListHtml(d.key_difference)}</div>
      </div>`;
    html = `<div class="deck-slide-kicker">Slide 2 · Motivation</div><h2 class="deck-slide-h">Why It Matters & Core Shift</h2>`
      + (figHtml ? `<div class="deck-grid-2">${bodyCol}${figHtml}</div>` : bodyCol);
  } else if (i === 2) {
    const d = s.method_overview || {};
    const figHtml = renderFigHtml(d.figure);
    const bodyCol = `
      <div class="deck-card">
        <h4>Architecture & I/O</h4>
        <p style="margin:0 0 8px;font-size:14.5px;font-weight:600;color:var(--text)">${esc(d.one_liner || "")}</p>
        <div class="deck-io">
          <div><strong>Input:</strong> ${esc(d.inputs || "")}</div>
          <div><strong>Output:</strong> ${esc(d.outputs || "")}</div>
        </div>
        ${renderListHtml(d.modules, true)}
      </div>`;
    const eqBlock = d.core_equation
      ? `<div class="deck-eq"><div class="deck-eq-label">Core Formulation</div>${formatMathHtml(d.core_equation, true)}</div>`
      : "";
    html = `<div class="deck-slide-kicker">Slide 3 · Method Overview</div><h2 class="deck-slide-h">End-to-End Architecture</h2>`
      + (figHtml ? `<div class="deck-grid-2 wide-fig">${bodyCol}${figHtml}</div>` : bodyCol)
      + eqBlock;
  } else if (i === 3) {
    const d = s.method_details || {};
    const figHtml = renderFigHtml(d.figure);
    const bodyCol = `
      <div>
        <div class="deck-card"><h4>Core Mechanism</h4>${renderListHtml(d.key_mechanism, true)}</div>
        <div class="deck-card"><h4 class="purple">Pre / Mid / Post-Training Stages</h4>${renderListHtml(d.training_stages, true)}</div>
        ${d.losses && d.losses.length ? `<div class="deck-card"><h4 class="orange">Losses & Supervision</h4>${renderListHtml(d.losses, true)}</div>` : ""}
      </div>`;
    html = `<div class="deck-slide-kicker">Slide 4 · Method Details & Training</div><h2 class="deck-slide-h">How It Works Under the Hood</h2>`
      + (figHtml ? `<div class="deck-grid-2">${bodyCol}${figHtml}</div>` : bodyCol);
  } else if (i === 4) {
    const d = s.experiments || {};
    const figHtml = renderFigHtml(d.figure);
    const bmPills = (d.benchmarks || []).map(b => `<span class="tag">${esc(b)}</span>`).join(" ");
    let tableHtml = "";
    if (d.table && d.table.headers && d.table.rows) {
      const ths = d.table.headers.map(h => `<th>${esc(h)}</th>`).join("");
      const trs = d.table.rows.map((r, rIdx) => {
        const isOurs = rIdx === d.table.rows.length - 1 || /ours|proposed/i.test(String(r[0] || ""));
        return `<tr class="${isOurs ? "ours" : ""}">${r.map(c => `<td>${esc(c)}</td>`).join("")}</tr>`;
      }).join("");
      tableHtml = `
        <div class="deck-table-wrap">
          <table class="deck-table"><thead><tr>${ths}</tr></thead><tbody>${trs}</tbody></table>
        </div>
        ${d.table.caption ? `<div style="font-size:11.5px;color:var(--text-tertiary);margin-top:5px">${esc(d.table.caption)}</div>` : ""}`;
    }
    const bodyCol = `
      <div>
        <div class="deck-card">
          <h4>Experimental Insights</h4>
          ${bmPills ? `<div style="margin-bottom:8px">${bmPills}</div>` : ""}
          ${renderListHtml(d.key_insights)}
        </div>
        ${tableHtml}
      </div>`;
    html = `<div class="deck-slide-kicker">Slide 5 · Experiments & Ablations</div><h2 class="deck-slide-h">Quantitative & Qualitative Proof</h2>`
      + (figHtml ? `<div class="deck-grid-2">${bodyCol}${figHtml}</div>` : bodyCol);
  } else {
    const d = s.takeaways || {};
    html = `
      <div class="deck-slide-kicker">Slide 6 · Synthesis</div>
      <h2 class="deck-slide-h">Strengths, Limitations & Discussion</h2>
      <div class="deck-grid-2" style="margin-bottom:16px">
        <div class="deck-card"><h4 class="green">Key Takeaways & Strengths</h4>${renderListHtml(d.strengths)}</div>
        <div class="deck-card"><h4 class="red">Limitations & Open Risks</h4>${renderListHtml(d.limitations)}</div>
      </div>
      ${d.engineering_verdict ? `<div class="deck-card" style="margin-bottom:14px"><h4>Production & Engineering Verdict</h4><p style="margin:0;font-size:14px;color:var(--text);line-height:1.5">${esc(d.engineering_verdict)}</p></div>` : ""}
      <div class="deck-callout">
        <div class="deck-callout-label">Discussion Question</div>
        <div class="deck-callout-text" style="font-size:16px">${esc(d.discussion_question || "")}</div>
      </div>`;
  }

  deckStageEl.innerHTML = html;
  deckStageEl.scrollTop = 0;
  deckStageEl.querySelectorAll("[data-zoom-img]").forEach(img => {
    img.addEventListener("click", () => {
      lightboxImg.src = img.getAttribute("data-zoom-img");
      lightbox.classList.add("open");
    });
  });
}

function openDeck(n) {
  activeDeckNode = n;
  activeSlideIdx = 0;
  deckStepsEl.innerHTML = SLIDE_NAMES.map((lbl, idx) =>
    `<button type="button" class="deck-step-btn" data-slide-idx="${idx}">${lbl}</button>`
  ).join("");
  deckStepsEl.querySelectorAll(".deck-step-btn").forEach(b => {
    b.addEventListener("click", () => { activeSlideIdx = Number(b.dataset.slideIdx); renderDeckSlide(); });
  });
  const slug = n.id.split("/")[1];
  deckPptxLink.href = pptxUrl(slug);
  deckPptxLink.style.display = "inline-flex";
  const src = sourceUrl(n);
  if (src) { deckSrcLink.href = src; deckSrcLink.style.display = "inline-flex"; }
  else { deckSrcLink.style.display = "none"; }
  deckFooterTitleEl.textContent = (conferenceVenue(n) ? conferenceVenue(n) + " · " : "") + n.title;
  renderDeckSlide();
  deckModal.classList.add("open");
}

function closeDeck() {
  deckModal.classList.remove("open");
  lightbox.classList.remove("open");
  activeDeckNode = null;
}

document.getElementById("deckCloseBtn").addEventListener("click", closeDeck);
deckModal.addEventListener("click", e => { if (e.target === deckModal) closeDeck(); });
lightbox.addEventListener("click", () => lightbox.classList.remove("open"));
document.getElementById("deckPrevBtn").addEventListener("click", () => {
  if (activeSlideIdx > 0) { activeSlideIdx--; renderDeckSlide(); }
});
document.getElementById("deckNextBtn").addEventListener("click", () => {
  if (activeSlideIdx < 5) { activeSlideIdx++; renderDeckSlide(); } else { closeDeck(); }
});

// Keyboard shortcuts
window.addEventListener("keydown", e => {
  if (deckModal.classList.contains("open")) {
    if (e.key === "Escape") {
      if (lightbox.classList.contains("open")) lightbox.classList.remove("open");
      else closeDeck();
    } else if (e.key === "ArrowRight" || e.key === " ") {
      e.preventDefault();
      if (activeSlideIdx < 5) { activeSlideIdx++; renderDeckSlide(); }
    } else if (e.key === "ArrowLeft") {
      e.preventDefault();
      if (activeSlideIdx > 0) { activeSlideIdx--; renderDeckSlide(); }
    } else if (/^[1-6]$/.test(e.key)) {
      activeSlideIdx = Number(e.key) - 1;
      renderDeckSlide();
    }
    return;
  }
  const inInput = document.activeElement === searchInput;
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
    e.preventDefault();
    if (sidebar.classList.contains("collapsed")) toggleSidebar(false);
    searchInput.focus();
    searchInput.select();
    return;
  }
  if (e.key === "Escape") {
    if (inInput && searchInput.value) {
      searchInput.value = "";
      applyFilters(true, true);
    } else if (inInput) {
      searchInput.blur();
    } else if (selected) {
      selected = null;
      renderFilteredList();
    }
    return;
  }
  if (inInput) return;
  if (e.key === "/") {
    e.preventDefault();
    if (sidebar.classList.contains("collapsed")) toggleSidebar(false);
    searchInput.focus();
  } else if (e.key.toLowerCase() === "f") {
    fitView(false);
  } else if (e.key.toLowerCase() === "r") {
    resetAll();
  } else if (e.key.toLowerCase() === "h") {
    toggleSidebar();
  }
});

recomputeVisibility();
relayoutVisible();
fitView(true);
renderFilteredList();

function drawCurvedEdge(s, t, hi, label) {
  const mx = (s.x + t.x) / 2;
  const my = (s.y + t.y) / 2;
  const dx = t.x - s.x, dy = t.y - s.y;
  const len = Math.hypot(dx, dy) || 1;
  const curve = Math.min(26, len * 0.1);
  const cx = mx - (dy / len) * curve;
  const cy = my + (dx / len) * curve;

  ctx.beginPath();
  ctx.moveTo(s.x, s.y);
  ctx.quadraticCurveTo(cx, cy, t.x, t.y);
  ctx.stroke();

  if (hi) {
    // Subtle directional arrowhead near target node edge
    const tr = 7 + Math.min(t.deg, 10) * 0.8 + 4;
    const ang = Math.atan2(t.y - cy, t.x - cx);
    const ax = t.x - Math.cos(ang) * tr;
    const ay = t.y - Math.sin(ang) * tr;
    const head = 6;
    ctx.fillStyle = ctx.strokeStyle;
    ctx.beginPath();
    ctx.moveTo(ax, ay);
    ctx.lineTo(ax - Math.cos(ang - 0.42) * head, ay - Math.sin(ang - 0.42) * head);
    ctx.lineTo(ax - Math.cos(ang + 0.42) * head, ay - Math.sin(ang + 0.42) * head);
    ctx.closePath();
    ctx.fill();

    if (label) {
      const lx = 0.25 * s.x + 0.5 * cx + 0.25 * t.x;
      const ly = 0.25 * s.y + 0.5 * cy + 0.25 * t.y;
      ctx.font = "500 9.5px -apple-system, BlinkMacSystemFont, sans-serif";
      const tw = ctx.measureText(label).width;
      ctx.fillStyle = cssVar("--edge-pill-bg");
      ctx.beginPath();
      ctx.roundRect(lx - tw / 2 - 5, ly - 7.5, tw + 10, 15, 5);
      ctx.fill();
      ctx.fillStyle = cssVar("--edge-pill-text");
      ctx.textAlign = "center";
      ctx.fillText(label, lx, ly + 3);
      ctx.textAlign = "left";
    }
  }
}

function tick() {
  if (animatingCamera) {
    camX += (targetCamX - camX) * 0.14;
    camY += (targetCamY - camY) * 0.14;
    zoom += (targetZoom - zoom) * 0.14;
    if (
      Math.abs(targetCamX - camX) < 0.4 &&
      Math.abs(targetCamY - camY) < 0.4 &&
      Math.abs(targetZoom - zoom) < 0.004
    ) {
      camX = targetCamX; camY = targetCamY; zoom = targetZoom;
      animatingCamera = false;
    }
  }

  // Smooth cooling force layout (settles gracefully without endless jitter)
  if (simAlpha > 0.004 || dragging) {
    const k = Math.max(simAlpha, dragging ? 0.18 : 0);
    for (let i = 0; i < nodes.length; i++) {
      const a = nodes[i];
      if (!visible(a)) continue;
      a.vx += -a.x * 0.0014 * k; a.vy += -a.y * 0.0014 * k;
      for (let j = i + 1; j < nodes.length; j++) {
        const b = nodes[j];
        if (!visible(b)) continue;
        let dx = a.x - b.x, dy = a.y - b.y;
        let d2 = dx * dx + dy * dy + 1;
        let f = (2800 / d2) * 0.08 * k;
        a.vx += dx * f; a.vy += dy * f;
        b.vx -= dx * f; b.vy -= dy * f;
      }
    }
    for (const e of edges) {
      if (!visible(e.s) || !visible(e.t)) continue;
      const dx = e.t.x - e.s.x, dy = e.t.y - e.s.y;
      const d = Math.hypot(dx, dy) || 1;
      const f = (d - 135) * 0.0065 * k;
      const fx = (dx / d) * f, fy = (dy / d) * f;
      e.s.vx += fx; e.s.vy += fy; e.t.vx -= fx; e.t.vy -= fy;
    }
    for (const n of nodes) {
      if (n === dragging) continue;
      n.vx *= 0.82; n.vy *= 0.82;
      n.x += n.vx; n.y += n.vy;
    }
    simAlpha *= 0.988;
  }

  const cw = window.innerWidth, ch = window.innerHeight;
  ctx.clearRect(0, 0, cw, ch);
  ctx.save();
  ctx.translate(cw / 2 + viewportCenterOffset(), ch / 2);
  ctx.scale(zoom, zoom);
  ctx.translate(camX, camY);

  const focusNode = selected || hovered;
  const neighborIds = new Set();
  if (focusNode) {
    neighborIds.add(focusNode.id);
    for (const e of edges) {
      if (e.source === focusNode.id) neighborIds.add(e.target);
      if (e.target === focusNode.id) neighborIds.add(e.source);
    }
  }

  const edgeBase = cssVar("--edge-base");
  const edgeDim = cssVar("--edge-dim");
  const edgeHi = cssVar("--edge-hi");
  const haloColor = cssVar("--canvas-halo");
  const labelColor = cssVar("--canvas-label");
  const ringColor = cssVar("--ring");

  // Draw non-highlighted edges first, then highlighted edges on top
  const hiEdges = [];
  for (const e of edges) {
    if (!visible(e.s) || !visible(e.t)) continue;
    const hi = focusNode && (e.source === focusNode.id || e.target === focusNode.id);
    if (hi) { hiEdges.push(e); continue; }
    ctx.strokeStyle = focusNode ? edgeDim : edgeBase;
    ctx.lineWidth = 1;
    drawCurvedEdge(e.s, e.t, false, "");
  }
  for (const e of hiEdges) {
    ctx.strokeStyle = edgeHi;
    ctx.lineWidth = 1.75;
    drawCurvedEdge(e.s, e.t, true, selected ? (SHORT_EDGE_LABELS[e.type] || "") : "");
  }

  for (const n of nodes) {
    if (!visible(n)) continue;
    const dimmed = focusNode && !neighborIds.has(n.id);
    const isFocused = (selected && selected.id === n.id) || (hovered && hovered.id === n.id);
    const r = 6.5 + Math.min(n.deg, 10) * 0.78 + (isFocused ? 1.5 : 0);
    const col = nodeColor(n.type);

    ctx.globalAlpha = dimmed ? 0.2 : 1;

    if (isFocused) {
      ctx.save();
      ctx.beginPath();
      ctx.arc(n.x, n.y, r + 5, 0, Math.PI * 2);
      ctx.fillStyle = col;
      ctx.globalAlpha = 0.2;
      ctx.fill();
      ctx.restore();
      ctx.globalAlpha = 1;
    }

    ctx.fillStyle = col;
    ctx.beginPath();
    ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = isFocused ? ringColor : haloColor;
    ctx.lineWidth = isFocused ? 2.2 : 1.5;
    ctx.stroke();

    ctx.font = (isFocused ? "600 " : "500 ") + "11px -apple-system, BlinkMacSystemFont, sans-serif";
    const label = n.id.split("/")[1];
    ctx.strokeStyle = haloColor;
    ctx.lineWidth = 3.5;
    ctx.lineJoin = "round";
    ctx.strokeText(label, n.x + r + 6, n.y + 3.8);
    ctx.fillStyle = labelColor;
    ctx.fillText(label, n.x + r + 6, n.y + 3.8);
  }
  ctx.globalAlpha = 1;
  ctx.restore();
  requestAnimationFrame(tick);
}
tick();
</script>
</body>
</html>
"""
    return template.replace("__GRAPH_PAYLOAD__", payload).replace("__REPO_URL__", repo_url_json)


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="E2E Autonomous Driving Knowledge Graph CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate", help="Validate schema and edge integrity")
    p_val.add_argument("--strict", action="store_true", help="Also warn on orphans and missing summaries")

    p_build = sub.add_parser("build", help="Compile Markdown nodes into SQLite, graph.json, INDEX.md, and graph.html")
    p_build.add_argument("--repo-url", default="", help="Optional GitHub blob base URL (e.g. https://github.com/user/repo/blob/main) for Note links")
    sub.add_parser("stats", help="Show graph counts and top hubs")

    p_search = sub.add_parser("search", help="Full-text search across nodes")
    p_search.add_argument("query")
    p_search.add_argument("--type")
    p_search.add_argument("--limit", type=int, default=15)

    p_query = sub.add_parser("query", help="Structured metadata filter")
    p_query.add_argument("--type")
    p_query.add_argument("--stage")
    p_query.add_argument("--paradigm")
    p_query.add_argument("--eng-area", dest="eng_area")
    p_query.add_argument("--org")
    p_query.add_argument("--status")
    p_query.add_argument("--tag")
    p_query.add_argument("--json", action="store_true")

    p_show = sub.add_parser("show", help="Show a single node and its incoming/outgoing edges")
    p_show.add_argument("node_id")

    p_lin = sub.add_parser("lineage", help="Trace builds_on / distills_from lineage")
    p_lin.add_argument("node_id")
    p_lin.add_argument("--depth", type=int, default=4)
    p_lin.add_argument("--direction", choices=["both", "up", "down"], default="both")

    p_nbr = sub.add_parser("neighbors", help="Explore multi-hop neighborhood")
    p_nbr.add_argument("node_id")
    p_nbr.add_argument("--hops", type=int, default=2)
    p_nbr.add_argument("--edge-type", dest="edge_type")

    p_path = sub.add_parser("path", help="Shortest path between two nodes")
    p_path.add_argument("source")
    p_path.add_argument("target")

    p_bm = sub.add_parser("benchmark", help="Leaderboard/matrix for a benchmark")
    p_bm.add_argument("benchmark_id")

    sub.add_parser("gaps", help="Surface knowledge gaps and unmitigated failure modes")

    p_new = sub.add_parser("new", help="Scaffold a new node file")
    p_new.add_argument("type")
    p_new.add_argument("slug")
    p_new.add_argument("--title", required=True)
    p_new.add_argument("--force", action="store_true")

    p_viz = sub.add_parser("viz", help="Export offline interactive HTML graph explorer")
    p_viz.add_argument("--out", default="")
    p_viz.add_argument("--stage", default="")
    p_viz.add_argument("--type", default="")
    p_viz.add_argument("--repo-url", default="", help="Optional GitHub blob base URL for Note links")

    args = parser.parse_args(argv)
    root = kg_root()

    if args.cmd == "validate":
        errors, warnings = validate_graph(root, strict=args.strict)
        for w in warnings:
            print(f"WARN  {w}")
        for e in errors:
            print(f"ERROR {e}", file=sys.stderr)
        if errors:
            print(f"\nValidation FAILED ({len(errors)} error(s), {len(warnings)} warning(s)).", file=sys.stderr)
            sys.exit(1)
        print(f"Validation PASSED (0 errors, {len(warnings)} warning(s)).")
    elif args.cmd == "build":
        stats = build_graph(root, repo_url=args.repo_url)
        print(f"Built graph: {stats['total_nodes']} nodes, {stats['total_edges']} edges -> built/graph.db, built/graph.json, built/INDEX.md, built/graph.html")
    elif args.cmd == "stats":
        cmd_stats(root, args)
    elif args.cmd == "search":
        cmd_search(root, args)
    elif args.cmd == "query":
        cmd_query(root, args)
    elif args.cmd == "show":
        cmd_show(root, args)
    elif args.cmd == "lineage":
        cmd_lineage(root, args)
    elif args.cmd == "neighbors":
        cmd_neighbors(root, args)
    elif args.cmd == "path":
        cmd_path(root, args)
    elif args.cmd == "benchmark":
        cmd_benchmark(root, args)
    elif args.cmd == "gaps":
        cmd_gaps(root, args)
    elif args.cmd == "new":
        cmd_new(root, args)
    elif args.cmd == "viz":
        cmd_viz(root, args)


if __name__ == "__main__":
    main()
