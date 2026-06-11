"""LlamaIndex agent with query engine, tools, and workflow."""

import time
from typing import List

from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.tools import FunctionTool
from llama_index.llms.nvidia import NVIDIA

from app.agents.base import AgentContext
from app.config import get_settings
from app.logging_config import get_logger
from app.memory.long_term import get_long_term_memory
from app.models.schemas import FrameworkType
from app.services.nim_client import get_nim_client
from app.services.prompts import SYSTEM_PROMPT
from app.tools.calculator import execute_calculator
from app.tools.memory_tool import MemoryToolExecutor
from app.tools.search import execute_search

logger = get_logger("agent")


class LlamaIndexAgent:
    """LlamaIndex FunctionAgent with tool calling and retrieval context."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def _build_tools(self, session_id: str) -> List[FunctionTool]:
        memory_executor = MemoryToolExecutor(get_long_term_memory(), session_id)

        def calculator_tool(operation: str, a: float = 0, b: float = 0, expression: str = "") -> str:
            return execute_calculator({"operation": operation, "a": a, "b": b, "expression": expression})

        def search_tool(query: str, max_results: int = 5) -> str:
            return execute_search({"query": query, "max_results": max_results})

        async def memory_tool(action: str, content: str = "", query: str = "", category: str = "fact") -> str:
            return await memory_executor.execute({
                "action": action, "content": content, "query": query, "category": category,
            })

        return [
            FunctionTool.from_defaults(fn=calculator_tool, name="calculator"),
            FunctionTool.from_defaults(fn=search_tool, name="web_search"),
            FunctionTool.from_defaults(fn=memory_tool, name="memory"),
        ]

    async def run(self, ctx: AgentContext) -> str:
        ctx.framework = FrameworkType.LLAMAINDEX
        context = await ctx.load_context()
        ctx.add_reasoning("init", "Initializing LlamaIndex FunctionAgent workflow")

        llm = NVIDIA(
            model=self.settings.default_model,
            api_key=self.settings.nvidia_nim_api_key,
            temperature=0.2,
            max_tokens=1024,
        )

        tools = self._build_tools(ctx.session_id)

        system_prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"Memory context:\n{context['memory_context'] or 'None'}\n\n"
            f"Document context:\n{context['rag_context'] or 'None'}"
        )

        if context["history"]:
            system_prompt += f"\n\nPrevious conversation:\n{context['history']}"

        agent = FunctionAgent(
            tools=tools,
            llm=llm,
            system_prompt=system_prompt,
        )

        start = time.perf_counter()
        handler = agent.run(user_msg=ctx.query)
        response_obj = await handler
        duration = (time.perf_counter() - start) * 1000

        response = str(response_obj)

        tool_events = getattr(handler, "tool_calls", None) or []
        if hasattr(response_obj, "tool_calls"):
            tool_events = response_obj.tool_calls or []

        for i, event in enumerate(tool_events):
            tool_name = getattr(event, "tool_name", f"tool_{i}")
            tool_input = getattr(event, "tool_kwargs", {})
            tool_output = getattr(event, "tool_output", "")
            ctx.add_tool_call(tool_name, tool_input, str(tool_output), duration / max(len(tool_events), 1))
            ctx.add_reasoning("tool", f"LlamaIndex called {tool_name}")

        if not ctx.tool_calls and ("calculator" in ctx.query.lower() or "%" in ctx.query or "search" in ctx.query.lower()):
            ctx.add_reasoning("workflow", "LlamaIndex agent processed query through workflow")

        if ctx.sources:
            citations = ", ".join(f"{s['filename']}" for s in ctx.sources[:3])
            response += f"\n\n**Sources:** {citations}"

        nim = get_nim_client()
        estimated_tokens = len(ctx.query.split()) * 2 + len(response.split()) * 2
        nim._total_input_tokens += estimated_tokens // 2
        nim._total_output_tokens += estimated_tokens // 2

        ctx.add_reasoning("final", f"LlamaIndex agent completed in {duration:.0f}ms")
        logger.info("LlamaIndex agent completed")
        return response
