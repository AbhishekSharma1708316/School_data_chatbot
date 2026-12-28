"""All settings in one place. Override any of them with environment variables."""
import os
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PDF_PATH = Path(os.getenv("PDF_PATH", DATA / "document.pdf"))
PDF_URL = "https://nmamit.nitte.edu.in/syllabus/ndu/2022-26/B.Tech_AI&DS_Regulations_2022.pdf"

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen2.5:1.5b")          # 1.5B parameters, under the 4B limit
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 900))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 150))
TOP_K = int(os.getenv("TOP_K", 4))
MIN_SIMILARITY = float(os.getenv("MIN_SIMILARITY", 0.35))    # below this we refuse without calling the LLM
RETRIEVAL = os.getenv("RETRIEVAL", "hybrid")                 # "dense" or "hybrid"


def require_local(url: str) -> str:
    """Refuse to start if the model server is not on this machine."""
    if urlparse(url).hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise RuntimeError(f"On-device only: OLLAMA_URL must be local, got {url}")
    return url
