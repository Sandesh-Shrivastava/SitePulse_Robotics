import asyncio
import json
import logging
from typing import Set

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.config import settings
from app.services.redis_client import get_redis

logger = logging.getLogger(__name__)

router = APIRouter(tags=["websockets"])

# Active dashboard connections
_connections: Set[WebSocket] = set()


async def broadcast_to_dashboards(message: dict):
    """Send a message to all connected operator dashboards."""
    dead = set()
    for ws in _connections:
        try:
            await ws.send_json(message)
        except Exception:
            dead.add(ws)
    _connections.difference_update(dead)


@router.websocket("/ws/operator")
async def operator_ws(websocket: WebSocket):
    """
    WebSocket endpoint for operator dashboards to receive real-time updates.
    
    - Dashboard connects: ws://host/ws/operator
    - Server broadcasts telemetry and alerts from Redis pub/sub
    - Dashboard can send ping frames to keep alive
    """
    await websocket.accept()
    _connections.add(websocket)
    logger.info(f"Dashboard connected: {websocket.client} | Total: {len(_connections)}")

    # Subscribe task runs in parallel with the receive loop
    subscribe_task = asyncio.create_task(_redis_listener(websocket))

    try:
        async for _ in websocket.iter_text():
            # Ignore incoming frames (ping/pong handled by starlette)
            pass
    except WebSocketDisconnect:
        logger.info(f"Dashboard disconnected: {websocket.client}")
    finally:
        subscribe_task.cancel()
        _connections.discard(websocket)


async def _redis_listener(websocket: WebSocket):
    """Subscribe to the telemetry Redis channel and forward to this dashboard."""
    r = await get_redis()
    pubsub = r.pubsub()
    await pubsub.subscribe(settings.TELEMETRY_CHANNEL)

    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                try:
                    data = json.loads(message["data"])
                    await websocket.send_json(data)
                except Exception as exc:
                    logger.debug(f"Failed to forward to dashboard: {exc}")
    except asyncio.CancelledError:
        pass
    finally:
        await pubsub.unsubscribe(settings.TELEMETRY_CHANNEL)
        await pubsub.aclose()
