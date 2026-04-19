import enum
from datetime import datetime

from sqlalchemy import String, Enum as SAEnum, DateTime, func, ForeignKey, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class CommandType(str, enum.Enum):
    STOP = "STOP"
    MOVE = "MOVE"
    HOME = "HOME"           # Return to base
    CHARGE = "CHARGE"       # Go to charging station
    START_TASK = "START_TASK"
    ABORT_TASK = "ABORT_TASK"
    REBOOT = "REBOOT"


class CommandStatus(str, enum.Enum):
    PENDING = "PENDING"
    SENT = "SENT"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    FAILED = "FAILED"


class Command(Base):
    __tablename__ = "commands"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    robot_id: Mapped[str] = mapped_column(String(50), ForeignKey("robots.id"), nullable=False, index=True)

    command_type: Mapped[CommandType] = mapped_column(SAEnum(CommandType), nullable=False)
    status: Mapped[CommandStatus] = mapped_column(
        SAEnum(CommandStatus), default=CommandStatus.PENDING, nullable=False
    )

    # Command parameters (move target, task config, etc.)
    params: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Who issued it
    issued_by: Mapped[str] = mapped_column(String(100), default="operator")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationship
    robot = relationship("Robot", back_populates="commands")
