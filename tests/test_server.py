import json

from fastapi.testclient import TestClient

from app.rag import Assistant
from app.server import create_app
from conftest import FakeLLM


def client(pdf, tmp_path):
    return TestClient(create_app(Assistant(FakeLLM(), pdf, tmp_path, min_similarity=0)))


def test_ask_returns_sources_and_writes_audit_log(pdf, tmp_path):
    r = client(pdf, tmp_path).post("/api/ask", json={"question": "What attendance is needed?"})
    assert r.status_code == 200 and r.json()["sources"]
    entry = json.loads((tmp_path / "audit.jsonl").read_text())
    assert entry["pages"] and entry["abstained"] is False


def test_short_question_rejected(pdf, tmp_path):
    assert client(pdf, tmp_path).post("/api/ask", json={"question": "a"}).status_code == 422


def test_page_image_and_bad_page(pdf, tmp_path):
    c = client(pdf, tmp_path)
    assert c.get("/api/page/1", params={"q": "Minimum attendance of 85%"}).content.startswith(b"\x89PNG")
    assert c.get("/api/page/99").status_code == 404


def test_ui_blocks_external_requests(pdf, tmp_path):
    r = client(pdf, tmp_path).get("/")
    assert r.status_code == 200 and "default-src 'self'" in r.headers["content-security-policy"]
