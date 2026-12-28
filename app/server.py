"""FastAPI app. Run: uvicorn app.server:app"""
from pathlib import Path

import pymupdf
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

from .llm import Ollama
from .rag import Assistant

STATIC = Path(__file__).parent / "static"


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


def create_app(assistant=None) -> FastAPI:
    app = FastAPI(title="DocuMind (on-device)")
    state = {"assistant": assistant}

    def get() -> Assistant:
        if state["assistant"] is None:
            try:
                state["assistant"] = Assistant(Ollama())
            except (RuntimeError, ValueError) as e:
                raise HTTPException(503, str(e))
        return state["assistant"]

    @app.middleware("http")
    async def no_external_requests(request, call_next):
        response = await call_next(request)
        if not request.url.path.startswith(("/docs", "/openapi")):
            # the browser itself blocks any call that would leave this machine
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'")
        return response

    @app.get("/")
    def home():
        return FileResponse(STATIC / "index.html")

    @app.post("/api/ask")
    def ask(body: Question):
        a = get()
        try:
            result = a.ask(body.question)
        except RuntimeError as e:
            raise HTTPException(503, str(e))
        a.log(body.question, result)
        return result

    @app.get("/api/page/{number}")
    def page_image(number: int, q: str = Query("", max_length=1000)):
        """The cited page as an image, with the retrieved passage highlighted."""
        a = get()
        if not a.pdf_path.exists():
            raise HTTPException(404, "No document")
        with pymupdf.open(a.pdf_path) as doc:
            if not 1 <= number <= doc.page_count:
                raise HTTPException(404, "No such page")
            page = doc[number - 1]
            for line in q.split("\n"):
                if len(line.strip()) > 12:
                    for box in page.search_for(line.strip()):
                        page.add_highlight_annot(box)
            return Response(page.get_pixmap(dpi=110).tobytes("png"), media_type="image/png")

    return app


app = create_app()
