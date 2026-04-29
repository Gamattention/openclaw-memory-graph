"""Heuristic entity extractors for memory markdown."""
from __future__ import annotations

import re
from typing import Iterable, List, Tuple


# Known tech / tool terms — extend over time
TECH_ALLOWLIST = {
    "python", "vim", "neovim", "tmux", "zsh", "bash", "fish",
    "docker", "kubernetes", "k8s", "slurm", "pytorch", "tensorflow",
    "vllm", "ollama", "sglang", "openclaw", "gpu", "cuda", "rdma",
    "git", "github", "gitlab", "rust", "go", "typescript", "javascript",
    "react", "vue", "node", "pytest", "ffmpeg", "textual", "rich",
    "claude", "gpt", "llm", "hpc", "cicd", "prometheus", "grafana",
    "lpai",
}

DATE_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")
URL_RE = re.compile(r"https?://[^\s\)>\]]+")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
BACKTICK_RE = re.compile(r"`([^`\n]+)`")
BOLD_RE = re.compile(r"\*\*([^*\n]+)\*\*")
TODO_RE = re.compile(r"^\s*[-*]\s*\[([ xX])\]\s*(.+?)\s*$", re.MULTILINE)
MENTION_RE = re.compile(r"(?<![\w/])@([A-Za-z][\w-]{1,30})")
KV_NAME_RE = re.compile(r"^\s*[-*]\s*(?:Name|名字|姓名)\s*[:：]\s*(.+?)\s*$", re.MULTILINE | re.IGNORECASE)
# rudimentary project path pattern
PROJECT_PATH_RE = re.compile(r"projects/([\w\-\.]+)")
# rudimentary "X/Y" that looks like a repo slug
REPO_SLUG_RE = re.compile(r"\b([A-Za-z][\w\-]{1,39}/[A-Za-z][\w\-\.]{1,80})\b")


def find_dates(text: str) -> List[str]:
    return list({m.group(1) for m in DATE_RE.finditer(text)})


def find_urls(text: str) -> List[str]:
    return list({m.group(0).rstrip(".,;:)") for m in URL_RE.finditer(text)})


def find_tech(text: str) -> List[str]:
    tokens = set(re.findall(r"[A-Za-z][A-Za-z0-9.+#-]{1,32}", text))
    hits = [t for t in tokens if t.lower() in TECH_ALLOWLIST]
    # dedupe case-insensitively but keep most common casing
    lower_map = {}
    for t in hits:
        lower_map.setdefault(t.lower(), t)
    return sorted(lower_map.values(), key=str.lower)


def find_projects(text: str) -> List[str]:
    names: set[str] = set()
    for m in PROJECT_PATH_RE.finditer(text):
        names.add(m.group(1))
    for m in REPO_SLUG_RE.finditer(text):
        slug = m.group(1)
        if "/" in slug and not slug.startswith(("http", "/")):
            names.add(slug)
    return sorted(names)


def find_people(text: str) -> List[str]:
    names: set[str] = set()
    for m in MENTION_RE.finditer(text):
        names.add(m.group(1))
    for m in KV_NAME_RE.finditer(text):
        names.add(m.group(1).strip())
    return sorted(names)


def find_todos(text: str) -> List[Tuple[bool, str]]:
    out = []
    for m in TODO_RE.finditer(text):
        done = m.group(1).lower() == "x"
        out.append((done, m.group(2).strip()))
    return out


def iter_sections(text: str) -> Iterable[Tuple[int, str, str]]:
    """Yield (level, title, body) for each heading section."""
    matches = list(HEADING_RE.finditer(text))
    if not matches:
        yield (0, "(root)", text)
        return
    # Preamble before first heading
    if matches[0].start() > 0:
        yield (0, "(preamble)", text[:matches[0].start()])
    for i, m in enumerate(matches):
        level = len(m.group(1))
        title = m.group(2).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        yield (level, title, text[start:end])
