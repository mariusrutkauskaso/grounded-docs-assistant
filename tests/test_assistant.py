"""Assistant logic with fake embeddings and a fake model: no API needed."""
import numpy as np

from src.assistant import answer

CHUNKS = [
    {"id": "returns.md#store", "title": "Returns", "section": "Store", "text": "Items can be returned within 30 days of purchase."},
    {"id": "delivery.md#prices", "title": "Delivery", "section": "Prices", "text": "Courier delivery to the door costs 4.99 EUR."},
]
MATRIX = np.array([[1, 0], [0, 1]], dtype=np.float32)


def fake_model(result):
    return lambda prompt: result


def test_low_similarity_means_not_found_and_no_model_call():
    called = []
    r = answer("weather?", CHUNKS, MATRIX, embed_query=lambda q: [0.4, 0.3],
               generate_json=lambda p: called.append(p) or {}, min_score=0.9)
    assert r["status"] == "not_found"
    assert called == [], "the model must not be asked when nothing relevant was found"


def test_verified_answer_is_returned_with_chunk_id():
    model = fake_model({"answerable": True, "answer": "30 days.",
                        "citations": [{"source": "S1", "quote": "returned within 30 days of purchase"}]})
    r = answer("return period?", CHUNKS, MATRIX, embed_query=lambda q: [1, 0], generate_json=model, min_score=0.5)
    assert r["status"] == "answered"
    assert r["citations"][0]["chunk"] == "returns.md#store"


def test_invented_quote_is_not_shown_to_the_user():
    model = fake_model({"answerable": True, "answer": "60 days.",
                        "citations": [{"source": "S1", "quote": "returned within 60 days of purchase"}]})
    r = answer("return period?", CHUNKS, MATRIX, embed_query=lambda q: [1, 0], generate_json=model, min_score=0.5)
    assert r["status"] == "unverified"
    assert "60" not in r["answer"]


def test_model_refusal_is_respected():
    model = fake_model({"answerable": False, "answer": "", "citations": []})
    r = answer("gift cards?", CHUNKS, MATRIX, embed_query=lambda q: [1, 0], generate_json=model, min_score=0.5)
    assert r["status"] == "refused"


def test_invalid_json_is_unverified():
    r = answer("q", CHUNKS, MATRIX, embed_query=lambda q: [1, 0],
               generate_json=fake_model({"_invalid_json": "oops"}), min_score=0.5)
    assert r["status"] == "unverified"
