"""PDF text extraction and chunking."""

import re
from pathlib import Path
from typing import List

from pypdf import PdfReader

from app.logging_config import get_logger

logger = get_logger("app")

CHUNK_SIZE = 512
CHUNK_OVERLAP = 64


def extract_text_from_pdf(file_path: Path) -> str:
    reader = PdfReader(str(file_path))
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)
    full_text = "\n".join(pages)
    logger.info("Extracted %d chars from PDF: %s", len(full_text), file_path.name)
    return full_text


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk.strip())
        start = end - overlap

    return chunks


def process_pdf(file_path: Path) -> List[str]:
    text = extract_text_from_pdf(file_path)
    return chunk_text(text)
