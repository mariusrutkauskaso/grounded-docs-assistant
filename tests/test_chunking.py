from src import config
from src.chunking import chunk_markdown, load_chunks, split_long


def test_one_chunk_per_section():
    md = "# Title\n\nIntro text.\n\n## First\nAlpha.\n\n## Second\nBeta."
    chunks = chunk_markdown("doc.md", md)
    assert [c.section for c in chunks] == ["Introduction", "First", "Second"]
    assert chunks[1].id == "doc.md#first"
    assert chunks[1].title == "Title"
    assert chunks[2].text == "Beta."


def test_long_section_is_split_by_paragraph():
    text = "\n\n".join(["x" * 500] * 4)
    parts = split_long(text, max_chars=1200)
    assert len(parts) == 2
    assert all(len(p) <= 1200 for p in parts)


def test_real_documents_load():
    chunks = load_chunks(config.DOCS_DIR)
    assert len(chunks) > 20
    assert len({c.id for c in chunks}) == len(chunks), "chunk ids must be unique"
