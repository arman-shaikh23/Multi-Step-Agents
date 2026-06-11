"""RAG / Knowledge base API routes."""

import uuid
from pathlib import Path
from typing import List

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import UPLOADS_DIR, get_settings
from app.logging_config import get_logger
from app.models.schemas import DocumentInfo
from app.rag.chroma_store import get_chroma_store
from app.rag.pdf_processor import process_pdf

router = APIRouter(prefix="/knowledge", tags=["knowledge"])
logger = get_logger("app")

ALLOWED_EXTENSIONS = {".pdf"}
MAX_SIZE = get_settings().max_upload_size_mb * 1024 * 1024


@router.post("/upload", response_model=DocumentInfo)
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    content = await file.read()
    if len(content) > MAX_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size: {get_settings().max_upload_size_mb}MB",
        )

    if not content[:4] == b"%PDF":
        raise HTTPException(status_code=400, detail="Invalid PDF file")

    file_id = str(uuid.uuid4())
    file_path = UPLOADS_DIR / f"{file_id}.pdf"
    file_path.write_bytes(content)

    try:
        chunks = process_pdf(file_path)
        if not chunks:
            raise HTTPException(status_code=400, detail="Could not extract text from PDF")

        chroma = get_chroma_store()
        doc_id = chroma.add_document(file.filename, chunks, len(content))
        docs = chroma.list_documents()
        doc = next((d for d in docs if d["id"] == doc_id), None)

        from datetime import datetime
        return DocumentInfo(
            id=doc_id,
            filename=file.filename,
            chunk_count=len(chunks),
            uploaded_at=datetime.fromisoformat(doc["uploaded_at"]) if doc else datetime.utcnow(),
            size_bytes=len(content),
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("PDF upload failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Processing failed: {exc}")
    finally:
        file_path.unlink(missing_ok=True)


@router.get("/documents", response_model=List[DocumentInfo])
async def list_documents():
    chroma = get_chroma_store()
    docs = chroma.list_documents()
    from datetime import datetime
    return [
        DocumentInfo(
            id=d["id"],
            filename=d["filename"],
            chunk_count=d["chunk_count"],
            uploaded_at=datetime.fromisoformat(d["uploaded_at"]),
            size_bytes=d["size_bytes"],
        )
        for d in docs
    ]


@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    chroma = get_chroma_store()
    if not chroma.delete_document(doc_id):
        raise HTTPException(status_code=404, detail="Document not found")
    return {"status": "deleted"}


@router.get("/stats")
async def knowledge_stats():
    chroma = get_chroma_store()
    return {
        "document_count": len(chroma.list_documents()),
        "chunk_count": chroma.get_chunk_count(),
    }
