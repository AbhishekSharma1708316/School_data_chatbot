"""Thin client for Ollama running on this machine. No API keys, no cloud."""
import httpx

from . import config


class Ollama:
    def __init__(self, url=config.OLLAMA_URL, model=config.LLM_MODEL, embed_model=config.EMBED_MODEL):
        self.model, self.embed_model = model, embed_model
        # trust_env=False: never route a local call through a system proxy
        self.http = httpx.Client(base_url=config.require_local(url), timeout=600, trust_env=False)

    def _post(self, path, body):
        try:
            r = self.http.post(path, json=body)
            r.raise_for_status()
        except httpx.HTTPError as e:
            raise RuntimeError(f"Ollama call failed ({e}). Is Ollama running and the model pulled?") from e
        return r.json()

    def embed(self, texts: list[str], kind: str = "document") -> list[list[float]]:
        # nomic-embed-text expects a task prefix
        prefix = f"search_{kind}: " if self.embed_model.startswith("nomic") else ""
        out = []
        for i in range(0, len(texts), 32):
            batch = [prefix + t for t in texts[i:i + 32]]
            out += self._post("/api/embed", {"model": self.embed_model, "input": batch})["embeddings"]
        return out

    def chat(self, system: str, user: str) -> str:
        body = {"model": self.model, "stream": False, "keep_alive": "10m",
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                "options": {"temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 220}}
        return self._post("/api/chat", body)["message"]["content"].strip()
