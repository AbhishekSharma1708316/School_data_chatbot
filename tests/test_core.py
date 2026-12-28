import numpy as np
import pytest

from app import config
from app.ingest import chunk_pdf, split_text
from app.rag import Assistant, REFUSAL
from app.retrieve import Retriever
from conftest import FakeLLM


def test_split_respects_size_and_covers_text():
    text = " ".join(f"word{i}." for i in range(400))
    parts = split_text(text, 200, 40)
    assert len(parts) > 1 and all(len(p) <= 200 for p in parts)
    assert "word0." in parts[0] and "word399." in parts[-1]


def test_split_rejects_bad_overlap():
    with pytest.raises(ValueError):
        split_text("abc", 10, 8)


def test_chunks_keep_page_numbers(pdf):
    assert [c["page"] for c in chunk_pdf(pdf)] == [1, 2]


def test_hybrid_rescues_exact_keyword():
    chunks = [{"page": 1, "text": "general rules"}, {"page": 2, "text": "condonation of attendance"}]
    r = Retriever(chunks, np.array([[1.0, 0.0], [0.0, 1.0]]))
    assert r.search("condonation", [1, 0], 1, "dense")[0]["page"] == 1
    assert r.search("condonation", [0.7, 0.7], 1, "hybrid")[0]["page"] == 2


def test_unknown_retrieval_mode():
    with pytest.raises(ValueError):
        Retriever([{"page": 1, "text": "a"}], np.eye(1)).search("a", [1], 1, "magic")


def test_answer_cites_the_right_page(pdf, tmp_path):
    llm = FakeLLM()
    result = Assistant(llm, pdf, tmp_path, min_similarity=0.2).ask("What attendance is needed?")
    assert not result["abstained"] and result["sources"][0]["page"] == 1
    assert "[page 1]" in llm.prompts[0]


@pytest.mark.parametrize("reply", ["NOT_FOUND", "The document does not mention this."])
def test_refusals_are_normalised(pdf, tmp_path, reply):
    result = Assistant(FakeLLM(reply), pdf, tmp_path, min_similarity=0).ask("Hostel fee?")
    assert result["abstained"] and result["answer"] == REFUSAL


def test_weak_match_never_reaches_the_model(pdf, tmp_path):
    llm = FakeLLM()
    assert Assistant(llm, pdf, tmp_path, min_similarity=1.1).ask("Anything?")["abstained"]
    assert llm.prompts == []


def test_index_is_cached(pdf, tmp_path):
    Assistant(FakeLLM(), pdf, tmp_path)

    class NoEmbed(FakeLLM):
        def embed(self, *a, **k):
            raise AssertionError("should have used the cache")

    Assistant(NoEmbed(), pdf, tmp_path)


def test_cloud_model_server_is_rejected():
    with pytest.raises(RuntimeError):
        config.require_local("https://api.example.com")
