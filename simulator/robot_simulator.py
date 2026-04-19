"""
RoboSite Robot Simulator
========================
Simulates N construction robots sending realistic telemetry to the backend
WebSocket endpoint. Each robot runs as an independent asyncio task.

Simulated behaviours:
- Smooth movement with momentum (not teleporting)
- Battery drain while moving, slow charge when CHARGING
- Random task assignment and state transitions
- Occasional faults and recoveries
- Command handling (STOP / MOVE / HOME / CHARGE)

Run:
    python robot_simulator.py

Environment:
    BACKEND_WS_URL  — WebSocket URL (default: ws://backend:8000/ws/telemetry)
    REDIS_URL       — Redis URL for receiving commands (default: redis://redis:6379/0)
    NUM_ROBOTS      — Number of robots to simulate (default: 5)
    TICK_RATE_HZ    — Telemetry ticks per second (default: 1)
"""

import asyncio
import json
import logging
import math
import os
import random
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

import redis.asyncio as aioredis
import websockets

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | [%(name)s] %(message)s"
)
logger = logging.getLogger("simulator")

BACKEND_WS_URL = os.getenv("BACKEND_WS_URL", "ws://backend:8000/ws/telemetry")
REDIS_URL      = os.getenv("REDIS_URL", "redis://redis:6379/0")
NUM_ROBOTS     = int(os.getenv("NUM_ROBOTS", "5"))
TICK_RATE_HZ   = float(os.getenv("TICK_RATE_HZ", "1"))
TICK_INTERVAL  = 1.0 / TICK_RATE_HZ

# Site boundaries (metres)
SITE_WIDTH  = 100.0
SITE_HEIGHT = 80.0
CHARGING_X  = 80.0
CHARGING_Y  = 10.0


class Status(str, Enum):
    IDLE     = "IDLE"
    MOVING   = "MOVING"
    WORKING  = "WORKING"
    CHARGING = "CHARGING"
    FAULT    = "FAULT"
    OFFLINE  = "OFFLINE"


@dataclass
class RobotState:
    robot_id: str
    name: str

    # Position
    x: float = field(default_factory=lambda: random.uniform(5, 90))
    y: float = field(default_factory=lambda: random.uniform(5, 70))
    vx: float = 0.0   # velocity components (m/s)
    vy: float = 0.0

    # Orientation
    heading: float = field(default_factory=lambda: random.uniform(0, 360))

    # Power
    battery: float = field(default_factory=lambda: random.uniform(40, 100))

    # State
    status: Status = Status.IDLE
    fault_countdown: int = 0

    # Movement goal
    target_x: float | None = None
    target_y: float | None = None

    # Command queue (set by Redis listener)
    pending_command: dict | None = None


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


