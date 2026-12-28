import sys
from pathlib import Path

import pymupdf
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from app.retrieve import tokenize  # noqa: E402


class FakeLLM:
    """Stands in for Ollama: bag-of-words vectors and a scripted reply."""
    embed_model = "fake"

    def __init__(self, reply="Minimum attendance is 85% (p. 1)."):
        self.reply, self.prompts = reply, []

    def embed(self, texts, kind="document"):
        vocab = ["attendance", "85", "credits", "160", "elective", "fee"]
        return [[tokenize(t).count(w) + 0.01 for w in vocab] for t in texts]

    def chat(self, system, user):
        self.prompts.append(user)
        return self.reply


@pytest.fixture
def pdf(tmp_path):
    doc = pymupdf.open()
    for text in ("Minimum attendance of 85% is required in each subject.",
                 "The B.Tech degree needs 160 credits in total."):
        doc.new_page().insert_text((72, 72), text)
    path = tmp_path / "doc.pdf"
    doc.save(path)
    return path
