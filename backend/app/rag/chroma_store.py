"""ChromaDB vector store for document retrieval."""

import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import chromadb

from app.config import get_settings
from app.logging_config import get_logger
from app.rag.embeddings import embed_query, embed_texts

logger = get_logger("app")

COLLECTION_NAME = "knowledge_base"


class ChromaStore:
    """Manages document chunks in ChromaDB."""

    def __init__(self) -> None:
        settings = get_settings()
        Path(settings.chroma_persist_dir).mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        self._collection = self._client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        self._documents: Dict[str, Dict[str, Any]] = {}

    def add_document(
        self,
        filename: str,
        chunks: List[str],
        size_bytes: int,
    ) -> str:
        doc_id = str(uuid.uuid4())
        embeddings = embed_texts(chunks)
        ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
        metadatas = [
            {"doc_id": doc_id, "filename": filename, "chunk_index": i}
            for i in range(len(chunks))
        ]

        self._collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas,
        )

        self._documents[doc_id] = {
            "id": doc_id,
            "filename": filename,
            "chunk_count": len(chunks),
            "uploaded_at": datetime.utcnow().isoformat(),
            "size_bytes": size_bytes,
        }
        logger.info("Document indexed: %s (%d chunks)", filename, len(chunks))
        return doc_id

    def query(self, query_text: str, top_k: int = 4) -> tuple[List[Dict[str, str]], float]:
        start = time.perf_counter()
        embedding = embed_query(query_text)
        results = self._collection.query(
            query_embeddings=[embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        sources = []
        if results and results["documents"]:
            for i, doc in enumerate(results["documents"][0]):
                meta = results["metadatas"][0][i] if results["metadatas"] else {}
                distance = results["distances"][0][i] if results["distances"] else 0
                sources.append({
                    "content": doc,
                    "filename": meta.get("filename", "unknown"),
                    "chunk_index": str(meta.get("chunk_index", 0)),
                    "relevance": str(round(1 - distance, 4)),
                })

        duration_ms = (time.perf_counter() - start) * 1000
        logger.info("RAG retrieval: query='%s' results=%d (%.1fms)", query_text[:50], len(sources), duration_ms)
        return sources, duration_ms

    def list_documents(self) -> List[Dict[str, Any]]:
        return list(self._documents.values())

    def delete_document(self, doc_id: str) -> bool:
        if doc_id not in self._documents:
            return False
        try:
            existing = self._collection.get(where={"doc_id": doc_id})
            if existing and existing["ids"]:
                self._collection.delete(ids=existing["ids"])
            del self._documents[doc_id]
            return True
        except Exception as exc:
            logger.error("Failed to delete document %s: %s", doc_id, exc)
            return False

    def get_chunk_count(self) -> int:
        return self._collection.count()


_chroma_store: Optional[ChromaStore] = None


def get_chroma_store() -> ChromaStore:
    global _chroma_store
    if _chroma_store is None:
        _chroma_store = ChromaStore()
    return _chroma_store
