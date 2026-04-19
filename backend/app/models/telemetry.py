from datetime import datetime

from sqlalchemy import String, Float, DateTime, func, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TelemetryLog(Base):
    """Time-series telemetry record stored every tick from each robot."""
    __tablename__ = "telemetry_logs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    robot_id: Mapped[str] = mapped_column(String(50), ForeignKey("robots.id"), nullable=False, index=True)

    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    # Position
    pos_x: Mapped[float] = mapped_column(Float, nullable=False)
    pos_y: Mapped[float] = mapped_column(Float, nullable=False)

    # Motion
    speed_ms: Mapped[float] = mapped_column(Float, default=0.0)
    heading_deg: Mapped[float] = mapped_column(Float, default=0.0)

    # Power
    battery_pct: Mapped[float] = mapped_column(Float, nullable=False)

    # IMU (acceleration in m/s²)
    accel_x: Mapped[float] = mapped_column(Float, default=0.0)
    accel_y: Mapped[float] = mapped_column(Float, default=0.0)
    accel_z: Mapped[float] = mapped_column(Float, default=9.81)

    # Extra payload (sensor-specific data, fault codes, etc.)
    payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Relationship
    robot = relationship("Robot", back_populates="telemetry_logs")

    def __repr__(self) -> str:
        return f"<TelemetryLog robot={self.robot_id} t={self.timestamp}>"
