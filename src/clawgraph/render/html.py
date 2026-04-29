"""Render a Graph to a standalone HTML file using vis-network via CDN."""
from __future__ import annotations

import json
from pathlib import Path

from ..graph import Graph


NODE_COLORS = {
    "date": "#88c0d0",
    "person": "#bf616a",
    "project": "#ebcb8b",
    "tech": "#a3be8c",
    "decision": "#d08770",
    "url": "#81a1c1",
    "todo": "#b48ead",
    "section": "#5e81ac",
}


def _to_vis(graph: Graph) -> dict:
    nodes = []
    for n in graph.nodes.values():
        title = n.label
        if n.type == "url" and "url" in n.meta:
            title = n.meta["url"]
        nodes.append({
            "id": n.id,
            "label": n.label,
            "group": n.type,
            "value": n.weight,
            "color": NODE_COLORS.get(n.type, "#cccccc"),
            "title": f"{n.type}: {title} (weight {n.weight})",
        })
    edges = []
    for e in graph.edges:
        edges.append({
            "from": e.source,
            "to": e.target,
            "value": e.weight,
            "title": f"{e.type} (w {e.weight})",
            "color": {"opacity": 0.4},
            "smooth": False,
        })
    return {"nodes": nodes, "edges": edges}


def render_html(graph: Graph, title: str = "OpenClaw Memory Graph") -> str:
    from .html_template import TEMPLATE
    data = _to_vis(graph)
    stats = graph.stats()
    legend_parts = []
    for t, color in NODE_COLORS.items():
        count = stats.get(f"nodes_{t}", 0)
        if count == 0:
            continue
        legend_parts.append(
            f'<span class="chip"><span class="dot" style="background:{color}"></span>{t} ({count})</span>'
        )
    html = TEMPLATE
    html = html.replace("__TITLE__", title)
    html = html.replace("__N_NODES__", str(stats["nodes"]))
    html = html.replace("__N_EDGES__", str(stats["edges"]))
    html = html.replace("__LEGEND__", "".join(legend_parts))
    html = html.replace("__DATA__", json.dumps(data, ensure_ascii=False))
    return html


def write_html(graph: Graph, out_path: Path, title: str = "OpenClaw Memory Graph") -> None:
    out_path.write_text(render_html(graph, title), encoding="utf-8")
