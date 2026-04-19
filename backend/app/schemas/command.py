from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.models.command import CommandType, CommandStatus
from app.models.task import TaskType, TaskStatus


# ── Command Schemas ───────────────────────────────────────────────────────────

class CommandCreate(BaseModel):
    """Request body: operator dispatches a command to a robot."""
    robot_id: str
    command_type: CommandType
    params: Optional[dict] = None
    notes: Optional[str] = None


class CommandOut(BaseModel):
    id: int
    robot_id: str
    command_type: CommandType
    status: CommandStatus
    params: Optional[dict]
    issued_by: str
    notes: Optional[str]
    issued_at: datetime
    acknowledged_at: Optional[datetime]
    model_config = {"from_attributes": True}


# ── Task Schemas ──────────────────────────────────────────────────────────────

class TaskOut(BaseModel):
    id: int
    robot_id: str
    task_type: TaskType
    status: TaskStatus
    target_x: Optional[float]
    target_y: Optional[float]
    description: Optional[str]
    progress_pct: float
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    model_config = {"from_attributes": True}
