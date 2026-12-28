"""Dense (cosine) and hybrid (dense + BM25, merged by reciprocal rank fusion) retrieval."""
import math
import re
from collections import Counter

import numpy as np


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class BM25:
    def __init__(self, texts, k1=1.5, b=0.75):
        self.docs = [Counter(tokenize(t)) for t in texts]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.lengths) / max(len(self.lengths), 1) or 1.0
        df = Counter(word for d in self.docs for word in d)
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}
        self.k1, self.b = k1, b

    def scores(self, query: str) -> np.ndarray:
        words = tokenize(query)
        out = np.zeros(len(self.docs))
        for i, (doc, length) in enumerate(zip(self.docs, self.lengths)):
            norm = self.k1 * (1 - self.b + self.b * length / self.avg)
            out[i] = sum(self.idf.get(w, 0) * doc[w] * (self.k1 + 1) / (doc[w] + norm)
                         for w in words if w in doc)
        return out


class Retriever:
    def __init__(self, chunks: list[dict], vectors: np.ndarray):
        self.chunks = chunks
        self.vectors = normalise(vectors)
        self.bm25 = BM25([c["text"] for c in chunks])

    def search(self, query: str, query_vector, k: int, mode: str) -> list[dict]:
        if mode not in {"dense", "hybrid"}:
            raise ValueError(f"unknown retrieval mode: {mode}")
        sims = self.vectors @ normalise(np.asarray([query_vector]))[0]
        order = np.argsort(-sims)
        if mode == "hybrid":
            fused = Counter()
            keyword = self.bm25.scores(query)
            for ranking in (order[:20], [i for i in np.argsort(-keyword)[:20] if keyword[i] > 0]):
                for rank, i in enumerate(ranking):
                    fused[int(i)] += 1 / (60 + rank)
            order = [i for i, _ in fused.most_common()]
        return [{**self.chunks[int(i)], "similarity": round(float(sims[i]), 4)} for i in order[:k]]


def normalise(v) -> np.ndarray:
    v = np.asarray(v, dtype=np.float32)
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)
