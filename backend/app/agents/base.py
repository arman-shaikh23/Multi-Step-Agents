"""Base agent context and shared utilities."""

import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from app.memory.long_term import get_long_term_memory
from app.memory.short_term import get_short_term_memory
from app.models.schemas import AgentRunResult, FrameworkType, ReasoningStep, ToolCallRecord
from app.rag.chroma_store import get_chroma_store
from app.services.nim_client import get_nim_client
from app.services.prompts import SYSTEM_PROMPT
from app.tools.memory_tool import MemoryToolExecutor


@dataclass
class AgentContext:
    query: str
    session_id: str
    use_memory: bool = True
    use_rag: bool = False
    framework: FrameworkType = FrameworkType.PURE_SDK
    tool_calls: List[ToolCallRecord] = field(default_factory=list)
    reasoning_steps: List[ReasoningStep] = field(default_factory=list)
    sources: List[Dict[str, str]] = field(default_factory=list)
    memory_retrievals: int = 0
    retrieval_time_ms: float = 0.0
    tool_execution_time_ms: float = 0.0
    start_time: float = field(default_factory=time.perf_counter)

    async def load_context(self) -> Dict[str, str]:
        memory_context = ""
        rag_context = ""

        if self.use_memory:
            ltm = get_long_term_memory()
            memories = await ltm.search(self.query, self.session_id, limit=5)
            self.memory_retrievals = len(memories)
            if memories:
                memory_context = "\n".join(f"- {m['content']}" for m in memories)

        if self.use_rag:
            chroma = get_chroma_store()
            sources, retrieval_ms = chroma.query(self.query, top_k=4)
            self.retrieval_time_ms = retrieval_ms
            self.sources = sources
            if sources:
                rag_context = "\n".join(
                    f"[{s['filename']}] {s['content'][:300]}" for s in sources
                )

        stm = get_short_term_memory()
        history = stm.get_context_string(self.session_id, last_n=6)
        return {
            "memory_context": memory_context,
            "rag_context": rag_context,
            "history": history,
        }

    def add_reasoning(self, step_type: str, content: str) -> None:
        self.reasoning_steps.append(ReasoningStep(
            step=len(self.reasoning_steps) + 1,
            type=step_type,
            content=content,
        ))

    def add_tool_call(self, name: str, input_data: dict, output: str, duration_ms: float) -> None:
        self.tool_calls.append(ToolCallRecord(
            tool_name=name,
            input=input_data,
            output=output[:2000],
            duration_ms=duration_ms,
        ))
        self.tool_execution_time_ms += duration_ms

    def build_result(self, response: str, error: Optional[str] = None) -> AgentRunResult:
        nim = get_nim_client()
        latency_ms = (time.perf_counter() - self.start_time) * 1000
        return AgentRunResult(
            framework=self.framework,
            response=response,
            tool_calls=self.tool_calls,
            reasoning_steps=self.reasoning_steps,
            latency_ms=round(latency_ms, 2),
            token_usage=nim.get_token_usage(),
            cost_estimate_usd=nim.estimate_cost(),
            memory_retrievals=self.memory_retrievals,
            retrieval_time_ms=round(self.retrieval_time_ms, 2),
            tool_execution_time_ms=round(self.tool_execution_time_ms, 2),
            sources=self.sources,
            error=error,
        )

    def save_conversation(self, response: str) -> None:
        stm = get_short_term_memory()
        stm.add_message(self.session_id, "user", self.query)
        stm.add_message(self.session_id, "assistant", response)


def generate_run_id() -> str:
    return str(uuid.uuid4())[:12]
