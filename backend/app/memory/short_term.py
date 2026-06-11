"""Short-term conversation memory (in-memory, last N messages)."""

from collections import defaultdict, deque
from datetime import datetime
from typing import Deque, Dict, List

from app.config import get_settings
from app.logging_config import get_logger

logger = get_logger("agent")


class ShortTermMemory:
    """Stores recent conversation messages per session."""

    def __init__(self) -> None:
        self._store: Dict[str, Deque[dict]] = defaultdict(deque)
        self._limit = get_settings().short_term_memory_limit

    def add_message(self, session_id: str, role: str, content: str) -> None:
        self._store[session_id].append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
        })
        while len(self._store[session_id]) > self._limit:
            self._store[session_id].popleft()
        logger.info("Short-term memory: session=%s count=%d", session_id, len(self._store[session_id]))

    def get_messages(self, session_id: str) -> List[dict]:
        return list(self._store.get(session_id, []))

    def get_context_string(self, session_id: str, last_n: int = 10) -> str:
        messages = self.get_messages(session_id)[-last_n:]
        if not messages:
            return ""
        return "\n".join(f"{m['role']}: {m['content']}" for m in messages)

    def clear(self, session_id: str) -> None:
        self._store.pop(session_id, None)

    def get_all_sessions(self) -> Dict[str, List[dict]]:
        return {sid: list(msgs) for sid, msgs in self._store.items()}


_short_term_memory: ShortTermMemory | None = None


def get_short_term_memory() -> ShortTermMemory:
    global _short_term_memory
    if _short_term_memory is None:
        _short_term_memory = ShortTermMemory()
    return _short_term_memory
