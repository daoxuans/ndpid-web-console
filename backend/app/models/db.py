"""SQLite 数据库模型与操作。"""

import json
import sqlite3
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS sessions (
    id          TEXT PRIMARY KEY,
    status      TEXT NOT NULL DEFAULT 'idle',
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    started_at  TEXT,
    stopped_at  TEXT,
    error_msg   TEXT
);

CREATE TABLE IF NOT EXISTS flows (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id      TEXT NOT NULL,
    flow_id         INTEGER NOT NULL,
    thread_id       INTEGER,
    src_ip          TEXT,
    dst_ip          TEXT,
    src_port        INTEGER,
    dst_port        INTEGER,
    l4_proto        TEXT,
    proto           TEXT,
    proto_id        TEXT,
    category        TEXT,
    breed           TEXT,
    hostname        TEXT,
    confidence      TEXT,
    risk_count      INTEGER DEFAULT 0,
    entropy         REAL,
    detected_os     TEXT,
    src_bytes       INTEGER DEFAULT 0,
    dst_bytes       INTEGER DEFAULT 0,
    src_packets     INTEGER DEFAULT 0,
    dst_packets     INTEGER DEFAULT 0,
    first_seen_usec INTEGER,
    last_seen_usec  INTEGER,
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

CREATE INDEX IF NOT EXISTS idx_flows_session ON flows(session_id);
CREATE INDEX IF NOT EXISTS idx_flows_proto   ON flows(proto);
CREATE INDEX IF NOT EXISTS idx_flows_time    ON flows(created_at);
CREATE INDEX IF NOT EXISTS idx_flows_ip      ON flows(src_ip, dst_ip);
"""

_INSERT_FLOW_SQL = """INSERT INTO flows
    (session_id, flow_id, thread_id,
     src_ip, dst_ip, src_port, dst_port, l4_proto,
     proto, proto_id, category, breed, hostname, confidence,
     risk_count, entropy, detected_os,
     src_bytes, dst_bytes,
     src_packets, dst_packets,
     first_seen_usec, last_seen_usec)
    VALUES (?,?,?, ?,?,?,?,?, ?,?,?,?,?,?,?, ?,?,?, ?,?,?, ?,?)"""


class Database:
    """SQLite 数据库封装，线程安全。"""

    def __init__(self, db_path: str = "/opt/ndpid-web-console/data/ndpid.db"):
        self._db_path = db_path
        self._lock = threading.Lock()
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=NORMAL")
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self):
        with self._lock:
            self._conn.executescript(SCHEMA_SQL)
            self._conn.commit()

    # ── Sessions ────────────────────────────────────────────────

    def upsert_session(self, session_id: str,
                       status: str, started_at: str = None,
                       stopped_at: str = None, error_msg: str = None):
        with self._lock:
            self._conn.execute(
                """INSERT INTO sessions (id, status, started_at, stopped_at, error_msg)
                   VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(id) DO UPDATE SET
                       status=excluded.status,
                       started_at=COALESCE(excluded.started_at, started_at),
                       stopped_at=COALESCE(excluded.stopped_at, stopped_at),
                       error_msg=COALESCE(excluded.error_msg, error_msg)""",
                (session_id, status, started_at, stopped_at, error_msg),
            )
            self._conn.commit()

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM sessions WHERE id=?", (session_id,)
            ).fetchone()
            if row:
                return dict(row)
            return None

    def list_sessions(self, status: str = None) -> List[Dict[str, Any]]:
        with self._lock:
            if status:
                rows = self._conn.execute(
                    "SELECT * FROM sessions WHERE status=? ORDER BY created_at DESC",
                    (status,),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM sessions ORDER BY created_at DESC"
                ).fetchall()
            return [dict(r) for r in rows]

    # ── Flows ───────────────────────────────────────────────────

    def insert_flow(self, session_id: str, data: Dict[str, Any]) -> int:
        """Write a flow record, return the auto-increment ID."""
        ndpi = data.get("ndpi", {})
        flow_risk = ndpi.get("flow_risk", {})
        confidence_raw = ndpi.get("confidence", {})
        if isinstance(confidence_raw, dict):
            confidence = next(iter(confidence_raw.values()), None)
        else:
            confidence = confidence_raw

        entropy = ndpi.get("entropy")
        http = ndpi.get("http", {})
        detected_os = (http.get("detected_os", "") or "") if isinstance(http, dict) else ""

        with self._lock:
            cur = self._conn.execute(
                _INSERT_FLOW_SQL,
                (
                    session_id,
                    data.get("flow_id"),
                    data.get("thread_id"),
                    data.get("src_ip"),
                    data.get("dst_ip"),
                    data.get("src_port"),
                    data.get("dst_port"),
                    str(data.get("l4_proto", "")),
                    ndpi.get("proto"),
                    ndpi.get("proto_id"),
                    ndpi.get("category"),
                    ndpi.get("breed"),
                    ndpi.get("hostname"),
                    str(confidence or ""),
                    len(flow_risk),
                    entropy,
                    detected_os,
                    data.get("flow_src_tot_l4_payload_len", 0),
                    data.get("flow_dst_tot_l4_payload_len", 0),
                    data.get("flow_src_packets_processed", 0),
                    data.get("flow_dst_packets_processed", 0),
                    data.get("flow_first_seen", 0),
                    max(data.get("flow_src_last_pkt_time", 0),
                        data.get("flow_dst_last_pkt_time", 0)),
                ),
            )
            self._conn.commit()
            return cur.lastrowid

    def search_flows(self, session_id: str, proto: str = None,
                     ip: str = None, hostname: str = None,
                     limit: int = 100, offset: int = 0
                     ) -> List[Dict[str, Any]]:
        conditions = ["session_id = ?"]
        params: List[Any] = [session_id]

        if proto:
            conditions.append("proto LIKE ?")
            params.append(f"%{proto}%")
        if ip:
            conditions.append("(src_ip LIKE ? OR dst_ip LIKE ?)")
            params.extend([f"%{ip}%", f"%{ip}%"])
        if hostname:
            conditions.append("hostname LIKE ?")
            params.append(f"%{hostname}%")

        sql = f"""SELECT * FROM flows
                  WHERE {' AND '.join(conditions)}
                  ORDER BY created_at DESC
                  LIMIT ? OFFSET ?"""
        params.extend([limit, offset])

        with self._lock:
            rows = self._conn.execute(sql, params).fetchall()
            return [dict(r) for r in rows]

    def count_flows(self, session_id: str) -> int:
        with self._lock:
            row = self._conn.execute(
                "SELECT COUNT(*) as cnt FROM flows WHERE session_id=?",
                (session_id,),
            ).fetchone()
            return row["cnt"] if row else 0

    def close(self):
        self._conn.close()
