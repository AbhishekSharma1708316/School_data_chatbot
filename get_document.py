"""One-time download of the public source document (needs internet only here)."""
import httpx

from app import config
from app.ingest import extract_pages

config.DATA.mkdir(exist_ok=True)
if not config.PDF_PATH.exists():
    r = httpx.get(config.PDF_URL, follow_redirects=True, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    if not r.content.startswith(b"%PDF"):
        raise SystemExit(f"Not a PDF. Download it in your browser and save it as {config.PDF_PATH}")
    config.PDF_PATH.write_bytes(r.content)
pages = len(extract_pages(config.PDF_PATH))
print(f"{config.PDF_PATH}: {pages} pages")
if pages < 40:
    raise SystemExit("The assignment needs a document of at least 40 pages.")
