"""clawgraph CLI entrypoint."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .scanner import scan
from .builder import build_graph
from .render.html import write_html


def cmd_render(args) -> int:
    workspace = Path(args.workspace).resolve()
    if not workspace.is_dir():
        print(f"error: workspace not found: {workspace}", file=sys.stderr)
        return 2
    scan_result = scan(workspace)
    if not scan_result.all_files():
        print(f"warning: no memory files found under {workspace}", file=sys.stderr)
    g = build_graph(scan_result)

    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    title = args.title or f"clawgraph · {workspace.name}"
    if out.suffix == ".json":
        out.write_text(json.dumps(g.as_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        write_html(g, out, title=title)

    stats = g.stats()
    print(f"✔ wrote {out}")
    print(f"  workspace: {workspace}")
    print(f"  files:     {len(scan_result.all_files())}")
    breakdown = ", ".join(f"{k[6:]}={v}" for k,v in stats.items() if k.startswith("nodes_"))
    breakdown = ", ".join(f"{k[6:]}={v}" for k, v in stats.items() if k.startswith("nodes_"))
    print(f"  nodes:     {stats['nodes']} ({breakdown})")
    print(f"  edges:     {stats['edges']}")
    return 0


def cmd_stats(args) -> int:
    workspace = Path(args.workspace).resolve()
    scan_result = scan(workspace)
    g = build_graph(scan_result)
    print(json.dumps(g.stats(), indent=2))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="clawgraph",
        description="Visualize an OpenClaw agent's memory as an interactive graph.",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("render", help="render graph to HTML or JSON")
    r.add_argument("--workspace", "-w", default=".", help="OpenClaw workspace root (has MEMORY.md and/or memory/)")
    r.add_argument("--out", "-o", default="graph.html", help="output file (.html or .json)")
    r.add_argument("--title", default=None, help="title shown in the viewer")
    r.set_defaults(func=cmd_render)

    s = sub.add_parser("stats", help="print graph stats as JSON")
    s.add_argument("--workspace", "-w", default=".")
    s.set_defaults(func=cmd_stats)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
