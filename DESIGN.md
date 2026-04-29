# openclaw-memory-graph (clawgraph)

See what your OpenClaw agent remembers — as an interactive graph.

## MVP
- Parse MEMORY.md + memory/*.md into entities + edges (no LLM)
- Render as standalone HTML (vis-network), also export JSON
- CLI: `clawgraph render --workspace PATH --out graph.html`

## Entities
- Date (YYYY-MM-DD)
- Person (@mentions, headings)
- Project (URLs, backticks, "projects/xyz")
- Tech (allow-list of common terms)
- Decision (sections with 决定/decision)
- URL / Bookmark
- TODO items

## Edges
- section-co-occurrence
- date-anchor
- parent-section
- url-ref

## Output
- graph.html (standalone, offline-ready)
- graph.json (underlying data)

## Scope (non-goals in v0.1)
- No LLM extraction
- No write-back
- No multi-agent diffing
