"""nDPIsrvd event consumer — connects via UNIX socket."""

import logging
import threading
import os
import importlib.util
import time
from typing import Optional

from app.services.aggregator import Aggregator
from app.services.db_writer import DbWriter

logger = logging.getLogger(__name__)

_NDPISRVD_PY = os.getenv("NDPISRVD_PY", "/opt/nDPId/dependencies/nDPIsrvd.py")
_spec = importlib.util.spec_from_file_location("nDPIsrvd", _NDPISRVD_PY)
nDPIsrvd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(nDPIsrvd)
nDPIsrvdSocket = nDPIsrvd.nDPIsrvdSocket


class EventConsumer:
    """Consumes nDPIsrvd events via UNIX socket in a background thread."""

    def __init__(self, aggregator: Aggregator,
                 db_writer: Optional[DbWriter] = None,
                 socket_path: str = "/tmp/ndpid-distributor.sock"):
        self.aggregator = aggregator
        self.db_writer = db_writer
        self.socket_path = socket_path
        self._socket = None
        self._thread = None
        self._running = False

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        logger.info("EventConsumer started")

    def stop(self):
        self._running = False
        if self._socket:
            try:
                self._socket.sock.close()
            except Exception:
                pass
        if self._thread:
            self._thread.join(timeout=5)
        logger.info("EventConsumer stopped")

    def _run(self):
        while self._running:
            try:
                self._socket = nDPIsrvdSocket()
                logger.info(f"Connecting to nDPIsrvd at {self.socket_path}")
                self._socket.connect(self.socket_path)
                self._socket.timeout(5.0)
                self._socket.loop(self._on_json, self._on_cleanup,
                                  {"aggregator": self.aggregator,
                                   "db_writer": self.db_writer})
            except nDPIsrvd.SocketConnectionBroken as e:
                logger.warning(f"nDPIsrvd disconnected: {e}")
            except nDPIsrvd.SocketTimeout:
                pass
            except Exception as e:
                logger.error(f"Consumer error: {type(e).__name__}: {e}")
            finally:
                try:
                    if self._socket:
                        self._socket.sock.close()
                except Exception:
                    pass
                self._socket = None
            if self._running:
                time.sleep(2)

    @staticmethod
    def _on_json(json_dict, instance, current_flow, user_data):
        agg = user_data["aggregator"]
        dbw = user_data.get("db_writer")
        agg.on_event(json_dict)
        if dbw:
            event = json_dict.get("flow_event_name", "")
            if event in ("end", "idle"):
                dbw.enqueue(json_dict)
        return True

    @staticmethod
    def _on_cleanup(instance, current_flow, user_data):
        return True
