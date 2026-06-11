"""Memory management API routes."""

from typing import List, Optional

from fastapi import APIRouter, HTTPException

from app.memory.long_term import get_long_term_memory
from app.memory.short_term import get_short_term_memory
from app.models.schemas import MemoryEntry, MemorySearchRequest

router = APIRouter(prefix="/memory", tags=["memory"])


@router.get("/long-term", response_model=List[dict])
async def list_long_term_memory(session_id: Optional[str] = None, limit: int = 50):
    store = get_long_term_memory()
    return await store.get_recent(session_id=session_id, limit=limit)


@router.post("/long-term", response_model=dict)
async def save_memory(entry: MemoryEntry):
    store = get_long_term_memory()
    entry_id = await store.save(
        session_id=entry.session_id,
        content=entry.content,
        category=entry.category,
        importance=entry.importance,
    )
    return {"id": entry_id, "status": "saved"}


@router.post("/search", response_model=List[dict])
async def search_memory(request: MemorySearchRequest):
    store = get_long_term_memory()
    return await store.search(
        query=request.query,
        session_id=request.session_id,
        limit=request.limit,
    )


@router.delete("/long-term/{memory_id}")
async def delete_memory(memory_id: int):
    store = get_long_term_memory()
    deleted = await store.delete(memory_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Memory not found")
    return {"status": "deleted"}


@router.get("/short-term/{session_id}")
async def get_short_term(session_id: str):
    stm = get_short_term_memory()
    return stm.get_messages(session_id)


@router.delete("/short-term/{session_id}")
async def clear_short_term(session_id: str):
    stm = get_short_term_memory()
    stm.clear(session_id)
    return {"status": "cleared"}
