import json
import logging

from app.config import settings
from app.models.command import Command
from app.services.redis_client import publish

logger = logging.getLogger(__name__)


async def dispatch_command(cmd: Command) -> None:
    """
    Publish a command to the robot's dedicated Redis channel.
    
    Each robot subscribes to: robosite:command:<robot_id>
    The simulator (and real robots) listen on this channel.
    """
    channel = f"{settings.COMMAND_CHANNEL_PREFIX}{cmd.robot_id}"
    message = {
        "type": "command",
        "command_id": cmd.id,
        "robot_id": cmd.robot_id,
        "command_type": cmd.command_type.value,
        "params": cmd.params or {},
    }
    await publish(channel, message)
    logger.info(f"Dispatched command {cmd.command_type.value} to {cmd.robot_id} via {channel}")
