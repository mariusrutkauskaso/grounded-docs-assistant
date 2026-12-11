# Grounded docs assistant

A question-answering assistant over company documents (RAG) that has to prove its answers.

The model may only answer from the retrieved documents, and every answer must quote them word for word. Code checks each quote against the source before the answer is shown. If nothing relevant is found, or a quote cannot be verified, the assistant says so instead of guessing.

The documents describe **DemoDIY**, a fictional home improvement store. All rules in them are invented.

## Results

Evaluated on 30 questions: 18 straightforward, 6 tricky (two rules that interact, an exception inside a rule, a number to compare), and 6 that the documents cannot answer.

| Metric | Result |
| --- | --- |
| Right source retrieved (answerable questions) | 24/24 (100%) |
| Correct answers (answerable questions) | 22/24 (92%) |
| Correct refusals (unanswerable questions) | 6/6 (100%) |
| **Wrong or invented answers shown to the user** | **0** |

Model `gemini-3.5-flash-lite`, embeddings `gemini-embedding-001`, top 4 sources. Full per-question results: [results/latest.md](results/latest.md).

Both misses were refusals, not wrong answers: the assistant fails safe. One needed a small inference (a plant bought 10 days ago vs a 7-day rule), the other was a question that can be read two ways ("cash back for a gift card").

## How it works

1. **Ingest:** each document is split into sections; each section is embedded with Gemini and stored.
2. **Retrieve:** the question is embedded and compared with every section (cosine similarity).
3. **Refuse early:** if the best match is below a threshold, the model is not called at all.
4. **Answer:** the model gets the top sections and returns JSON: answer + citations.
5. **Verify in code:** every citation must point to a section that was shown and quote it word for word. Otherwise the answer is not shown.

## Lessons learned

| Finding | Why it matters | What I did |
| --- | --- | --- |
| Similarity scores of unanswerable questions (0.60–0.73) overlap with answerable ones (0.70–0.82) | A score threshold alone cannot tell "related" from "answerable" | Kept a low threshold for obvious misses, and rely on the model's refusal plus quote verification for the rest |
| The first chat model (gemini-3.6-flash) timed out (504) on simple questions | Slow and costly for a task that only needs reading and quoting | Switched to a smaller, faster model: all 30 questions ran without timeouts |
| A model name used in the code was retired by the provider | The app failed with a 404 | Model names live in configuration, and a missing model now gives a clear message instead of a stack trace |
| The SDK retried silently for minutes when the API was busy | The run looked frozen | 60-second timeout per request; retries are visible in the log with their wait time |

## Run it

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env        # then put your Gemini API key in .env
.venv\Scripts\python -m src.ingest
.venv\Scripts\python -m src.ask "Can I return tinted paint?"
.venv\Scripts\python -m src.evaluate
.venv\Scripts\python -m pytest
```

Unit tests (21) run without an API key: the model and embeddings are replaced with fakes.

## Next

- Vector database (Qdrant) in Docker, with Docker Compose for the whole app
- A small API (FastAPI)
- CI: tests on every push with GitHub Actions
- Compare embedding models and chat models on the same evaluation set

## Built with

Python, Google Gemini (embeddings and generation), NumPy, pytest.
