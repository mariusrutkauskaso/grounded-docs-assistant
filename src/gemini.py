"""Thin wrapper around the Gemini API: embeddings and JSON answers, with retries."""
import json
import os
import time

from google import genai
from google.genai import types

from . import config

_client = None
RETRY_WAITS = [5, 15, 30]  # seconds; Gemini sometimes answers 429 or 503


def client():
    global _client
    if _client is None:
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise SystemExit("GEMINI_API_KEY is not set. Copy .env.example to .env and add your key.")
        _client = genai.Client(api_key=key)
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
            if not any(code in msg for code in ("429", "503", "500", "UNAVAILABLE", "RESOURCE_EXHAUSTED")):
                raise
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
