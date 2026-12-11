# Grounded docs assistant

A question-answering assistant over company documents (RAG) that has to prove its answers.

The model may only answer from the retrieved documents, and every answer must cite them word for word. Code checks each quote against the source before the answer is shown. If nothing relevant is found, or a quote cannot be verified, the assistant says so instead of guessing.

The documents describe **DemoDIY**, a fictional home improvement store. All rules in them are invented.

> Work in progress. Planned next: an evaluation set with measured results, a vector database in Docker, an API and CI.

## How it works

1. **Ingest:** each document is split into sections; each section is embedded with Gemini and stored.
2. **Retrieve:** the question is embedded and compared with every section (cosine similarity).
3. **Refuse early:** if the best match is below a threshold, the model is not called at all.
4. **Answer:** the model gets the top sections and returns JSON: answer + citations.
5. **Verify in code:** every citation must point to a section that was shown and quote it word for word. Otherwise the answer is not shown.

## Run it

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env        # then put your Gemini API key in .env
.venv\Scripts\python -m src.ingest
.venv\Scripts\python -m src.ask "Can I return tinted paint?"
.venv\Scripts\python -m pytest
```

## Built with

Python, Google Gemini (embeddings and generation), NumPy, pytest.
