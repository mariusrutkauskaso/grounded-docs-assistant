"""Thin wrapper around the Gemini API: embeddings and JSON answers, with retries."""
import json
import os
import time

from google import genai
from google.genai import types

from . import config

_client = None
RETRY_WAITS = [10, 30, 60]  # seconds; Gemini sometimes answers 429 or 503
RETRYABLE = ("429", "500", "503", "504", "DEADLINE_EXCEEDED", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "timed out", "Timeout", "ConnectError")


def client():
    global _client
    if _client is None:
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise SystemExit("GEMINI_API_KEY is not set. Copy .env.example to .env and add your key.")
        # 60 s timeout per request, and no silent retries inside the SDK:
        # retries happen in _with_retries below, where they are printed.
        opts = types.HttpOptions(timeout=60_000)
        try:
            opts = types.HttpOptions(timeout=60_000, retry_options=types.HttpRetryOptions(attempts=1))
        except Exception:
            pass  # older SDK without retry_options
        _client = genai.Client(api_key=key, http_options=opts)
    return _client


def _with_retries(fn):
    for attempt, wait in enumerate([0] + RETRY_WAITS):
        if wait:
            print(f"  Gemini busy, retrying in {wait}s (attempt {attempt + 1})...")
            time.sleep(wait)
        try:
            return fn()
        except Exception as e:  # SDK raises different classes per version
            msg = str(e)
            if "404" in msg or "NOT_FOUND" in msg:
                raise SystemExit(
                    f"Model not available for this API key: {msg[:200]}\n"
                    "Run: python -m src.list_models, then set GEMINI_CHAT_MODEL or GEMINI_EMBED_MODEL in .env")
            if not any(code in msg or code in type(e).__name__ for code in RETRYABLE):
                raise
            print(f"  Gemini error: {type(e).__name__}: {msg[:120]}")
            last = e
    raise last


def embed(texts: list[str], task_type: str) -> list[list[float]]:
    """task_type: RETRIEVAL_DOCUMENT for chunks, RETRIEVAL_QUERY for questions."""
    out = []
    for i in range(0, len(texts), 50):
        batch = texts[i:i + 50]
        resp = _with_retries(lambda: client().models.embed_content(
            model=config.EMBED_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(task_type=task_type),
        ))
        out.extend(e.values for e in resp.embeddings)
    return out


def generate_json(prompt: str) -> dict:
    resp = _with_retries(lambda: client().models.generate_content(
        model=config.CHAT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0),
    ))
    text = (resp.text or "").strip().removeprefix("```json").removesuffix("```").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"_invalid_json": text[:300]}
