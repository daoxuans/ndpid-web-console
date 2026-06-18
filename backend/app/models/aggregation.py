"""Aggregation data models."""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class FlowSummary(BaseModel):
    """Single flow summary for live display."""

    flow_id: int = 0
    thread_id: int = 0
    src_ip: str = ""
    dst_ip: str = ""
    src_port: Optional[int] = None
    dst_port: Optional[int] = None
    l4_proto: str = ""
    proto: Optional[str] = None
    proto_id: Optional[str] = None
    category: Optional[str] = None
    breed: Optional[str] = None
    hostname: Optional[str] = None
    risk_count: int = 0
    entropy: Optional[float] = None
    detected_os: Optional[str] = None
    flow_event_name: str = ""
    flow_state: str = ""
    first_seen: int = 0
    last_seen: int = 0
    src_bytes: int = 0
    dst_bytes: int = 0


class TimeBucket(BaseModel):
    """5-second time bucket for trend charts."""

    ts: int = 0
    new_flows: int = 0
    ended_flows: int = 0
    new_risks: int = 0


class AggregatedStats(BaseModel):
    """Cumulative session statistics."""

    total_events: int = 0
    total_flows: int = 0
    active_flows: int = 0
    ended_flows: int = 0
    idle_flows: int = 0
    total_packets_processed: int = 0
    total_l4_payload_len: int = 0
    protocol_counts: Dict[str, int] = Field(default_factory=dict)
    protocol_id_counts: Dict[str, int] = Field(default_factory=dict)
    category_counts: Dict[str, int] = Field(default_factory=dict)
    detected_flows: int = 0
    guessed_flows: int = 0
    not_detected_flows: int = 0
    detection_updates: int = 0
    confidence_counts: Dict[str, int] = Field(default_factory=dict)
    total_risks: int = 0
    risky_flows: int = 0
    risk_counts: Dict[str, int] = Field(default_factory=dict)
    risk_by_severity: Dict[str, int] = Field(default_factory=dict)
    entropy_sum: float = 0.0
    entropy_count: int = 0
    time_series: Dict[int, TimeBucket] = Field(default_factory=dict)
    recent_flows: List[FlowSummary] = Field(default_factory=list)
