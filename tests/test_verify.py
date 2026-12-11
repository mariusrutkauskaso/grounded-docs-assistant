from src.verify import check_answer, normalize

SOURCES = {"S1": "Items bought in a DemoDIY store can be returned within 30 days of purchase."}


def ok_result(quote="can be returned within 30 days of purchase", source="S1"):
    return {"answerable": True, "answer": "Within 30 days.", "citations": [{"source": source, "quote": quote}]}


def test_exact_quote_passes():
    assert check_answer(ok_result(), SOURCES) == []


def test_quote_with_different_spacing_and_case_passes():
    assert check_answer(ok_result("Can be  returned\nwithin 30 days"), SOURCES) == []


def test_invented_quote_fails():
    problems = check_answer(ok_result("can be returned within 60 days"), SOURCES)
    assert problems and "not found" in problems[0]


def test_unknown_source_fails():
    assert "unknown source" in check_answer(ok_result(source="S9"), SOURCES)[0]


def test_answer_without_citations_fails():
    r = {"answerable": True, "answer": "30 days.", "citations": []}
    assert "no citations" in check_answer(r, SOURCES)[0]


def test_too_short_quote_fails():
    assert "too short" in check_answer(ok_result("30 days"), SOURCES)[0]


def test_refusal_needs_no_citations():
    assert check_answer({"answerable": False, "answer": "", "citations": []}, SOURCES) == []


def test_normalize_handles_typographic_quotes_and_markdown():
    assert normalize("“Don’t” **paint** – now") == normalize('"don\'t" paint - now')
