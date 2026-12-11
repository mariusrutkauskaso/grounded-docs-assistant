"""Answer a question from the documents, with code-verified citations."""
from . import config
from .verify import check_answer

PROMPT = """You answer questions for customers of a store, using ONLY the sources below.

Rules:
- If the sources do not contain the answer, set "answerable" to false. Do not guess.
- Every fact in the answer must be supported by a citation.
- Each citation quote must be copied word for word from the source it names.
- Keep the answer short: one to three sentences, in the language of the question.

Sources:
{sources}

Question: {question}

Return ONLY this JSON:
{{"answerable": true or false,
  "answer": "the answer, or an empty string if not answerable",
  "citations": [{{"source": "S1", "quote": "exact words from S1"}}]}}
"""

NOT_FOUND = "I could not find this in the documents."
UNVERIFIED = "I found related information, but could not verify an answer. Please check with staff."


def answer(question: str, chunks: list[dict], matrix, embed_query, generate_json,
           min_score: float = config.MIN_SCORE, top_k: int = config.TOP_K) -> dict:
    """Returns a dict with status: answered | not_found | refused | unverified.

    embed_query and generate_json are passed in, so tests can run without the API.
    """
    from .store import search

    hits = search(matrix, embed_query(question), top_k)
    retrieved = [{"id": chunks[i]["id"], "score": round(s, 3)} for i, s in hits]
    base = {"question": question, "retrieved": retrieved}

    if not hits or hits[0][1] < min_score:
        return {**base, "status": "not_found", "answer": NOT_FOUND, "citations": [], "problems": []}

    labelled = {f"S{n + 1}": chunks[i] for n, (i, _) in enumerate(hits)}
    sources_text = "\n\n".join(f"[{k}] ({c['title']} – {c['section']})\n{c['text']}" for k, c in labelled.items())
    result = generate_json(PROMPT.format(sources=sources_text, question=question))

    if "_invalid_json" in result:
        return {**base, "status": "unverified", "answer": UNVERIFIED, "citations": [],
                "problems": ["model output is not valid JSON"]}
    if result.get("answerable") is not True:
        return {**base, "status": "refused", "answer": NOT_FOUND, "citations": [], "problems": []}

    problems = check_answer(result, {k: c["text"] for k, c in labelled.items()})
    if problems:
        return {**base, "status": "unverified", "answer": UNVERIFIED, "citations": [], "problems": problems}

    citations = [{"chunk": labelled[c["source"]]["id"], "quote": c["quote"]} for c in result["citations"]]
    return {**base, "status": "answered", "answer": result["answer"], "citations": citations, "problems": []}
