"""Metrics dashboard API routes."""

from typing import List

from fastapi import APIRouter

from app.models.schemas import MetricsSummary
from app.services.metrics import get_metrics_summary, get_recent_runs

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/summary", response_model=List[MetricsSummary])
async def metrics_summary():
    return await get_metrics_summary()


@router.get("/recent")
async def recent_runs(limit: int = 50):
    return await get_recent_runs(limit=limit)
