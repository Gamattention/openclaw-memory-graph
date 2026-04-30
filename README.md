<div align="center">

# 🧠 openclaw-memory-graph

**See what your OpenClaw agent remembers.**

Parses `MEMORY.md` and `memory/*.md` from an [OpenClaw](https://openclaw.ai) workspace and
renders an **interactive knowledge graph** — entities, relations, dates, projects, people,
all laid out and searchable in a single standalone HTML file.

```bash
pipx install openclaw-memory-graph
clawgraph render --workspace ~/.openclaw/workspace --out graph.html
open graph.html
```

![demo](docs/demo.gif)

</div>

---

## Why

OpenClaw agents store their long-term memory as **plain Markdown** files.
That's great for portability — and terrible for "what does my AI actually know?".

`clawgraph` parses those files (no LLM required, fully offline) and gives you a
**map** of your agent's mind:

- 🗓  **Dates** – every YYYY-MM-DD becomes a timeline anchor
- 👤 **People** – @mentions and "Name:" patterns
- 📦 **Projects** – `projects/xyz` paths and `owner/repo` slugs
- ⚙️  **Tech** – known terms (vLLM, Python, Slurm, Kubernetes, …)
- 🔗 **URLs** – bookmarks your agent saved
- ☑️  **TODOs** – `- [ ]` items from daily notes
- 📑 **Sections** – hierarchical structure preserved

Relations are inferred from section co-occurrence, temporal anchoring, and parent-child nesting.

## Install

```bash
pipx install openclaw-memory-graph      # recommended
# or
pip install openclaw-memory-graph
```

Zero runtime dependencies. The HTML viewer uses [vis-network](https://visjs.github.io/vis-network/) via CDN.

## Usage

```bash
# Render to HTML (opens in any browser)
clawgraph render --workspace ~/.openclaw/workspace --out graph.html

# Export raw graph data
clawgraph render --workspace . --out graph.json

# Print stats only
clawgraph stats --workspace ~/.openclaw/workspace
```

Example output:

```
✔ wrote graph.html
  workspace: /home/you/.openclaw/workspace
  files:     27
  nodes:     312 (section=41, tech=78, project=29, date=22, person=12, url=130)
  edges:     1,447
```

## In the viewer

- Nodes are colored by type, sized by how often they appear
- Drag, zoom, hover for details
- Top-right **search box** filters nodes live
- Physics layout auto-stabilizes in ~3 seconds

## Privacy

Everything runs **locally and offline** (except loading `vis-network` JS from unpkg,
which you can vendor yourself — see `src/clawgraph/render/html_template.py`).

No memory contents are uploaded. No telemetry. No analytics.

Your `MEMORY.md` never leaves your machine.

## How it's built

- `clawgraph.scanner` — finds `MEMORY.md` and `memory/*.md` under a workspace
- `clawgraph.parsers.extractors` — heuristic entity extraction (no LLM)
- `clawgraph.builder` — builds the graph (co-mention + temporal + parent edges)
- `clawgraph.render.html` — standalone HTML viewer

Total: ~600 lines of Python, 0 runtime deps.

## Roadmap

- [x] Core scanner + builder + HTML viewer
- [x] Search box
- [ ] Time slider (show only entities from a date range)
- [ ] Cluster coloring by topic
- [ ] Optional LLM enrichment (Ollama / OpenAI) for smarter entity extraction
- [ ] Live-reload server (`clawgraph serve`)
- [ ] Diff mode: compare two snapshots of memory over time
- [ ] Export to Obsidian / Logseq graph formats

## Contributing

PRs welcome. Especially:

- **More entity types** (Decisions, Learnings, Blockers)
- **Better heuristics** for English and other languages
- **Theme presets** for the HTML viewer
- **Your screenshots** for the gallery

## License

MIT © Gamattention

---

*Built for [OpenClaw](https://openclaw.ai) — the open-source personal AI agent framework.*
