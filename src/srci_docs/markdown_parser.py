from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(slots=True)
class HeadingBlock:
    level: int
    text: str


@dataclass(slots=True)
class ParagraphBlock:
    text: str


@dataclass(slots=True)
class BulletListBlock:
    items: list[str]


@dataclass(slots=True)
class OrderedListBlock:
    items: list[str]


MarkdownBlock = HeadingBlock | ParagraphBlock | BulletListBlock | OrderedListBlock


def parse_markdown(markdown: str) -> list[MarkdownBlock]:
    blocks: list[MarkdownBlock] = []
    bullet_buffer: list[str] = []
    ordered_buffer: list[str] = []
    paragraph_buffer: list[str] = []

    def flush_bullets() -> None:
        nonlocal bullet_buffer
        if bullet_buffer:
            blocks.append(BulletListBlock(items=bullet_buffer))
            bullet_buffer = []

    def flush_ordered() -> None:
        nonlocal ordered_buffer
        if ordered_buffer:
            blocks.append(OrderedListBlock(items=ordered_buffer))
            ordered_buffer = []

    def flush_paragraph() -> None:
        nonlocal paragraph_buffer
        if paragraph_buffer:
            blocks.append(ParagraphBlock(text=" ".join(paragraph_buffer).strip()))
            paragraph_buffer = []

    for raw_line in markdown.splitlines():
        line = raw_line.strip()
        if not line:
            flush_bullets()
            flush_ordered()
            flush_paragraph()
            continue
        if line.startswith("#"):
            flush_bullets()
            flush_ordered()
            flush_paragraph()
            level = len(line) - len(line.lstrip("#"))
            blocks.append(HeadingBlock(level=level, text=line[level:].strip()))
            continue
        if line.startswith("- "):
            flush_ordered()
            flush_paragraph()
            bullet_buffer.append(line[2:].strip())
            continue
        if re.match(r"^\d+[.)]\s+", line):
            flush_bullets()
            flush_paragraph()
            item = re.sub(r"^\d+[.)]\s+", "", line).strip()
            if item:
                ordered_buffer.append(item)
            continue
        flush_bullets()
        flush_ordered()
        paragraph_buffer.append(line)

    flush_bullets()
    flush_ordered()
    flush_paragraph()
    return blocks
