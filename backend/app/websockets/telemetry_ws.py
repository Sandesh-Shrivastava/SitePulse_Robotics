import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import ValidationError

from app.database import AsyncSessionLocal
from app.schemas.robot import TelemetryPayload
from app.services.telemetry_pipeline import process_telemetry

logger = logging.getLogger(__name__)

router = APIRouter(tags=["websockets"])


@router.websocket("/ws/telemetry")
async def telemetry_ws(websocket: WebSocket):
    """
    WebSocket endpoint for robots to stream telemetry.
    
    Protocol:
      - Robot connects: ws://host/ws/telemetry
      - Robot sends JSON frames (TelemetryPayload schema) at ~1Hz
      - Server responds with {"ack": true, "robot_id": "..."}
      - On validation error: {"error": "..."}
    """
    await websocket.accept()
    client = websocket.client
    logger.info(f"Robot connected: {client}")

    try:
        async for raw in websocket.iter_text():
            try:
                data = json.loads(raw)
                payload = TelemetryPayload(**data)

                async with AsyncSessionLocal() as db:
                    await process_telemetry(payload, db)
                    await db.commit()

                await websocket.send_json({"ack": True, "robot_id": payload.robot_id})

            except ValidationError as exc:
                logger.warning(f"Invalid telemetry from {client}: {exc.errors()}")
                await websocket.send_json({"error": str(exc.errors())})
            except json.JSONDecodeError:
                await websocket.send_json({"error": "Invalid JSON"})

    except WebSocketDisconnect:
        logger.info(f"Robot disconnected: {client}")
