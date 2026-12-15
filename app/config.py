"""Settings, read from the environment (and from .env if present)."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POLICIES_DIR = ROOT / "policies"
DATA_DIR = ROOT / "data"
UI_FILE = ROOT / "ui" / "index.html"


def _load_dotenv() -> None:
    env = ROOT / ".env"
    if not env.exists():
        return
    for line in env.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_dotenv()

LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "mock")
LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "").rstrip("/")
LLM_API_KEY = os.environ.get("LLM_API_KEY", "")
LLM_MODEL = os.environ.get("LLM_MODEL", "")
MAX_TOKENS = int(os.environ.get("MAX_TOKENS", "4000"))
TEMPERATURE = float(os.environ.get("TEMPERATURE", "1.0"))
TOP_DOCUMENTS = int(os.environ.get("TOP_DOCUMENTS", "6"))
DOCUMENT_CHARS = int(os.environ.get("DOCUMENT_CHARS", "2500"))
