from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.task import Task
from app.models.telemetry import TelemetryLog
from app.schemas.command import TaskOut
from app.schemas.robot import TelemetryOut

tasks_router = APIRouter(prefix="/tasks", tags=["tasks"])
telemetry_router = APIRouter(prefix="/telemetry", tags=["telemetry"])


@tasks_router.get("/", response_model=List[TaskOut], summary="List all tasks")
async def list_tasks(
    robot_id: str | None = Query(default=None),
    limit: int = Query(default=100, le=500),
    db: AsyncSession = Depends(get_db),
):
    q = select(Task).order_by(Task.created_at.desc()).limit(limit)
    if robot_id:
        q = q.where(Task.robot_id == robot_id)
    result = await db.execute(q)
    return result.scalars().all()


@telemetry_router.get("/history", response_model=List[TelemetryOut],
                      summary="Get telemetry history for a robot")
async def get_telemetry_history(
    robot_id: str = Query(..., description="Robot ID to fetch telemetry for"),
    limit: int = Query(default=200, le=1000),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(TelemetryLog)
        .where(TelemetryLog.robot_id == robot_id)
        .order_by(TelemetryLog.timestamp.desc())
        .limit(limit)
    )
    rows = result.scalars().all()
    return list(reversed(rows))  # Return chronological order
