"""Agent metrics persistence and aggregation."""

from typing import Any, Dict, List

from sqlalchemy import func, select

from app.logging_config import get_logger
from app.memory.database import async_session_factory
from app.memory.models import AgentMetric
from app.models.schemas import AgentRunResult, MetricsSummary

logger = get_logger("metrics")


async def save_metric(
    run_id: str,
    session_id: str,
    query: str,
    result: AgentRunResult,
) -> None:
    usage = result.token_usage
    async with async_session_factory() as session:
        metric = AgentMetric(
            run_id=run_id,
            session_id=session_id,
            framework=result.framework.value,
            query=query,
            response=result.response[:5000],
            latency_ms=result.latency_ms,
            input_tokens=usage.get("input_tokens", 0),
            output_tokens=usage.get("output_tokens", 0),
            cost_usd=result.cost_estimate_usd,
            tool_calls_count=len(result.tool_calls),
            memory_retrievals=result.memory_retrievals,
            retrieval_time_ms=result.retrieval_time_ms,
            tool_execution_time_ms=result.tool_execution_time_ms,
        )
        session.add(metric)
        await session.commit()

    logger.info(
        "Metric saved: framework=%s latency=%.1fms tools=%d",
        result.framework.value,
        result.latency_ms,
        len(result.tool_calls),
    )


async def get_metrics_summary(limit: int = 100) -> List[MetricsSummary]:
    async with async_session_factory() as session:
        stmt = (
            select(
                AgentMetric.framework,
                func.avg(AgentMetric.latency_ms).label("avg_latency"),
                func.avg(AgentMetric.input_tokens + AgentMetric.output_tokens).label("avg_tokens"),
                func.count(AgentMetric.id).label("total_runs"),
                func.avg(AgentMetric.tool_calls_count).label("avg_tool_calls"),
                func.avg(AgentMetric.cost_usd).label("avg_cost"),
            )
            .group_by(AgentMetric.framework)
            .limit(limit)
        )
        result = await session.execute(stmt)
        rows = result.all()

    return [
        MetricsSummary(
            framework=row.framework,
            avg_latency_ms=round(row.avg_latency or 0, 2),
            avg_tokens=round(row.avg_tokens or 0, 2),
            total_runs=row.total_runs or 0,
            avg_tool_calls=round(row.avg_tool_calls or 0, 2),
            avg_cost_usd=round(row.avg_cost or 0, 6),
        )
        for row in rows
    ]


async def get_recent_runs(limit: int = 50) -> List[Dict[str, Any]]:
    async with async_session_factory() as session:
        stmt = (
            select(AgentMetric)
            .order_by(AgentMetric.created_at.desc())
            .limit(limit)
        )
        result = await session.execute(stmt)
        metrics = result.scalars().all()

    return [
        {
            "id": m.id,
            "run_id": m.run_id,
            "framework": m.framework,
            "query": m.query[:200],
            "latency_ms": m.latency_ms,
            "input_tokens": m.input_tokens,
            "output_tokens": m.output_tokens,
            "cost_usd": m.cost_usd,
            "tool_calls_count": m.tool_calls_count,
            "created_at": m.created_at.isoformat(),
        }
        for m in metrics
    ]
