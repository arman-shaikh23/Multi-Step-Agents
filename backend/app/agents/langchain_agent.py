"""LangChain agent with tool calling, memory, and retrieval."""

import json
import time
from typing import Any, Dict, List

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import StructuredTool
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from pydantic import BaseModel, Field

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


class CalculatorInput(BaseModel):
    operation: str = Field(description="Operation: add, subtract, multiply, divide, percentage, power, sqrt, evaluate")
    a: float = Field(default=0, description="First operand")
    b: float = Field(default=0, description="Second operand")
    expression: str = Field(default="", description="Expression for evaluate")


class SearchInput(BaseModel):
    query: str = Field(description="Search query")
    max_results: int = Field(default=5, description="Max results")


class MemoryInput(BaseModel):
    action: str = Field(description="read, write, or search")
    content: str = Field(default="", description="Content to save")
    query: str = Field(default="", description="Search query")
    category: str = Field(default="fact", description="Memory category")


class LangChainAgent:
    """LangChain tool-calling agent with modern APIs."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def _build_tools(self, session_id: str) -> List[StructuredTool]:
        memory_executor = MemoryToolExecutor(get_long_term_memory(), session_id)

        async def calc_fn(operation: str, a: float = 0, b: float = 0, expression: str = "") -> str:
            return execute_calculator({"operation": operation, "a": a, "b": b, "expression": expression})

        async def search_fn(query: str, max_results: int = 5) -> str:
            return execute_search({"query": query, "max_results": max_results})

        async def memory_fn(action: str, content: str = "", query: str = "", category: str = "fact") -> str:
            return await memory_executor.execute({
                "action": action, "content": content, "query": query, "category": category,
            })

        return [
            StructuredTool.from_function(
                coroutine=calc_fn,
                name="calculator",
                description="Perform mathematical calculations",
                args_schema=CalculatorInput,
            ),
            StructuredTool.from_function(
                coroutine=search_fn,
                name="web_search",
                description="Search the web for current information",
                args_schema=SearchInput,
            ),
            StructuredTool.from_function(
                coroutine=memory_fn,
                name="memory",
                description="Read, write, or search long-term memory",
                args_schema=MemoryInput,
            ),
        ]

    async def run(self, ctx: AgentContext) -> str:
        ctx.framework = FrameworkType.LANGCHAIN
        context = await ctx.load_context()
        ctx.add_reasoning("init", "Initializing LangChain tool-calling agent")

        llm = ChatNVIDIA(
            model=self.settings.default_model,
            api_key=self.settings.nvidia_nim_api_key,
            temperature=0.2,
            max_completion_tokens=1024,
        )

        tools = self._build_tools(ctx.session_id)

        prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT + "\n\nMemory context:\n{memory_context}\n\nDocument context:\n{rag_context}"),
            MessagesPlaceholder("chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder("agent_scratchpad"),
        ])

        agent = create_tool_calling_agent(llm, tools, prompt)
        executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=False,
            max_iterations=self.settings.agent_max_iterations,
            handle_parsing_errors=True,
            return_intermediate_steps=True,
        )

        chat_history = []
        if context["history"]:
            for line in context["history"].split("\n"):
                if line.startswith("user:"):
                    chat_history.append(HumanMessage(content=line[5:].strip()))
                elif line.startswith("assistant:"):
                    chat_history.append(AIMessage(content=line[10:].strip()))

        start = time.perf_counter()
        result = await executor.ainvoke({
            "input": ctx.query,
            "memory_context": context["memory_context"] or "None",
            "rag_context": context["rag_context"] or "None",
            "chat_history": chat_history,
        })
        duration = (time.perf_counter() - start) * 1000

        for step in result.get("intermediate_steps", []):
            action, observation = step
            tool_duration = duration / max(len(result.get("intermediate_steps", [])), 1)
            ctx.add_tool_call(
                action.tool,
                action.tool_input if isinstance(action.tool_input, dict) else {"input": str(action.tool_input)},
                str(observation),
                tool_duration,
            )
            ctx.add_reasoning("tool", f"LangChain called {action.tool}")

        response = result.get("output", "No response generated")

        if ctx.sources:
            citations = ", ".join(f"{s['filename']}" for s in ctx.sources[:3])
            response += f"\n\n**Sources:** {citations}"

        nim = get_nim_client()
        estimated_tokens = len(ctx.query.split()) * 2 + len(response.split()) * 2
        nim._total_input_tokens += estimated_tokens // 2
        nim._total_output_tokens += estimated_tokens // 2

        ctx.add_reasoning("final", f"LangChain agent completed in {duration:.0f}ms")
        logger.info("LangChain agent completed: %d tool calls", len(ctx.tool_calls))
        return response
