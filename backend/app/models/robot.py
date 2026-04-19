import enum
from datetime import datetime

from sqlalchemy import String, Float, Enum as SAEnum, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RobotStatus(str, enum.Enum):
    IDLE = "IDLE"
    MOVING = "MOVING"
    WORKING = "WORKING"
    CHARGING = "CHARGING"
    FAULT = "FAULT"
    OFFLINE = "OFFLINE"


class Robot(Base):
    __tablename__ = "robots"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)  # e.g. "robot-001"
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), default="Origin MK-1")
    status: Mapped[RobotStatus] = mapped_column(
        SAEnum(RobotStatus), default=RobotStatus.OFFLINE, nullable=False
    )

    # Last known position (site coordinates, metres from origin)
    pos_x: Mapped[float] = mapped_column(Float, default=0.0)
    pos_y: Mapped[float] = mapped_column(Float, default=0.0)

    # Last known telemetry snapshot
    battery_pct: Mapped[float] = mapped_column(Float, default=100.0)
    speed_ms: Mapped[float] = mapped_column(Float, default=0.0)       # m/s
    heading_deg: Mapped[float] = mapped_column(Float, default=0.0)    # 0–360

    last_seen: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    telemetry_logs = relationship("TelemetryLog", back_populates="robot", lazy="noload")
    tasks = relationship("Task", back_populates="robot", lazy="noload")
    commands = relationship("Command", back_populates="robot", lazy="noload")

    def __repr__(self) -> str:
        return f"<Robot id={self.id} status={self.status}>"
