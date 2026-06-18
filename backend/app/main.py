"""ISG-Probe Web Console — FastAPI application entry point."""

import asyncio
import logging
import signal
import sys

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.services.aggregator import Aggregator
from app.services.event_consumer import EventConsumer
from app.services.db_writer import DbWriter
from app.services.snapshot import SnapshotPusher
from app.models.db import Database

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)

_shutdown_event: asyncio.Event = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _shutdown_event
    _shutdown_event = asyncio.Event()

    loop = asyncio.get_running_loop()

    def _handle_signal(sig_name: str):
        logger.info(f"Received {sig_name}, initiating graceful shutdown ...")
        _shutdown_event.set()

    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, _handle_signal, sig.name)

    logger.info(f"ISG-Probe Web Console starting (port {settings.port})")
    logger.info(f"Collector socket: {settings.collector_socket}")

    # ── Global singletons — always-on, no session lifecycle ──────

    # Database with a fixed "default" session row
    db = Database()
    db.upsert_session("default", "running")
    app.state.db = db

    # Core aggregator
    aggregator = Aggregator(max_recent_flows=settings.max_recent_flows)
    app.state.aggregator = aggregator

    # Async DB writer
    db_writer = DbWriter("default", db)
    db_writer.start()
    app.state.db_writer = db_writer

    # Event consumer — connects to nDPIsrvd socket
    consumer = EventConsumer(
        aggregator,
        db_writer=db_writer,
        socket_path=settings.collector_socket,
    )
    consumer.start()
    app.state.consumer = consumer

    # WebSocket snapshot pusher
    from app.routers.ws import ws_manager

    async def push_snapshot(msg_type: str, data: dict):
        await ws_manager.broadcast(msg_type, data)

    snapshot_pusher = SnapshotPusher(
        aggregator,
        push_snapshot,
        interval=settings.snapshot_interval,
    )
    snapshot_pusher.start()
    app.state.snapshot_pusher = snapshot_pusher

    logger.info("ISG-Probe Web Console ready — monitoring started")

    yield

    # ── Graceful shutdown ────────────────────────────────────────
    logger.info("ISG-Probe Web Console shutting down ...")
    if snapshot_pusher:
        snapshot_pusher.stop()
    if consumer:
        consumer.stop()
    if db_writer:
        db_writer.stop()
    if db:
        db.close()
    logger.info("ISG-Probe Web Console stopped")


app = FastAPI(
    title="ISG-Probe Web Console",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers — imported after app creation to avoid circular imports
from app.routers import stats, ws

app.include_router(stats.router)
app.include_router(ws.router)


@app.get("/api/v1/health")
async def health():
    return {"status": "ok"}
