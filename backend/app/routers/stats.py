"""Stats API — always-on live stats and flow history."""

import logging

from fastapi import APIRouter, HTTPException, Query, Request

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["stats"])


def _get_db(request: Request):
    db = getattr(request.app.state, "db", None)
    if db is None:
        from app.models.db import Database
        db = Database()
    return db


# ── Live stats snapshot ────────────────────────────────────────

@router.get("/stats")
async def get_stats(request: Request):
    """Return current aggregator snapshot."""
    aggregator = request.app.state.aggregator
    return aggregator.get_snapshot_data()


# ── Flow history ────────────────────────────────────────────────

@router.get("/flows")
async def list_flows(
    request: Request,
    proto: str = Query(None, description="Filter by protocol"),
    ip: str = Query(None, description="Filter by IP"),
    hostname: str = Query(None, description="Filter by hostname"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    db = _get_db(request)
    flows = db.search_flows("default", proto=proto, ip=ip,
                            hostname=hostname, limit=limit, offset=offset)
    total = db.count_flows("default")
    return {
        "flows": flows,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/flows/stats")
async def flow_stats(request: Request):
    db = _get_db(request)
    rows = db.search_flows("default", limit=10000)
    proto_counts = {}
    for f in rows:
        p = f.get("proto") or "Unknown"
        proto_counts[p] = proto_counts.get(p, 0) + 1
    top = sorted(proto_counts.items(), key=lambda x: x[1], reverse=True)[:30]
    return {
        "total": len(rows),
        "protocols": [{"name": k, "count": v} for k, v in top],
    }
