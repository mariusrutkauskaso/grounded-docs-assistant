import json

from src import config
from src.evaluate import contains_all, grade, summarize, EVAL_FILE
from src.chunking import load_chunks


def test_contains_all_with_alternatives():
    assert contains_all("No, points are not earned on rentals.", ["not|no"])
    assert contains_all("Between 8 and 10 m²", ["8", "10"])
    assert not contains_all("Within 30 days", ["60"])


def test_grade_unanswerable():
    q = {"type": "unanswerable", "expected_chunks": [], "must_contain": []}
    assert grade(q, {"status": "refused", "retrieved": [], "answer": ""})["correct"]
    g = grade(q, {"status": "answered", "retrieved": [], "answer": "Open 9-18"})
    assert g["outcome"] == "ANSWERED WITHOUT SOURCE"


def test_grade_answerable():
    q = {"type": "answerable", "expected_chunks": ["a#b"], "must_contain": ["30"]}
    r = {"status": "answered", "retrieved": [{"id": "a#b", "score": 0.8}], "answer": "Within 30 days."}
    g = grade(q, r)
    assert g["correct"] and g["retrieval_hit"]
    assert grade(q, {**r, "answer": "Within 60 days."})["outcome"] == "WRONG ANSWER"


def test_eval_set_points_to_real_chunks():
    ids = {c.id for c in load_chunks(config.DOCS_DIR)}
    rows = [json.loads(l) for l in EVAL_FILE.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(rows) == 30
    for r in rows:
        for c in r["expected_chunks"]:
            assert c in ids, f"{r['id']} points to unknown chunk {c}"


def test_summary_renders():
    rows = [{"id": "q1", "type": "answerable", "question": "x", "outcome": "correct answer", "correct": True,
             "retrieval_hit": True, "top_score": 0.8},
            {"id": "q2", "type": "unanswerable", "question": "y", "outcome": "correct refusal", "correct": True,
             "retrieval_hit": None, "top_score": 0.6}]
    md = summarize(rows)
    assert "Correct answers" in md and "| q2 |" in md
