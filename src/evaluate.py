"""Run the evaluation set and report how the assistant behaves.

python -m src.evaluate            all questions
python -m src.evaluate --limit 5  quick check

Writes results/eval_<model>_<timestamp>.json and results/latest.md.
"""
import argparse
import json
import time
from datetime import datetime

from . import config, gemini, store
from .assistant import answer

EVAL_FILE = config.ROOT / "data" / "eval" / "questions.jsonl"
RESULTS_DIR = config.ROOT / "results"
REFUSALS = {"not_found", "refused"}


def contains_all(text: str, must: list[str]) -> bool:
    """Each item must appear in the text; "a|b" means a or b."""
    t = text.lower()
    return all(any(alt.lower() in t for alt in item.split("|")) for item in must)


def grade(q: dict, r: dict) -> dict:
    retrieved = [h["id"] for h in r["retrieved"]]
    g = {"retrieval_hit": None, "correct": False, "outcome": ""}
    if q["type"] == "unanswerable":
        g["correct"] = r["status"] in REFUSALS
        g["outcome"] = "correct refusal" if g["correct"] else (
            "ANSWERED WITHOUT SOURCE" if r["status"] == "answered" else "blocked by checks")
    else:
        g["retrieval_hit"] = any(c in retrieved for c in q["expected_chunks"])
        if r["status"] == "answered" and contains_all(r["answer"], q["must_contain"]):
            g["correct"], g["outcome"] = True, "correct answer"
        elif r["status"] == "answered":
            g["outcome"] = "WRONG ANSWER"
        elif r["status"] == "unverified":
            g["outcome"] = "blocked by checks"
        else:
            g["outcome"] = "missed (refused)"
    return g


def summarize(rows: list[dict]) -> str:
    ans = [x for x in rows if x["type"] != "unanswerable"]
    una = [x for x in rows if x["type"] == "unanswerable"]
    def pct(a, b): return f"{a}/{b} ({round(100 * a / b) if b else 0}%)"
    wrong = sum(x["outcome"] == "WRONG ANSWER" for x in rows)
    invented = sum(x["outcome"] == "ANSWERED WITHOUT SOURCE" for x in rows)
    top_ans = [x["top_score"] for x in ans]
    top_una = [x["top_score"] for x in una]
    lines = [
        f"# Evaluation results\n",
        f"Chat model: `{config.CHAT_MODEL}` · Embeddings: `{config.EMBED_MODEL}` · "
        f"MIN_SCORE {config.MIN_SCORE} · TOP_K {config.TOP_K} · {datetime.now():%Y-%m-%d}\n",
        "| Metric | Result |", "| --- | --- |",
        f"| Right source retrieved (answerable questions) | {pct(sum(bool(x['retrieval_hit']) for x in ans), len(ans))} |",
        f"| Correct answers (answerable questions) | {pct(sum(x['correct'] for x in ans), len(ans))} |",
        f"| Correct refusals (unanswerable questions) | {pct(sum(x['correct'] for x in una), len(una))} |",
        f"| Wrong answers shown to the user | {wrong} |",
        f"| Answers invented without a source | {invented} |",
        f"| Answers blocked by code checks | {sum(x['outcome'] == 'blocked by checks' for x in rows)} |",
        "",
        "Top similarity score: answerable "
        f"{min(top_ans):.3f}–{max(top_ans):.3f}, unanswerable {min(top_una):.3f}–{max(top_una):.3f}."
        if top_ans and top_una else "",
        "",
        "| # | Type | Question | Outcome |", "| --- | --- | --- | --- |",
    ]
    lines += [f"| {x['id']} | {x['type']} | {x['question']} | {x['outcome']} |" for x in rows]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--pause", type=float, default=7.0, help="seconds between questions (rate limits)")
    args = ap.parse_args()

    meta, matrix = store.load(config.INDEX_DIR)
    questions = [json.loads(line) for line in EVAL_FILE.read_text(encoding="utf-8").splitlines() if line.strip()]
    if args.limit:
        questions = questions[:args.limit]

    rows = []
    for n, q in enumerate(questions, 1):
        r = answer(q["question"], meta["chunks"], matrix,
                   embed_query=lambda t: gemini.embed([t], task_type="RETRIEVAL_QUERY")[0],
                   generate_json=gemini.generate_json)
        g = grade(q, r)
        rows.append({**q, **g, "status": r["status"], "answer": r["answer"], "citations": r["citations"],
                     "problems": r["problems"], "retrieved": r["retrieved"],
                     "top_score": r["retrieved"][0]["score"] if r["retrieved"] else 0.0})
        print(f"[{n}/{len(questions)}] {q['id']} {g['outcome']:<26} {q['question'][:60]}")
        if n < len(questions):
            time.sleep(args.pause)

    RESULTS_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    (RESULTS_DIR / f"eval_{config.CHAT_MODEL}_{stamp}.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    report = summarize(rows)
    (RESULTS_DIR / "latest.md").write_text(report, encoding="utf-8")
    print("\n" + report.split("| # |")[0])


if __name__ == "__main__":
    main()
