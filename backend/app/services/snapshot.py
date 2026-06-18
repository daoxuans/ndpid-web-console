"""Snapshot generator — periodically broadcasts aggregated stats."""

import asyncio
import logging
from typing import Callable, Optional

from app.services.aggregator import Aggregator

logger = logging.getLogger(__name__)


class SnapshotPusher:
    """Periodically reads aggregator stats and pushes via callback."""

    def __init__(
        self,
        aggregator: Aggregator,
        push_callback: Callable,
        interval: float = 1.0,
    ):
        self.aggregator = aggregator
        self.push_callback = push_callback
        self.interval = interval
        self._task: Optional[asyncio.Task] = None

    def start(self):
        self._task = asyncio.create_task(self._run())
        logger.info(
            f"SnapshotPusher started (interval={self.interval}s)"
        )

    def stop(self):
        if self._task:
            self._task.cancel()
            self._task = None

    async def _run(self):
        while True:
            try:
                await asyncio.sleep(self.interval)
                data = self.aggregator.get_snapshot_data()
                await self.push_callback("snapshot", data)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Snapshot error: {e}")
