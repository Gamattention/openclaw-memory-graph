from __future__ import annotations
from pathlib import Path

from clawgraph.scanner import scan
from clawgraph.builder import build_graph
from clawgraph.render.html import render_html


def _write(root: Path, rel: str, content: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content)


def test_end_to_end(tmp_path: Path):
    _write(tmp_path, "MEMORY.md", """# MEMORY

## 2026-04-17
- Pushed the LPAI Trace plugin to https://gitlabee.chehejia.com/wangxu30/wangxu
- Uses `vllm` and `prometheus`
- GitHub: Gamattention/llm-top
""")
    _write(tmp_path, "memory/2026-04-29.md", """# 2026-04-29

## llm-top
- Published `llm-top` on Python — uses `textual` + `httpx`
- @boss reviewed the design
- Bookmark: https://github.com/Gamattention/llm-top
- [ ] Record demo gif
- [x] Push to origin
""")

    res = scan(tmp_path)
    g = build_graph(res)
    stats = g.stats()

    assert stats["nodes"] > 5
    assert stats["edges"] > 5

    # Must have picked up known tech and a date
    labels = {n.label.lower() for n in g.nodes.values()}
    assert "vllm" in labels
    assert "textual" in labels
    assert any(l.startswith("2026-04-") for l in labels)

    # Must have TODOs
    todo_nodes = [n for n in g.nodes.values() if n.type == "todo"]
    assert len(todo_nodes) == 2

    # HTML render sanity
    html = render_html(g, title="test")
    assert "vis-network" in html
    assert "nodes" in html
    assert "vllm" in html.lower()


def test_empty_workspace(tmp_path: Path):
    res = scan(tmp_path)
    g = build_graph(res)
    assert g.stats()["nodes"] == 0
