"""PDF -> page-aware chunks. A chunk never crosses a page, so every citation is one exact page."""
import pymupdf

from . import config


def extract_pages(path) -> list[str]:
    with pymupdf.open(path) as doc:
        return [page.get_text("text", sort=True) for page in doc]


def split_text(text: str, size: int, overlap: int) -> list[str]:
    """Split on a line or sentence end near `size`; neighbours share about `overlap` characters."""
    if overlap >= size // 2:
        raise ValueError("overlap must be less than half of size")
    text = "\n".join(" ".join(line.split()) for line in text.splitlines() if line.strip())
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            cut = max(text.rfind("\n", start + size // 2, end), text.rfind(". ", start + size // 2, end))
            if cut > 0:
                end = cut + 1
        chunks.append(text[start:end].strip())
        if end == len(text):
            break
        start = end - overlap
    return [c for c in chunks if c]


def chunk_pdf(path, size=config.CHUNK_SIZE, overlap=config.CHUNK_OVERLAP) -> list[dict]:
    return [{"page": number, "text": piece}
            for number, text in enumerate(extract_pages(path), 1)
            for piece in split_text(text, size, overlap)]
