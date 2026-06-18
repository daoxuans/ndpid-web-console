"""WebSocket endpoint for real-time stats updates."""

import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)
router = APIRouter()


class ConnectionManager:
    """Manages WebSocket connections. Broadcasts to all clients."""

    def __init__(self):
        self._connections: set[WebSocket] = set()

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self._connections.add(ws)
        logger.info(f"WS client connected (total={len(self._connections)})")

    def disconnect(self, ws: WebSocket):
        self._connections.discard(ws)
        logger.info(f"WS client disconnected (total={len(self._connections)})")

    async def broadcast(self, msg_type: str, data: dict):
        payload = json.dumps({
            "type": msg_type,
            "data": data,
        })
        dead = set()
        for ws in self._connections.copy():
            try:
                await ws.send_text(payload)
            except Exception:
                dead.add(ws)
        for ws in dead:
            self.disconnect(ws)


ws_manager = ConnectionManager()


@router.websocket("/api/v1/ws")
async def stats_websocket(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "ping":
                await websocket.send_text(
                    json.dumps({"type": "pong"})
                )
    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.debug(f"WS error: {e}")
    finally:
        ws_manager.disconnect(websocket)
