"""Memory system tests."""

import pytest

from app.memory.long_term import LongTermMemoryStore
from app.memory.short_term import ShortTermMemory


class TestShortTermMemory:
    def test_add_and_retrieve(self):
        stm = ShortTermMemory()
        stm._limit = 5
        for i in range(7):
            stm.add_message("test", "user", f"message {i}")
        messages = stm.get_messages("test")
        assert len(messages) == 5
        assert messages[0]["content"] == "message 2"

    def test_context_string(self):
        stm = ShortTermMemory()
        stm.add_message("s1", "user", "hello")
        stm.add_message("s1", "assistant", "hi there")
        ctx = stm.get_context_string("s1")
        assert "hello" in ctx
        assert "hi there" in ctx


@pytest.mark.asyncio
class TestLongTermMemory:
    async def test_save_and_search(self):
        store = LongTermMemoryStore()
        entry_id = await store.save("session1", "User prefers dark mode", "preference")
        assert entry_id > 0

        results = await store.search("dark mode", session_id="session1")
        assert len(results) >= 1
        assert "dark mode" in results[0]["content"].lower()

    async def test_get_recent(self):
        store = LongTermMemoryStore()
        await store.save("s2", "Important fact about AI agents", "fact")
        recent = await store.get_recent(session_id="s2")
        assert len(recent) >= 1
