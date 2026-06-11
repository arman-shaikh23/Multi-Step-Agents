"""Agent orchestrator - runs agents and collects comparison results."""

import asyncio
import time
from typing import List

from app.agents.base import AgentContext, generate_run_id
from app.agents.langchain_agent import LangChainAgent
from app.agents.llamaindex_agent import LlamaIndexAgent
from app.agents.pure_sdk_agent import PureSDKAgent
from app.logging_config import get_logger
from app.models.schemas import AgentRunRequest, AgentRunResponse, AgentRunResult, FrameworkType
from app.services.metrics import save_metric
from app.services.nim_client import get_nim_client

logger = get_logger("agent")

AGENT_MAP = {
    FrameworkType.LANGCHAIN: LangChainAgent,
    FrameworkType.LLAMAINDEX: LlamaIndexAgent,
    FrameworkType.PURE_SDK: PureSDKAgent,
}


class AgentOrchestrator:
    """Coordinates multi-framework agent execution."""

    async def _run_single(
        self, framework: FrameworkType, request: AgentRunRequest
    ) -> AgentRunResult:
        get_nim_client().reset_token_counts()
        ctx = AgentContext(
            query=request.query,
            session_id=request.session_id,
            use_memory=request.use_memory,
            use_rag=request.use_rag,
            framework=framework,
        )

        try:
            agent_class = AGENT_MAP[framework]
            agent = agent_class()
            response = await agent.run(ctx)
            ctx.save_conversation(response)
            return ctx.build_result(response)
        except Exception as exc:
            logger.error("Agent %s failed: %s", framework.value, exc, exc_info=True)
            return ctx.build_result(
                response=f"Agent execution failed: {exc}",
                error=str(exc),
            )

    def _resolve_frameworks(self, request: AgentRunRequest) -> List[FrameworkType]:
        if FrameworkType.ALL in request.frameworks:
            return [FrameworkType.LANGCHAIN, FrameworkType.LLAMAINDEX, FrameworkType.PURE_SDK]
        return [f for f in request.frameworks if f != FrameworkType.ALL]

    async def run(self, request: AgentRunRequest) -> AgentRunResponse:
        run_id = generate_run_id()
        frameworks = self._resolve_frameworks(request)
        start = time.perf_counter()

        logger.info(
            "Starting agent run %s: frameworks=%s query='%s'",
            run_id, [f.value for f in frameworks], request.query[:100],
        )

        tasks = [self._run_single(fw, request) for fw in frameworks]
        results = await asyncio.gather(*tasks)

        for result in results:
            await save_metric(run_id, request.session_id, request.query, result)

        total_latency = (time.perf_counter() - start) * 1000

        return AgentRunResponse(
            query=request.query,
            session_id=request.session_id,
            results=list(results),
            total_latency_ms=round(total_latency, 2),
            run_id=run_id,
        )


_orchestrator: AgentOrchestrator | None = None


def get_orchestrator() -> AgentOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = AgentOrchestrator()
    return _orchestrator
