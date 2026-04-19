from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.command import Command, CommandStatus
from app.models.robot import Robot
from app.schemas.command import CommandCreate, CommandOut
from app.services.command_dispatcher import dispatch_command

router = APIRouter(prefix="/commands", tags=["commands"])


@router.post("/", response_model=CommandOut, status_code=status.HTTP_201_CREATED,
             summary="Dispatch a command to a robot")
async def create_command(body: CommandCreate, db: AsyncSession = Depends(get_db)):
    # Validate robot exists
    robot = await db.get(Robot, body.robot_id)
    if not robot:
        raise HTTPException(status_code=404, detail=f"Robot '{body.robot_id}' not found")

    # Persist command record
    cmd = Command(
        robot_id=body.robot_id,
        command_type=body.command_type,
        params=body.params,
        notes=body.notes,
        status=CommandStatus.PENDING,
    )
    db.add(cmd)
    await db.flush()  # get the auto-generated id

    # Dispatch to robot via Redis pub/sub
    await dispatch_command(cmd)

    cmd.status = CommandStatus.SENT
    return cmd


@router.get("/{robot_id}", response_model=List[CommandOut], summary="Get command history for a robot")
async def get_commands(robot_id: str, limit: int = 50, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Command)
        .where(Command.robot_id == robot_id)
        .order_by(Command.issued_at.desc())
        .limit(limit)
    )
    return result.scalars().all()
