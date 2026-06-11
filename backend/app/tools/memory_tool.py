"""Memory tool for reading, writing, and searching long-term memory."""

import json
from typing import Any, Dict

from app.logging_config import get_logger

logger = get_logger("agent")

MEMORY_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "memory",
        "description": (
            "Read, write, or search long-term memory for user preferences and important facts."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["read", "write", "search"],
                    "description": "Memory action to perform",
                },
                "content": {
                    "type": "string",
                    "description": "Content to save (for write action)",
                },
                "query": {
                    "type": "string",
                    "description": "Search query (for search action)",
                },
                "category": {
                    "type": "string",
                    "description": "Category for memory entry (preference, fact, conversation)",
                },
            },
            "required": ["action"],
        },
    },
}


class MemoryToolExecutor:
    """Executes memory tool actions using the long-term memory store."""

    def __init__(self, memory_store, session_id: str = "default") -> None:
        self.memory_store = memory_store
        self.session_id = session_id

    async def execute(self, params: Dict[str, Any]) -> str:
        action = params.get("action", "read")

        if action == "read":
            entries = await self.memory_store.get_recent(
                session_id=self.session_id, limit=10
            )
            if not entries:
                return "No memories stored yet."
            return "\n".join(
                f"- [{e['category']}] {e['content']}" for e in entries
            )

        if action == "write":
            content = params.get("content", "").strip()
            if not content:
                return "Error: Content is required for write action"
            category = params.get("category", "fact")
            entry_id = await self.memory_store.save(
                session_id=self.session_id,
                content=content,
                category=category,
            )
            logger.info("Memory saved: id=%s category=%s", entry_id, category)
            return f"Memory saved successfully (id={entry_id})"

        if action == "search":
            query = params.get("query", "").strip()
            if not query:
                return "Error: Query is required for search action"
            results = await self.memory_store.search(
                query=query,
                session_id=self.session_id,
                limit=5,
            )
            if not results:
                return f"No memories found matching: {query}"
            return "\n".join(
                f"- [{r['category']}] {r['content']} (score: {r.get('score', 'N/A')})"
                for r in results
            )

        return f"Error: Unknown action '{action}'"
