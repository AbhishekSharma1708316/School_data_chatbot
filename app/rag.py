"""The assistant: index once, then retrieve -> gate -> answer -> cite."""
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from . import config
from .ingest import chunk_pdf
from .retrieve import Retriever

SYSTEM = ("You answer questions about one university regulations document. Use ONLY the passages given. "
          "Answer in one or two sentences, quote numbers exactly, and end with the page as (p. N). "
          "If the passages do not state the answer, reply with exactly NOT_FOUND. Never guess.")
REFUSAL = "Not found in this document."
ABSTAIN = re.compile(r"not[_ ]found|not (?:mentioned|stated|specified|provided|given|in the (?:document|passages))"
                     r"|do(?:es)? not (?:state|mention|specify|contain|provide)", re.I)


def build_prompt(question: str, hits: list[dict]) -> str:
    passages = "\n\n".join(f"[page {h['page']}]\n{h['text']}" for h in hits)
    return f"Passages:\n{passages}\n\nQuestion: {question}\nAnswer:"


class Assistant:
    def __init__(self, llm, pdf_path=config.PDF_PATH, cache_dir=config.DATA,
                 retrieval=config.RETRIEVAL, top_k=config.TOP_K, min_similarity=config.MIN_SIMILARITY):
        self.llm, self.pdf_path, self.cache_dir = llm, Path(pdf_path), Path(cache_dir)
        self.retrieval, self.top_k, self.min_similarity = retrieval, top_k, min_similarity
        self.retriever = None
        if self.pdf_path.exists():
            self.index()

    def index(self) -> int:
        """Embed the PDF, reusing the cache when file, model and chunking are unchanged."""
        key = hashlib.sha256(self.pdf_path.read_bytes() +
                             f"{getattr(self.llm, 'embed_model', '')}|{config.CHUNK_SIZE}|{config.CHUNK_OVERLAP}".encode()
                             ).hexdigest()[:16]
        cache = self.cache_dir / f"index-{key}.npz"
        if cache.exists():
            saved = np.load(cache)
            chunks, vectors = json.loads(str(saved["chunks"])), saved["vectors"]
        else:
            chunks = chunk_pdf(self.pdf_path)
            if not chunks:
                raise ValueError("No text found. Scanned PDFs need OCR first.")
            vectors = np.asarray(self.llm.embed([c["text"] for c in chunks]), dtype=np.float32)
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            np.savez(cache, chunks=json.dumps(chunks), vectors=vectors)
        self.retriever = Retriever(chunks, vectors)
        return len(chunks)

    def ask(self, question: str) -> dict:
        if self.retriever is None:
            raise RuntimeError(f"No document indexed. Expected a PDF at {self.pdf_path}")
        start = time.perf_counter()
        query_vector = self.llm.embed([question], kind="query")[0]
        hits = self.retriever.search(question, query_vector, self.top_k, self.retrieval)
        best = max((h["similarity"] for h in hits), default=0.0)
        raw = self.llm.chat(SYSTEM, build_prompt(question, hits)) if best >= self.min_similarity else "NOT_FOUND"
        abstained = bool(ABSTAIN.search(raw))
        return {"answer": REFUSAL if abstained else raw, "abstained": abstained, "sources": hits,
                "best_similarity": best, "seconds": round(time.perf_counter() - start, 2)}

    def log(self, question: str, result: dict) -> None:
        """Local audit trail: what was asked, which pages were used, and whether it refused."""
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        entry = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "question": question,
                 "pages": [h["page"] for h in result["sources"]], "abstained": result["abstained"],
                 "seconds": result["seconds"]}
        with open(self.cache_dir / "audit.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
