"""Settings, read from environment variables (and .env if present)."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DOCS_DIR = ROOT / "data" / "docs"
INDEX_DIR = ROOT / "data" / "index"

CHAT_MODEL = os.getenv("GEMINI_CHAT_MODEL", "gemini-3.5-flash-lite")
EMBED_MODEL = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001")

# Below this similarity the best source is treated as "not found" and the
# assistant refuses instead of guessing. Tuned later with the evaluation set.
MIN_SCORE = float(os.getenv("MIN_SCORE", "0.55"))
TOP_K = int(os.getenv("TOP_K", "4"))
