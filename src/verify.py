"""Code checks on the model's answer. The model suggests, code verifies."""
import re

MIN_QUOTE_CHARS = 8


def normalize(s: str) -> str:
    s = s.lower()
    s = s.replace("’", "'").replace("‘", "'")
    s = s.replace("“", '"').replace("”", '"').replace("„", '"')
    s = s.replace("–", "-").replace("—", "-")
    s = re.sub(r"[*_`]", "", s)          # markdown emphasis
    s = re.sub(r"\s+", " ", s)
    return s.strip(" .;:")


def check_answer(result: dict, sources: dict[str, str]) -> list[str]:
    """Return a list of problems. Empty list = the answer passed every check.

    result:  the model's JSON, {"answerable", "answer", "citations": [{"source", "quote"}]}
    sources: {"S1": chunk text, "S2": ...} that were shown to the model
    """
    problems = []
    if not isinstance(result, dict):
        return ["model output is not a JSON object"]
    if result.get("answerable") is not True:
        return problems  # a refusal needs no citations
    if not str(result.get("answer", "")).strip():
        problems.append("answer is empty")
    citations = result.get("citations") or []
    if not citations:
        problems.append("answer has no citations")
    for c in citations:
        src, quote = c.get("source"), str(c.get("quote", ""))
        if src not in sources:
            problems.append(f"citation points to unknown source {src!r}")
        elif len(normalize(quote)) < MIN_QUOTE_CHARS:
            problems.append(f"quote from {src} is too short to verify")
        elif normalize(quote) not in normalize(sources[src]):
            problems.append(f"quote not found in {src}: {quote[:60]!r}")
    return problems
