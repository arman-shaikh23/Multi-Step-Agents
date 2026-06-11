"""Long-term memory stored in SQLite with keyword search."""

import re
from typing import Any, Dict, List, Optional

from sqlalchemy import delete, select

from app.logging_config import get_logger
from app.memory.database import async_session_factory
from app.memory.models import LongTermMemory

logger = get_logger("agent")


class LongTermMemoryStore:
    """Persistent memory for user preferences, facts, and conversations."""

    async def save(
        self,
        session_id: str,
        content: str,
        category: str = "fact",
        importance: float = 0.5,
    ) -> int:
        async with async_session_factory() as session:
            entry = LongTermMemory(
                session_id=session_id,
                category=category,
                content=content,
                importance=importance,
            )
            session.add(entry)
            await session.commit()
            await session.refresh(entry)
            logger.info("Long-term memory saved: id=%d session=%s", entry.id, session_id)
            return entry.id

    async def get_recent(
        self, session_id: Optional[str] = None, limit: int = 20
    ) -> List[Dict[str, Any]]:
        async with async_session_factory() as session:
            stmt = select(LongTermMemory).order_by(LongTermMemory.created_at.desc()).limit(limit)
            if session_id:
                stmt = stmt.where(LongTermMemory.session_id == session_id)
            result = await session.execute(stmt)
            entries = result.scalars().all()
            return [
                {
                    "id": e.id,
                    "session_id": e.session_id,
                    "category": e.category,
                    "content": e.content,
                    "importance": e.importance,
                    "created_at": e.created_at.isoformat(),
                }
                for e in entries
            ]

    async def search(
        self,
        query: str,
        session_id: Optional[str] = None,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        async with async_session_factory() as session:
            stmt = select(LongTermMemory)
            if session_id:
                stmt = stmt.where(LongTermMemory.session_id == session_id)
            result = await session.execute(stmt)
            entries = result.scalars().all()

        query_terms = set(re.findall(r"\w+", query.lower()))
        scored = []
        for entry in entries:
            content_lower = entry.content.lower()
            content_terms = set(re.findall(r"\w+", content_lower))
            overlap = len(query_terms & content_terms)
            if overlap > 0 or query.lower() in content_lower:
                score = overlap / max(len(query_terms), 1)
                if query.lower() in content_lower:
                    score += 0.5
                scored.append((score, entry))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            {
                "id": e.id,
                "session_id": e.session_id,
                "category": e.category,
                "content": e.content,
                "importance": e.importance,
                "score": round(s, 3),
                "created_at": e.created_at.isoformat(),
            }
            for s, e in scored[:limit]
        ]

    async def delete(self, memory_id: int) -> bool:
        async with async_session_factory() as session:
            result = await session.execute(
                delete(LongTermMemory).where(LongTermMemory.id == memory_id)
            )
            await session.commit()
            return result.rowcount > 0

    async def get_all(self, limit: int = 100) -> List[Dict[str, Any]]:
        return await self.get_recent(session_id=None, limit=limit)


_long_term_memory: Optional[LongTermMemoryStore] = None


def get_long_term_memory() -> LongTermMemoryStore:
    global _long_term_memory
    if _long_term_memory is None:
        _long_term_memory = LongTermMemoryStore()
    return _long_term_memory
