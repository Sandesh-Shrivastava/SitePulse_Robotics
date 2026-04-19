import logging
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.robot import Robot, RobotStatus
from app.models.telemetry import TelemetryLog
from app.schemas.robot import TelemetryPayload
from app.services.redis_client import publish

logger = logging.getLogger(__name__)


async def process_telemetry(payload: TelemetryPayload, db: AsyncSession) -> dict:
    """
    Full telemetry pipeline:
      1. Validate (done by Pydantic at call site)
      2. Update robot snapshot in DB
      3. Persist TelemetryLog record
      4. Publish to Redis for dashboard broadcast
      5. Return the broadcast-ready dict
    """
    now = datetime.now(timezone.utc)

    # ── Step 1: Upsert robot snapshot ──────────────────────────────────────────
    robot = await db.get(Robot, payload.robot_id)
    if robot is None:
        # Auto-register unknown robots (edge devices can connect before DB seed)
        robot = Robot(
            id=payload.robot_id,
            name=f"Robot {payload.robot_id}",
        )
        db.add(robot)
        logger.warning(f"Auto-registered unknown robot: {payload.robot_id}")

    robot.status = payload.status
    robot.pos_x = payload.pos_x
    robot.pos_y = payload.pos_y
    robot.speed_ms = payload.speed_ms
    robot.heading_deg = payload.heading_deg
    robot.battery_pct = payload.battery_pct
    robot.last_seen = now

    # ── Step 2: Persist telemetry log ──────────────────────────────────────────
    log = TelemetryLog(
        robot_id=payload.robot_id,
        timestamp=payload.timestamp,
        pos_x=payload.pos_x,
        pos_y=payload.pos_y,
        speed_ms=payload.speed_ms,
        heading_deg=payload.heading_deg,
        battery_pct=payload.battery_pct,
        accel_x=payload.accel_x,
        accel_y=payload.accel_y,
        accel_z=payload.accel_z,
        payload=payload.payload,
    )
    db.add(log)
    await db.flush()

    # ── Step 3: Build broadcast message ───────────────────────────────────────
    broadcast_msg = {
        "type": "telemetry",
        "robot_id": payload.robot_id,
        "timestamp": payload.timestamp.isoformat(),
        "status": payload.status.value,
        "pos_x": payload.pos_x,
        "pos_y": payload.pos_y,
        "speed_ms": payload.speed_ms,
        "heading_deg": payload.heading_deg,
        "battery_pct": payload.battery_pct,
    }

    # ── Step 4: Publish to Redis ───────────────────────────────────────────────
    await publish(settings.TELEMETRY_CHANNEL, broadcast_msg)

    # Alert logic — low battery
    if payload.battery_pct < 15.0:
        alert = {
            "type": "alert",
            "severity": "warning",
            "robot_id": payload.robot_id,
            "message": f"Low battery: {payload.battery_pct:.1f}%",
            "timestamp": now.isoformat(),
        }
        await publish(settings.TELEMETRY_CHANNEL, alert)

    return broadcast_msg
