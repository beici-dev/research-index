"""research_index：个人研究索引的核心。

一条记录 = 一个问题 + 它对应的仓库、状态、DOI、学位论文章节。
数据存成 JSON，报告渲染成 Markdown。
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

STATUSES = ("idea", "building", "published", "submitted", "merged", "blocked", "archived")
PRIORITIES = ("P0", "P1", "P2")


@dataclass
class Entry:
    id: str
    question: str
    status: str = "idea"
    priority: str = "P1"
    repos: list[str] = field(default_factory=list)
    doi: str = ""
    chapter: str = ""
    notes: str = ""
    updated: str = ""

    def __post_init__(self) -> None:
        if self.status not in STATUSES:
            raise ValueError(f"未知状态：{self.status}（可选：{', '.join(STATUSES)}）")
        if self.priority not in PRIORITIES:
            raise ValueError(f"未知优先级：{self.priority}")
        if not self.updated:
            self.updated = date.today().isoformat()


def load(path: str | Path) -> list[Entry]:
    p = Path(path)
    if not p.is_file():
        return []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise ValueError(f"无法读取索引 {p}：{e}") from e
    if not isinstance(data, dict) or not isinstance(data.get("entries", []), list):
        raise ValueError(f"索引格式错误 {p}：需要包含 entries 数组")
    out = []
    for i, e in enumerate(data.get("entries", [])):
        if not isinstance(e, dict):
            raise ValueError(f"索引格式错误 {p}：第 {i} 条不是对象")
        try:
            out.append(Entry(**e))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"索引格式错误 {p}：第 {i} 条无效（{exc}）") from exc
    return out


def save(path: str | Path, entries: list[Entry]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = {"entries": [asdict(e) for e in sorted(entries, key=lambda e: (e.priority, e.id))]}
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def upsert(entries: list[Entry], entry: Entry) -> list[Entry]:
    rest = [e for e in entries if e.id != entry.id]
    return rest + [entry]


def report(entries: list[Entry]) -> str:
    """按状态分组的 Markdown 报告。"""
    lines = ["# 研究索引", ""]
    counts: dict[str, int] = {}
    for e in entries:
        counts[e.status] = counts.get(e.status, 0) + 1
    lines.append(" · ".join(f"{s} {counts[s]}" for s in STATUSES if s in counts))
    lines.append("")
    for status in STATUSES:
        group = [e for e in entries if e.status == status]
        if not group:
            continue
        lines.append(f"## {status}（{len(group)}）")
        lines.append("")
        for e in sorted(group, key=lambda e: (e.priority, e.id)):
            bits = [f"**[{e.priority}] {e.id}**：{e.question}"]
            if e.repos:
                bits.append("仓库：" + " · ".join(e.repos))
            if e.doi:
                bits.append(f"DOI：{e.doi}")
            if e.chapter:
                bits.append(f"章节：{e.chapter}")
            if e.notes:
                bits.append(e.notes)
            lines.append("- " + "；".join(bits))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
