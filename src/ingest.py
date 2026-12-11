"""Build the index: read documents, split into chunks, embed, save."""
from . import config, gemini, store
from .chunking import load_chunks


def main():
    chunks = load_chunks(config.DOCS_DIR)
    print(f"{len(chunks)} chunks from {config.DOCS_DIR}")
    vectors = gemini.embed([c.for_embedding() for c in chunks], task_type="RETRIEVAL_DOCUMENT")
    store.save(config.INDEX_DIR, [c.to_dict() for c in chunks], vectors, config.EMBED_MODEL)
    print(f"Index saved to {config.INDEX_DIR} ({len(vectors)} vectors, {len(vectors[0])} dimensions)")


if __name__ == "__main__":
    main()
