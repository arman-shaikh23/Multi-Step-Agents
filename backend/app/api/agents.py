"""Agent playground API routes."""

from fastapi import APIRouter, Request

from app.agents.orchestrator import get_orchestrator
from app.config import get_settings
from app.models.schemas import AgentRunRequest, AgentRunResponse
from app.rate_limit import limiter

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/run", response_model=AgentRunResponse)
@limiter.limit(f"{get_settings().rate_limit_per_minute}/minute")
async def run_agents(request: Request, body: AgentRunRequest) -> AgentRunResponse:
    orchestrator = get_orchestrator()
    return await orchestrator.run(body)
