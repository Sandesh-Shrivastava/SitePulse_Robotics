import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import create_tables
from app.routers.robots import router as robots_router
from app.routers.commands import router as commands_router
from app.routers.tasks import tasks_router, telemetry_router
from app.websockets.telemetry_ws import router as telemetry_ws_router
from app.websockets.operator_ws import router as operator_ws_router
from app.services.redis_client import close_redis

logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    logger.info("🚀 RoboSite backend starting...")
    await create_tables()
    logger.info("✅ Database tables ready")
    yield
    logger.info("🛑 RoboSite backend shutting down...")
    await close_redis()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description=(
        "SitePulse — Real-time robot fleet telemetry and operator control API. "
        "Built for autonomous construction robots."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS — allow React dev server and any field device
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# REST routers
app.include_router(robots_router, prefix="/api")
app.include_router(commands_router, prefix="/api")
app.include_router(tasks_router, prefix="/api")
app.include_router(telemetry_router, prefix="/api")

# WebSocket routers (no /api prefix — raw WS paths)
app.include_router(telemetry_ws_router)
app.include_router(operator_ws_router)


@app.get("/", tags=["health"])
async def root():
    return {
        "service": settings.APP_NAME,
        "version": settings.VERSION,
        "status": "online",
        "docs": "/docs",
    }


@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok"}
