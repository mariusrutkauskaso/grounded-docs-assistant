"""Vector store: chunk metadata in JSON, vectors in a numpy file.

Kept deliberately simple for a small document set. A later step moves this
into a vector database running in Docker.
"""
import json
from pathlib import Path

import numpy as np


def save(index_dir: Path, chunks: list[dict], vectors: list[list[float]], embed_model: str) -> None:
    index_dir.mkdir(parents=True, exist_ok=True)
    matrix = np.asarray(vectors, dtype=np.float32)
    matrix /= np.linalg.norm(matrix, axis=1, keepdims=True)
    np.save(index_dir / "vectors.npy", matrix)
    meta = {"embed_model": embed_model, "chunks": chunks}
    (index_dir / "chunks.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


def load(index_dir: Path):
    if not (index_dir / "vectors.npy").exists():
        raise SystemExit("No index found. Run: python -m src.ingest")
    meta = json.loads((index_dir / "chunks.json").read_text(encoding="utf-8"))
    return meta, np.load(index_dir / "vectors.npy")


def search(matrix: np.ndarray, query_vec: list[float], top_k: int) -> list[tuple[int, float]]:
    q = np.asarray(query_vec, dtype=np.float32)
    q /= np.linalg.norm(q)
    scores = matrix @ q
    order = np.argsort(-scores)[:top_k]
    return [(int(i), float(scores[i])) for i in order]
