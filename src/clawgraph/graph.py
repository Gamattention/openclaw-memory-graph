"""Graph data structures."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple


@dataclass
class Node:
    id: str
    label: str
    type: str                       # date | person | project | tech | decision | url | todo | section
    weight: int = 1                 # occurrence count
    meta: Dict[str, str] = field(default_factory=dict)


@dataclass
class Edge:
    source: str
    target: str
    type: str                       # co_mention | temporal | parent | references
    weight: int = 1


class Graph:
    def __init__(self) -> None:
        self.nodes: Dict[str, Node] = {}
        self._edge_keys: Set[Tuple[str, str, str]] = set()
        self.edges: List[Edge] = []

    def add_node(self, node_id: str, label: str, ntype: str, **meta) -> Node:
        n = self.nodes.get(node_id)
        if n is None:
            n = Node(id=node_id, label=label, type=ntype, meta=dict(meta))
            self.nodes[node_id] = n
        else:
            n.weight += 1
        return n

    def add_edge(self, a: str, b: str, etype: str) -> None:
        if a == b:
            return
        # Undirected for co_mention: sort the pair
        if etype in {"co_mention", "temporal"}:
            s, t = sorted([a, b])
        else:
            s, t = a, b
        key = (s, t, etype)
        if key in self._edge_keys:
            # bump weight
            for e in self.edges:
                if e.source == s and e.target == t and e.type == etype:
                    e.weight += 1
                    break
            return
        self._edge_keys.add(key)
        self.edges.append(Edge(source=s, target=t, type=etype))

    def as_dict(self) -> Dict:
        return {
            "nodes": [
                {"id": n.id, "label": n.label, "type": n.type, "weight": n.weight, "meta": n.meta}
                for n in self.nodes.values()
            ],
            "edges": [
                {"source": e.source, "target": e.target, "type": e.type, "weight": e.weight}
                for e in self.edges
            ],
        }

    def stats(self) -> Dict[str, int]:
        by_type: Dict[str, int] = {}
        for n in self.nodes.values():
            by_type[n.type] = by_type.get(n.type, 0) + 1
        return {
            "nodes": len(self.nodes),
            "edges": len(self.edges),
            **{f"nodes_{k}": v for k, v in by_type.items()},
        }
