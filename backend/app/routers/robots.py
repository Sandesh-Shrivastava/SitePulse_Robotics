from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.robot import Robot
from app.schemas.robot import RobotSummary, RobotDetail

router = APIRouter(prefix="/robots", tags=["robots"])


@router.get("/", response_model=List[RobotSummary], summary="List all robots")
async def list_robots(db: AsyncSession = Depends(get_db)):
    """Return all robots with their latest telemetry snapshot."""
    result = await db.execute(select(Robot).order_by(Robot.id))
    return result.scalars().all()


@router.get("/{robot_id}", response_model=RobotDetail, summary="Get robot by ID")
async def get_robot(robot_id: str, db: AsyncSession = Depends(get_db)):
    robot = await db.get(Robot, robot_id)
    if not robot:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Robot '{robot_id}' not found")
    return robot
