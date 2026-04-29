"""Scan an OpenClaw workspace for memory markdown files."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional


@dataclass
class MemFile:
    path: Path
    title: str
    content: str


@dataclass
class ScanResult:
    workspace: Path
    memory_root: Optional[Path] = None
    main_memory: Optional[MemFile] = None
    daily: List[MemFile] = field(default_factory=list)

    def all_files(self) -> List[MemFile]:
        files: List[MemFile] = []
        if self.main_memory:
            files.append(self.main_memory)
        files.extend(self.daily)
        return files


def scan(workspace: Path) -> ScanResult:
    workspace = workspace.resolve()
    result = ScanResult(workspace=workspace)

    main = workspace / "MEMORY.md"
    if main.is_file():
        result.main_memory = MemFile(path=main, title="MEMORY.md",
                                     content=main.read_text(encoding="utf-8", errors="replace"))

    mem_dir = workspace / "memory"
    if mem_dir.is_dir():
        result.memory_root = mem_dir
        for p in sorted(mem_dir.glob("*.md")):
            try:
                result.daily.append(MemFile(
                    path=p, title=p.stem,
                    content=p.read_text(encoding="utf-8", errors="replace"),
                ))
            except OSError:
                continue
    return result
