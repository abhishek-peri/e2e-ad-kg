# End-to-End Autonomous Driving Knowledge Graph (`e2e-ad-kg`)

A Git-backed, **Markdown-first + Compiled SQLite/Graph** knowledge graph tracking **Pre-training**, **Mid-training**, and **Post-training** research papers alongside **Engineering Blogs & Production Practices** for End-to-End Autonomous Driving.

- **Zero external dependencies**: Runs on stock Python 3.10+ (`sqlite3` with FTS5 + built-in YAML parser).
- **Agent-native + MCP Server**: Ships with a zero-dependency stdio **Model Context Protocol (MCP)** server (`scripts/mcp_server.py` exposing 11 tools + 3 resources), `.agents/skills/e2e-ad-kg/SKILL.md`, a 1-read `built/INDEX.md` map, strict schema validation, and a structured CLI (`scripts/kg.py`).
- **6-Slide Visual Briefs + `.pptx` Export**: Every paper and engineering blog includes an interactive Apple Keynote-style 6-slide brief (`decks/*.json`) and editable 16:9 PowerPoint export (`scripts/export_pptx.py`).
- **Obsidian-compatible**: Every node in `nodes/` is standard Markdown with YAML frontmatter and `[[wikilinks]]`.
- **Interactive web explorer**: Self-contained HTML5 graph explorer (`built/graph.html`) ready for offline use or free GitHub Pages hosting.

## Connect via MCP (Antigravity, Claude Code, Cursor, Gemini CLI)

Add the following to your agent's MCP config (for Antigravity: `~/.gemini/config/mcp_config.json`; see `mcp_config.example.json`):

```json
{
  "mcpServers": {
    "e2e-ad-kg": {
      "command": "python3",
      "args": ["/ABSOLUTE/PATH/TO/e2e-ad-kg/scripts/mcp_server.py"]
    }
  }
}
```

Available MCP tools: `kg_overview`, `kg_search`, `kg_query`, `kg_get_node`, `kg_get_deck` (6-slide visual brief), `kg_neighbors`, `kg_lineage`, `kg_shortest_path`, `kg_benchmark`, `kg_gaps`, and `kg_validate_and_rebuild`. Resources: `kg://index`, `kg://ontology`, `kg://deck-schema`.

## Quick Start (Local)

```bash
# Validate schema & edge integrity
python3 scripts/kg.py validate --strict

# Compile Markdown -> SQLite (FTS5), graph.json, INDEX.md, and graph.html
python3 scripts/kg.py build

# Explore from the CLI
python3 scripts/kg.py stats
python3 scripts/kg.py query --type paper --stage post-training
python3 scripts/kg.py lineage paper/diffusiondrive
python3 scripts/kg.py benchmark navsim
python3 scripts/kg.py gaps

# Harvest new papers (arXiv + Semantic Scholar) & AV engineering blogs
python3 scripts/harvest.py --days 14
```

## Free Hosting & Weekly Auto-Updates on GitHub

This repo includes two GitHub Actions workflows under `.github/workflows/`:

1. **`deploy.yml`** — On every push to `main`, runs unit tests + `kg.py validate --strict`, compiles `graph.html` (with `GitHub Note ↗` links pointing directly to your repo's Markdown files), and deploys to **GitHub Pages**.
2. **`weekly-harvest.yml`** — Runs every Monday at 14:00 UTC (or manually via the **Actions** tab), harvests new deduplicated papers & AV engineering blogs into `inbox/triage.md`, optionally runs **zero-trust Gemini auto-curation** (`scripts/auto_ingest.py`) when `GEMINI_API_KEY` is configured as a repo secret, validates all drafted nodes with `kg.py validate --strict`, and opens a ready-to-merge Pull Request.

### Optional: Enable Hands-Free Gemini Auto-Curation

Create a **dedicated** Gemini API key in Google AI Studio (with a spending/quota limit) and store it encrypted in GitHub Actions Secrets:

```bash
gh secret set GEMINI_API_KEY --repo abhishek-peri/e2e-ad-kg
```

`weekly-harvest.yml` never triggers on `pull_request` events, passes the key strictly via the `x-goog-api-key` header, and validates every generated node against `schema/ontology.json`, verified harvester URLs, and the prompt-injection scanner before opening a PR.

### One-Time GitHub Setup (~2 minutes)

```bash
cd e2e-ad-kg
git init -b main
git add .
git commit -m "Initial E2E Autonomous Driving Knowledge Graph"
# Create a GitHub repo (e.g. e2e-ad-kg), then:
git remote add origin https://github.com/<your-username>/e2e-ad-kg.git
git push -u origin main
```

Then in your GitHub repository settings:
1. **Enable GitHub Pages**: `Settings → Pages → Build and deployment → Source: GitHub Actions`.
   Your live explorer will be published at `https://<your-username>.github.io/e2e-ad-kg/` (and raw JSON at `/graph.json`).
2. **Allow Weekly Harvest PRs**: `Settings → Actions → General → Workflow permissions → Read and write permissions` + check **Allow GitHub Actions to create and approve pull requests**.

*(Want a private hosted site instead of public GitHub Pages? Connect your private GitHub repo to **Cloudflare Pages** with build command `python3 scripts/kg.py build && mkdir -p _site && cp built/graph.html _site/index.html && cp built/graph.json _site/graph.json` and output directory `_site`.)*
