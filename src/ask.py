"""Command line: python -m src.ask "How long do I have to return paint?" """
import sys

from . import config, gemini, store
from .assistant import answer


def main():
    question = " ".join(sys.argv[1:]).strip() or input("Question: ").strip()
    meta, matrix = store.load(config.INDEX_DIR)
    if meta["embed_model"] != config.EMBED_MODEL:
        raise SystemExit("The index was built with a different embedding model. Run: python -m src.ingest")
    r = answer(
        question, meta["chunks"], matrix,
        embed_query=lambda q: gemini.embed([q], task_type="RETRIEVAL_QUERY")[0],
        generate_json=gemini.generate_json,
    )
    print(f"\n{r['answer']}\n")
    for c in r["citations"]:
        print(f'  [{c["chunk"]}] "{c["quote"]}"')
    print(f"\nstatus: {r['status']}   top sources: " +
          ", ".join(f"{h['id']} ({h['score']})" for h in r["retrieved"][:3]))
    for p in r["problems"]:
        print(f"  check failed: {p}")


if __name__ == "__main__":
    main()
