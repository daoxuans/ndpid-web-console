"""异步数据库写入器。批量写入 SQLite。"""

import logging
import queue
import threading
import time
from typing import Dict, Optional

from app.models.db import Database

logger = logging.getLogger(__name__)

_BATCH_INTERVAL = 1.0   # flush interval seconds
_BATCH_MAX_SIZE = 200   # or every 200 events
_QUEUE_MAX_SIZE = 20000  # big enough for busy interfaces


class DbWriter:
    """异步 DB 写入器 — 生产-消费者模式。"""

    def __init__(self, session_id: str, db: Database):
        self.session_id = session_id
        self.db = db
        self._queue: queue.Queue = queue.Queue(maxsize=_QUEUE_MAX_SIZE)
        self._thread: Optional[threading.Thread] = None
        self._running = False
        self._dropped: int = 0

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        logger.info(f"DbWriter started (queue={_QUEUE_MAX_SIZE})")

    def stop(self):
        self._running = False
        self._flush(force=True)
        if self._thread:
            self._thread.join(timeout=5)
        if self._dropped > 0:
            logger.warning(f"DbWriter dropped {self._dropped} events total")
        logger.info(f"DbWriter stopped")

    def enqueue(self, json_dict: Dict):
        try:
            self._queue.put_nowait(json_dict)
        except queue.Full:
            self._dropped += 1
            if self._dropped % 500 == 0:
                logger.warning(f"DbWriter dropped {self._dropped} events (queue full)")

    def _run(self):
        while self._running:
            time.sleep(_BATCH_INTERVAL)
            self._flush(force=False)

    def _flush(self, force: bool):
        batch = []
        limit = 0 if force else _BATCH_MAX_SIZE

        while not self._queue.empty():
            try:
                batch.append(self._queue.get_nowait())
            except queue.Empty:
                break
            if limit and len(batch) >= limit:
                break

        if not batch:
            return

        written = 0
        for event in batch:
            try:
                self.db.insert_flow(self.session_id, event)
                written += 1
            except Exception as e:
                logger.error(f"DB write error: {e}")

        if written:
            logger.debug(f"DbWriter flushed {written} flows")