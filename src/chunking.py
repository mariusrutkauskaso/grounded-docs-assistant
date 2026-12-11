"""Split markdown documents into chunks: one chunk per section."""
import re
from dataclasses import dataclass, asdict
from pathlib import Path

MAX_CHARS = 1200


@dataclass
class Chunk:
    id: str          # e.g. "returns.md#items-that-cannot-be-returned"
    doc: str         # file name
    title: str       # document title (the "# " heading)
    section: str     # section heading (the "## " heading)
    text: str        # section text, without the heading

    def for_embedding(self) -> str:
        return f"{self.title} – {self.section}\n{self.text}"

    def to_dict(self) -> dict:
        return asdict(self)


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def split_long(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Split by paragraphs so no part is longer than max_chars."""
    if len(text) <= max_chars:
        return [text]
    parts, current = [], ""
    for para in text.split("\n\n"):
        if current and len(current) + len(para) + 2 > max_chars:
            parts.append(current.strip())
            current = ""
        current += para + "\n\n"
    if current.strip():
        parts.append(current.strip())
    return parts


def chunk_markdown(name: str, content: str) -> list[Chunk]:
    title = name
    chunks: list[Chunk] = []
    section, buf = "Introduction", []

    def flush():
        text = "\n".join(buf).strip()
        if text:
            parts = split_long(text)
            for i, part in enumerate(parts):
                suffix = f"-{i + 1}" if len(parts) > 1 else ""
                chunks.append(Chunk(f"{name}#{slug(section)}{suffix}", name, title, section, part))

    for line in content.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            flush()
            section, buf = line[3:].strip(), []
        else:
            buf.append(line)
    flush()
    return chunks


def load_chunks(docs_dir: Path) -> list[Chunk]:
    chunks = []
    for path in sorted(docs_dir.glob("*.md")):
        chunks.extend(chunk_markdown(path.name, path.read_text(encoding="utf-8")))
    return chunks
