from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models.robot import RobotStatus


# ── Robot Schemas ──────────────────────────────────────────────────────────────

class RobotBase(BaseModel):
    id: str
    name: str
    model: str
    status: RobotStatus
    pos_x: float
    pos_y: float
    battery_pct: float
    speed_ms: float
    heading_deg: float
    last_seen: Optional[datetime]


class RobotSummary(RobotBase):
    """Lightweight robot record for list views."""
    model_config = {"from_attributes": True}


class RobotDetail(RobotBase):
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Telemetry Schemas ─────────────────────────────────────────────────────────

class TelemetryPayload(BaseModel):
    """Incoming telemetry frame from a robot (via WebSocket)."""
    robot_id: str = Field(..., description="Unique robot identifier")
    timestamp: datetime
    pos_x: float
    pos_y: float
    speed_ms: float = 0.0
    heading_deg: float = 0.0
    battery_pct: float = Field(..., ge=0.0, le=100.0)
    accel_x: float = 0.0
    accel_y: float = 0.0
    accel_z: float = 9.81
    status: RobotStatus = RobotStatus.IDLE
    payload: Optional[dict] = None


class TelemetryOut(BaseModel):
    id: int
    robot_id: str
    timestamp: datetime
    pos_x: float
    pos_y: float
    speed_ms: float
    heading_deg: float
    battery_pct: float
    accel_x: float
    accel_y: float
    accel_z: float
    payload: Optional[dict]
    model_config = {"from_attributes": True}
