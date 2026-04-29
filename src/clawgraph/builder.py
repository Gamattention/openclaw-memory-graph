"""Build a Graph from a ScanResult."""
from __future__ import annotations

import hashlib
import re
from typing import List

from .graph import Graph
from .parsers.extractors import (
    find_dates, find_urls, find_tech, find_projects, find_people,
    find_todos, iter_sections, DATE_RE,
)
from .scanner import MemFile, ScanResult


def _hash_id(prefix: str, value: str) -> str:
    h = hashlib.sha1(value.encode("utf-8")).hexdigest()[:10]
    return f"{prefix}:{h}"


def _add_entities_from(text: str, g: Graph, file_date: str = "") -> List[str]:
    """Add all entities found in `text` to graph `g`, return their ids."""
    ids: List[str] = []

    for d in find_dates(text):
        nid = f"date:{d}"
        g.add_node(nid, d, "date")
        ids.append(nid)

    # The file-level date anchor (e.g. memory/2026-04-29.md)
    if file_date:
        nid = f"date:{file_date}"
        g.add_node(nid, file_date, "date")
        if nid not in ids:
            ids.append(nid)

    for url in find_urls(text):
        nid = _hash_id("url", url)
        # Truncate label
        short = url if len(url) <= 60 else url[:57] + "..."
        g.add_node(nid, short, "url", url=url)
        ids.append(nid)

    for t in find_tech(text):
        nid = f"tech:{t.lower()}"
        g.add_node(nid, t, "tech")
        ids.append(nid)

    for pj in find_projects(text):
        nid = f"project:{pj.lower()}"
        g.add_node(nid, pj, "project")
        ids.append(nid)

    for person in find_people(text):
        nid = f"person:{person.lower()}"
        g.add_node(nid, person, "person")
        ids.append(nid)

    for done, item in find_todos(text):
        nid = _hash_id("todo", item)
        label = ("[x] " if done else "[ ] ") + (item if len(item) <= 80 else item[:77] + "...")
        g.add_node(nid, label, "todo", done=str(done))
        ids.append(nid)

    return ids


def _link_all_pairs(g: Graph, ids: List[str], etype: str = "co_mention") -> None:
    # unique, preserving order
    seen = set()
    uniq: List[str] = []
    for i in ids:
        if i not in seen:
            uniq.append(i)
            seen.add(i)
    # avoid quadratic blowup for large sections
    if len(uniq) > 30:
        uniq = uniq[:30]
    for i in range(len(uniq)):
        for j in range(i + 1, len(uniq)):
            g.add_edge(uniq[i], uniq[j], etype)


def _infer_file_date(f: MemFile) -> str:
    # daily files named YYYY-MM-DD.md
    m = DATE_RE.match(f.title)
    return m.group(1) if m else ""


def build_graph(scan: ScanResult) -> Graph:
    g = Graph()
    for f in scan.all_files():
        file_date = _infer_file_date(f)

        # Section node for file
        file_node_id = f"section:{f.title}"
        g.add_node(file_node_id, f.title, "section")

        # Walk sections
        for level, title, body in iter_sections(f.content):
            ids = _add_entities_from(body, g, file_date=file_date)

            # Create a section node (level >= 1)
            sec_id = _hash_id(f"section-{f.title}", f"{level}:{title}")
            if level >= 1 and title != "(root)":
                g.add_node(sec_id, title, "section", file=f.title, level=str(level))
                g.add_edge(file_node_id, sec_id, "parent")
                for eid in ids:
                    g.add_edge(sec_id, eid, "co_mention")
            _link_all_pairs(g, ids, "co_mention")

            # Temporal: if file has a date, link file-date to all entities in this file
            if file_date:
                date_nid = f"date:{file_date}"
                g.add_node(date_nid, file_date, "date")
                for eid in ids:
                    if eid != date_nid:
                        g.add_edge(date_nid, eid, "temporal")
    return g