class RobotSimulator:
    """A single robot agent — manages its own state machine and telemetry loop."""

    def __init__(self, state: RobotState):
        self.s = state
        self._log = logging.getLogger(f"robot.{state.robot_id}")
        self._stop = False

    # ── State machine tick ────────────────────────────────────────────────────

    def _tick(self):
        s = self.s

        # Process pending commands first
        if s.pending_command:
            self._handle_command(s.pending_command)
            s.pending_command = None

        # Fault recovery
        if s.status == Status.FAULT:
            s.fault_countdown -= 1
            if s.fault_countdown <= 0:
                s.status = Status.IDLE
                self._log.info("Recovered from fault → IDLE")
            return

        # Random fault injection (1% chance per tick)
        if random.random() < 0.01 and s.status not in (Status.CHARGING, Status.FAULT):
            s.status = Status.FAULT
            s.fault_countdown = random.randint(3, 10)
            s.vx = s.vy = 0.0
            self._log.warning("⚠️  Fault injected!")
            return

        # Low battery → head to charger
        if s.battery < 15.0 and s.status not in (Status.CHARGING, Status.MOVING):
            self._go_charge()

        if s.status == Status.IDLE:
            # Randomly pick a new destination or start working
            choice = random.random()
            if choice < 0.3:
                s.target_x = random.uniform(10, 90)
                s.target_y = random.uniform(10, 70)
                s.status = Status.MOVING
                self._log.info(f"New target: ({s.target_x:.1f}, {s.target_y:.1f})")
            elif choice < 0.5:
                s.status = Status.WORKING
                self._log.info("Started WORKING")

        elif s.status == Status.MOVING:
            self._move_toward_target()

        elif s.status == Status.WORKING:
            # Drain battery faster while working
            s.battery -= random.uniform(0.3, 0.8)
            s.battery = max(0, s.battery)
            if random.random() < 0.05:  # 5% chance task done
                s.status = Status.IDLE
                self._log.info("Task complete → IDLE")

        elif s.status == Status.CHARGING:
            s.battery += random.uniform(1.5, 3.0)
            s.battery = min(100.0, s.battery)
            s.vx = s.vy = 0.0
            if s.battery >= 95.0:
                s.status = Status.IDLE
                self._log.info("Fully charged → IDLE")

        # Drain from moving
        if s.status == Status.MOVING:
            speed = math.sqrt(s.vx**2 + s.vy**2)
            s.battery -= speed * 0.01
            s.battery = max(0, s.battery)

    def _move_toward_target(self):
        s = self.s
        if s.target_x is None or s.target_y is None:
            s.status = Status.IDLE
            return

        dx = s.target_x - s.x
        dy = s.target_y - s.y
        dist = math.sqrt(dx**2 + dy**2)

        if dist < 1.0:
            s.x = s.target_x
            s.y = s.target_y
            s.vx = s.vy = 0.0
            s.target_x = s.target_y = None
            s.status = Status.IDLE
            self._log.info("Reached target → IDLE")
            return

        speed = min(3.0, dist)  # max 3 m/s
        s.vx = (dx / dist) * speed
        s.vy = (dy / dist) * speed

        s.x = clamp(s.x + s.vx * TICK_INTERVAL, 0, SITE_WIDTH)
        s.y = clamp(s.y + s.vy * TICK_INTERVAL, 0, SITE_HEIGHT)

        # Update heading
        s.heading = (math.degrees(math.atan2(dy, dx)) + 360) % 360

    def _go_charge(self):
        s = self.s
        s.target_x = CHARGING_X
        s.target_y = CHARGING_Y
        s.status = Status.MOVING
        self._log.info("🔋 Low battery — heading to charger")

    def _handle_command(self, cmd: dict):
        s = self.s
        ctype = cmd.get("command_type", "")
        params = cmd.get("params", {})
        self._log.info(f"📥 Command received: {ctype} params={params}")

        if ctype == "STOP":
            s.vx = s.vy = 0.0
            s.target_x = s.target_y = None
            s.status = Status.IDLE
        elif ctype == "MOVE":
            s.target_x = float(params.get("x", s.x))
            s.target_y = float(params.get("y", s.y))
            s.status = Status.MOVING
        elif ctype in ("HOME", "CHARGE"):
            self._go_charge()
            if ctype == "CHARGE":
                s.status = Status.CHARGING
        elif ctype == "REBOOT":
            s.status = Status.OFFLINE
            asyncio.get_event_loop().create_task(self._reboot_sequence())

    async def _reboot_sequence(self):
        await asyncio.sleep(5)
        self.s.status = Status.IDLE
        self._log.info("Reboot complete → IDLE")

    # ── Telemetry frame ───────────────────────────────────────────────────────

    def _build_frame(self) -> dict:
        s = self.s
        speed = math.sqrt(s.vx**2 + s.vy**2)
        return {
            "robot_id": s.robot_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "pos_x": round(s.x, 3),
            "pos_y": round(s.y, 3),
            "speed_ms": round(speed, 3),
            "heading_deg": round(s.heading, 1),
            "battery_pct": round(s.battery, 2),
            "accel_x": round(random.gauss(0, 0.05), 4),
            "accel_y": round(random.gauss(0, 0.05), 4),
            "accel_z": round(9.81 + random.gauss(0, 0.02), 4),
            "status": s.status.value,
            "payload": {
                "signal_strength": random.randint(-90, -40),  # dBm
                "cpu_temp_c": round(random.uniform(45, 75), 1),
            },
        }

    # ── Main loop ─────────────────────────────────────────────────────────────

    async def run(self):
        while not self._stop:
            try:
                await self._connect_and_stream()
            except Exception as exc:
                self._log.error(f"Connection error: {exc} — retrying in 3s")
                await asyncio.sleep(3)

    async def _connect_and_stream(self):
        self._log.info(f"Connecting to {BACKEND_WS_URL}")
        async with websockets.connect(BACKEND_WS_URL, ping_interval=20) as ws:
            self._log.info("✅ Connected")
            while not self._stop:
                t0 = time.monotonic()
                self._tick()
                frame = self._build_frame()
                await ws.send(json.dumps(frame))
                try:
                    ack = await asyncio.wait_for(ws.recv(), timeout=2.0)
                    data = json.loads(ack)
                    if "error" in data:
                        self._log.warning(f"Server error: {data['error']}")
                except asyncio.TimeoutError:
                    self._log.warning("ACK timeout")

                elapsed = time.monotonic() - t0
                await asyncio.sleep(max(0, TICK_INTERVAL - elapsed))


# ── Redis command listener ────────────────────────────────────────────────────

async def command_listener(robots: dict[str, RobotSimulator]):
    """Subscribe to per-robot command channels and route to simulators."""
    r = aioredis.from_url(REDIS_URL, decode_responses=True)
    pubsub = r.pubsub()

    channels = [f"robosite:command:{rid}" for rid in robots]
    await pubsub.subscribe(*channels)
    logger.info(f"Listening for commands on {len(channels)} channels")

    async for message in pubsub.listen():
        if message["type"] == "message":
            try:
                cmd = json.loads(message["data"])
                robot_id = cmd.get("robot_id")
                if robot_id in robots:
                    robots[robot_id].s.pending_command = cmd
            except Exception as exc:
                logger.error(f"Command parse error: {exc}")


# ── Entry point ───────────────────────────────────────────────────────────────

async def main():
    logger.info(f"🤖 Starting {NUM_ROBOTS} robot simulators...")

    robots = {}
    for i in range(1, NUM_ROBOTS + 1):
        rid = f"robot-{i:03d}"
        state = RobotState(robot_id=rid, name=f"OriginBot {'ABCDE'[i-1]}")
        robots[rid] = RobotSimulator(state)

    # Start all robots + command listener concurrently
    tasks = [asyncio.create_task(r.run()) for r in robots.values()]
    tasks.append(asyncio.create_task(command_listener(robots)))

    await asyncio.gather(*tasks)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Simulator stopped.")
