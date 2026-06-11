"""Pure SDK agent - manual planner/tool loop without frameworks."""

import json
import re
import time
from typing import Any, Dict, List, Optional

from app.agents.base import AgentContext
from app.config import get_settings
from app.logging_config import get_logger
from app.models.schemas import FrameworkType
from app.services.nim_client import get_nim_client
from app.services.prompts import (
    PLANNER_PROMPT,
    REASONING_PROMPT,
    SYSTEM_PROMPT,
    TOOL_SELECTOR_PROMPT,
)
from app.tools import TOOL_EXECUTORS
from app.tools.memory_tool import MemoryToolExecutor

logger = get_logger("agent")


class PureSDKAgent:
    """
    Educational agent implementation showing the classic agent loop:
    Planner → Tool Selector → Tool Execution → Observation → Reasoning → Final Answer
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.nim = get_nim_client()

    async def _execute_tool(
        self, ctx: AgentContext, tool_name: str, params: Dict[str, Any]
    ) -> str:
        start = time.perf_counter()
        if tool_name == "memory":
            executor = MemoryToolExecutor(
                memory_store=__import__("app.memory.long_term", fromlist=["get_long_term_memory"]).get_long_term_memory(),
                session_id=ctx.session_id,
            )
            output = await executor.execute(params)
        elif tool_name in TOOL_EXECUTORS:
            output = TOOL_EXECUTORS[tool_name](params)
        else:
            output = f"Unknown tool: {tool_name}"

        duration = (time.perf_counter() - start) * 1000
        ctx.add_tool_call(tool_name, params, output, duration)
        return output

    def _parse_json(self, text: str) -> Dict[str, Any]:
        text = text.strip()
        match = re.search(r"\{[\s\S]*\}", text)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        return {}

    async def run(self, ctx: AgentContext) -> str:
        ctx.framework = FrameworkType.PURE_SDK
        context = await ctx.load_context()

        ctx.add_reasoning("init", f"Starting Pure SDK agent loop for: {ctx.query}")

        # Phase 1: Planner
        plan_prompt = PLANNER_PROMPT.format(
            query=ctx.query,
            memory_context=context["memory_context"] or "None",
            rag_context=context["rag_context"] or "None",
        )
        plan_text, plan_latency = await self.nim.simple_completion(
            "You are a planning module. Output valid JSON only.",
            plan_prompt,
        )
        plan_data = self._parse_json(plan_text)
        steps = plan_data.get("steps", [ctx.query])
        ctx.add_reasoning("plan", f"Plan created ({plan_latency:.0f}ms): {json.dumps(plan_data)}")

        observations: List[str] = []

        # Phase 2-4: Tool loop per step
        max_iter = self.settings.agent_max_iterations
        for i, step in enumerate(steps[:max_iter]):
            ctx.add_reasoning("step", f"Executing step {i + 1}: {step}")

            selector_prompt = TOOL_SELECTOR_PROMPT.format(
                step=step,
                observations="\n".join(observations[-3:]) or "None",
            )
            selector_text, _ = await self.nim.simple_completion(
                "You are a tool selector. Output valid JSON only.",
                selector_prompt,
            )
            selector_data = self._parse_json(selector_text)
            tool_name = selector_data.get("tool", "none")
            params = selector_data.get("parameters", {})

            ctx.add_reasoning("tool_select", f"Selected tool: {tool_name} with params: {params}")

            if tool_name and tool_name != "none":
                observation = await self._execute_tool(ctx, tool_name, params)
                observations.append(f"[{tool_name}] {observation}")
                ctx.add_reasoning("observation", f"Tool output: {observation[:500]}")
            else:
                ctx.add_reasoning("observation", "No tool needed for this step")

        # Phase 5: Final reasoning
        reasoning_prompt = REASONING_PROMPT.format(
            query=ctx.query,
            plan=json.dumps(steps),
            observations="\n".join(observations) or "No tool observations",
            memory_context=context["memory_context"] or "None",
            rag_context=context["rag_context"] or "None",
        )

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
        ]
        if context["history"]:
            messages.append({"role": "user", "content": f"Previous conversation:\n{context['history']}"})
        messages.append({"role": "user", "content": reasoning_prompt})

        final_response, _, _ = await self.nim.chat_completion(messages)
        ctx.add_reasoning("final", "Generated final answer")

        if ctx.sources:
            citations = ", ".join(
                f"{s['filename']} (chunk {s['chunk_index']})" for s in ctx.sources[:3]
            )
            final_response += f"\n\n**Sources:** {citations}"

        logger.info("Pure SDK agent completed: %d tool calls", len(ctx.tool_calls))
        return final_response
