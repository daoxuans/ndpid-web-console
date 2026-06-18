"""Real-time event aggregator with two-layer AI tracking.

Layer 1 — AI Service Discovery (ai_service.py):
  Identifies WHAT AI service is being accessed.
  → vendor, service, svc_type, color

Layer 2 — AI Agent Inference (ai_agent.py):
  Identifies WHICH AI client tool is making the request.
  → agent, vendor, confidence (multi-signal weighted scoring)
"""

import logging
import threading
from typing import Dict, List, Optional

from app.models.aggregation import AggregatedStats, FlowSummary, TimeBucket
from app.services.ai_service import discover_ai_service
from app.services.ai_agent import infer_agent

logger = logging.getLogger(__name__)


def _extract_confidence(ndpi: dict) -> str:
    conf = ndpi.get("confidence", {})
    if isinstance(conf, str):
        return conf
    if isinstance(conf, dict):
        for v in conf.values():
            return str(v)
    return "unknown"


def _extract_ja4(ndpi: dict) -> str:
    tls = ndpi.get("tls", {})
    return (tls.get("ja4", "") or "") if isinstance(tls, dict) else ""


def _extract_ja3(ndpi: dict) -> str:
    tls = ndpi.get("tls", {})
    return (tls.get("ja3s", "") or tls.get("ja3", "") or "") if isinstance(tls, dict) else ""


class Aggregator:
    """Core aggregator — processes events, maintains cumulative stats."""

    def __init__(self, max_recent_flows: int = 200):
        self.stats = AggregatedStats()
        self._active_flows: Dict[int, FlowSummary] = {}
        self._max_recent_flows = max_recent_flows
        self._lock = threading.Lock()

        # ── AI 统计 ──
        self._ai_flow_count: int = 0
        self._ai_service_counts: Dict[str, int] = {}
        self._ai_svc_type_counts: Dict[str, int] = {}
        self._ai_vendor_counts: Dict[str, int] = {}
        self._ai_agent_counts: Dict[str, int] = {}
        self._ai_flow_details: List[dict] = []
        self._ai_agent_fingerprints: Dict[str, dict] = {}

    def on_event(self, json_dict: dict) -> None:
        with self._lock:
            self.stats.total_events += 1
            if "daemon_event_id" in json_dict:
                self._handle_daemon(json_dict)
                return
            if "error_event_id" in json_dict:
                return

            flow_event = json_dict.get("flow_event_name", "")
            flow_id = json_dict.get("flow_id")

            if flow_event == "new":
                self._on_flow_new(json_dict, flow_id)
            elif flow_event == "end":
                self._on_flow_end(json_dict, flow_id)
            elif flow_event == "idle":
                self._on_flow_idle(json_dict, flow_id)
            elif flow_event in ("detected", "detection-update", "guessed", "not-detected"):
                self._on_flow_detection(json_dict, flow_id)
            elif flow_event == "update":
                self._on_flow_update(json_dict, flow_id)

    def get_snapshot_data(self) -> dict:
        with self._lock:
            s = self.stats
            top_protos = sorted(s.protocol_counts.items(), key=lambda x: x[1], reverse=True)[:20]
            top_risks = sorted(s.risk_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            total = max(s.total_flows, 1)

            return {
                "total_events": s.total_events, "total_flows": s.total_flows,
                "active_flows": s.active_flows, "ended_flows": s.ended_flows,
                "idle_flows": s.idle_flows, "total_risks": s.total_risks,
                "risky_flows": s.risky_flows, "detected_flows": s.detected_flows,
                "guessed_flows": s.guessed_flows, "not_detected_flows": s.not_detected_flows,
                "detection_updates": s.detection_updates,
                "protocol_counts": dict(s.protocol_counts),
                "top_protocols": [{"name": k, "count": v} for k, v in top_protos],
                "category_counts": dict(s.category_counts),
                "confidence_counts": dict(s.confidence_counts),
                "risk_counts": dict(s.risk_counts), "risk_by_severity": dict(s.risk_by_severity),
                "top_risks": [{"risk": k, "count": v} for k, v in top_risks],
                "protocol_id_counts": dict(s.protocol_id_counts),
                "entropy_avg": round(s.entropy_sum / max(s.entropy_count, 1), 4),
                "time_series": {str(k): v.model_dump() for k, v in s.time_series.items()},
                "recent_flows": [f.model_dump() for f in s.recent_flows],
                "ai": {
                    "total_flows": self._ai_flow_count,
                    "percentage": round(self._ai_flow_count / total * 100, 1),
                    "service_counts": dict(self._ai_service_counts),
                    "svc_type_counts": dict(self._ai_svc_type_counts),
                    "vendor_counts": dict(self._ai_vendor_counts),
                    "agent_counts": dict(self._ai_agent_counts),
                    "flow_details": self._ai_flow_details[-200:],
                    "agent_fingerprints": list(self._ai_agent_fingerprints.values()),
                    "endpoint_summary": self._build_endpoint_summary(),
                },
            }

    def _handle_daemon(self, d: dict) -> None:
        if d.get("daemon_event_name") == "status":
            self.stats.total_packets_processed = int(d.get("packets-processed", 0))

    def _on_flow_new(self, d: dict, flow_id: int) -> None:
        self.stats.total_flows += 1
        self.stats.active_flows += 1
        if flow_id is not None:
            self._active_flows[flow_id] = self._build_summary(d)
        self._add_time_bucket(d, new_flows=1)

    def _on_flow_end(self, d: dict, flow_id: int) -> None:
        self.stats.ended_flows += 1
        self.stats.active_flows = max(0, self.stats.active_flows - 1)
        if flow_id is not None and flow_id in self._active_flows:
            self._active_flows[flow_id].flow_event_name = "end"
            self._archive_flow(flow_id)
        self._add_time_bucket(d, ended_flows=1)

    def _on_flow_idle(self, d: dict, flow_id: int) -> None:
        self.stats.idle_flows += 1
        self.stats.active_flows = max(0, self.stats.active_flows - 1)
        if flow_id is not None and flow_id in self._active_flows:
            self._active_flows[flow_id].flow_event_name = "idle"
            self._archive_flow(flow_id)
        self._add_time_bucket(d, ended_flows=1)

    def _on_flow_detection(self, d: dict, flow_id: int) -> None:
        event = d.get("flow_event_name", "")
        ndpi = d.get("ndpi", {})

        if event == "detected":
            self.stats.detected_flows += 1
        elif event == "guessed":
            self.stats.guessed_flows += 1
        elif event == "not-detected":
            self.stats.not_detected_flows += 1
        elif event == "detection-update":
            self.stats.detection_updates += 1

        proto = ndpi.get("proto", "unknown")
        if proto:
            self.stats.protocol_counts[proto] = self.stats.protocol_counts.get(proto, 0) + 1
        proto_id = ndpi.get("proto_id")
        if proto_id:
            self.stats.protocol_id_counts[proto_id] = self.stats.protocol_id_counts.get(proto_id, 0) + 1
        category = ndpi.get("category", "Unspecified")
        self.stats.category_counts[category] = self.stats.category_counts.get(category, 0) + 1

        # Track entropy
        entropy = ndpi.get("entropy")
        if entropy is not None and isinstance(entropy, (int, float)):
            self.stats.entropy_sum += float(entropy)
            self.stats.entropy_count += 1

        conf_name = _extract_confidence(ndpi)
        if conf_name != "unknown":
            self.stats.confidence_counts[conf_name] = self.stats.confidence_counts.get(conf_name, 0) + 1

        flow_risk = ndpi.get("flow_risk", {})
        if flow_risk:
            self.stats.risky_flows += 1
            for rid, ri in flow_risk.items():
                rn = ri.get("risk", f"risk_{rid}")
                sv = ri.get("severity", "Unknown")
                self.stats.risk_counts[rn] = self.stats.risk_counts.get(rn, 0) + 1
                self.stats.risk_by_severity[sv] = self.stats.risk_by_severity.get(sv, 0) + 1
                self.stats.total_risks += 1

        # ── Layer 1: AI Service Discovery ───────────────────────
        # Only run AI identification on ArtifIntelligence-categorized flows.
        # nDPI's ArtifIntelligence category reliably covers all AI-related TLS flows,
        # and filtering here eliminates noise (DNS lookups, etc.) that carry no signal.
        if ndpi.get("category") == "ArtifIntelligence":
            svc = discover_ai_service(ndpi)
        else:
            svc = None
        if svc:
            self._ai_flow_count += 1
            vendor = svc["vendor"]
            service = svc["service"]
            svc_type = svc["svc_type"]

            self._ai_service_counts[service] = self._ai_service_counts.get(service, 0) + 1
            self._ai_svc_type_counts[svc_type] = self._ai_svc_type_counts.get(svc_type, 0) + 1
            self._ai_vendor_counts[vendor] = self._ai_vendor_counts.get(vendor, 0) + 1

            # ── Layer 2: AI Agent Inference ─────────────────────
            agent_info = infer_agent(ndpi)
            agent_name = agent_info["agent"] if agent_info else "Unknown AI Client"
            agent_confidence = agent_info.get("confidence", 0) if agent_info else 0

            if agent_info:
                self._ai_agent_counts[agent_name] = self._ai_agent_counts.get(agent_name, 0) + 1
            else:
                self._ai_agent_counts["Unknown AI Client"] = self._ai_agent_counts.get("Unknown AI Client", 0) + 1

            # ── Build detail record ─────────────────────────────
            ja4 = _extract_ja4(ndpi)
            ja3 = _extract_ja3(ndpi)
            hostname = ndpi.get("hostname", "")
            http = ndpi.get("http", {})
            http_ua = (http.get("user_agent", "") or "") if isinstance(http, dict) else ""

            detail = {
                "src_ip": d.get("src_ip", ""), "dst_ip": d.get("dst_ip", ""),
                "src_port": d.get("src_port"), "dst_port": d.get("dst_port"),
                "proto": proto, "hostname": hostname, "confidence": conf_name,
                "ai_vendor": vendor, "ai_service": service,
                "ai_svc_type": svc_type, "ai_color": svc["color"],
                "ai_agent": agent_name,
                "ai_agent_confidence": agent_confidence,
                "ja4": ja4, "ja3": ja3,
                "user_agent": http_ua,
                # nDPI metadata sub-objects (new with custom patches)
                "mcp_method":        (ndpi.get("mcp", {}) or {}).get("method", ""),
                "mcp_tool_name":     (ndpi.get("mcp", {}) or {}).get("tool_name", ""),
                "ollama_action":     (ndpi.get("ollama", {}) or {}).get("action", ""),
                "ollama_model":      (ndpi.get("ollama", {}) or {}).get("model", ""),
                "vllm_action":       (ndpi.get("vllm", {}) or {}).get("action", ""),
                "vllm_model":        (ndpi.get("vllm", {}) or {}).get("model", ""),
                "triton_endpoint":   (ndpi.get("triton", {}) or {}).get("endpoint", ""),
                "triton_model":      (ndpi.get("triton", {}) or {}).get("model", ""),
            }
            self._ai_flow_details.append(detail)

            # ── Agent Fingerprint 去重 ──────────────────────────
            fp_key = agent_name
            if fp_key not in self._ai_agent_fingerprints:
                self._ai_agent_fingerprints[fp_key] = {
                    "vendor": vendor,
                    "agent": agent_name,
                    "service": service,
                    "svc_type": svc_type,
                    "color": svc["color"],
                    "confidence": agent_confidence,
                    "ja4": ja4,
                    "ja3": ja3,
                    "hostname": hostname,
                    "hit_count": 1,
                }
            else:
                fp = self._ai_agent_fingerprints[fp_key]
                fp["hit_count"] += 1
                if ja4 and not fp["ja4"]:
                    fp["ja4"] = ja4
                if hostname and not fp["hostname"]:
                    fp["hostname"] = hostname

    def _build_endpoint_summary(self) -> list:
        """Build per-IP AI endpoint summary from flow details."""
        ip_map: Dict[str, dict] = {}
        for d in self._ai_flow_details[-500:]:
            src_ip = d.get("src_ip", "")
            agent = d.get("ai_agent", "Unknown")
            service = d.get("ai_service", "Unknown")
            hostname = d.get("hostname", "")
            if not src_ip:
                continue
            if src_ip not in ip_map:
                ip_map[src_ip] = {
                    "ip": src_ip,
                    "flow_count": 0,
                    "agents": {},
                    "services": {},
                    "hostnames": set(),
                }
            entry = ip_map[src_ip]
            entry["flow_count"] += 1
            entry["agents"][agent] = entry["agents"].get(agent, 0) + 1
            entry["services"][service] = entry["services"].get(service, 0) + 1
            if hostname:
                entry["hostnames"].add(hostname)

        # ── 已知设备归属人 ──
        KNOWN_DEVICES = {
            "192.168.1.150": "常官清",
            "192.168.1.104": "常官清",
        }

        result = []
        for ip, e in sorted(ip_map.items(), key=lambda x: -x[1]["flow_count"]):
            result.append({
                "ip": e["ip"],
                "owner": KNOWN_DEVICES.get(ip, ""),
                "flow_count": e["flow_count"],
                "agents": dict(sorted(e["agents"].items(), key=lambda x: -x[1])),
                "services": dict(sorted(e["services"].items(), key=lambda x: -x[1])),
                "hostnames": list(e["hostnames"])[:10],
            })
        return result[:50]

        if flow_id is not None and flow_id in self._active_flows:
            f = self._active_flows[flow_id]
            f.proto = proto
            f.category = category
            f.hostname = ndpi.get("hostname")
            f.risk_count = len(flow_risk)

    def _on_flow_update(self, d: dict, flow_id: int) -> None:
        if flow_id is not None and flow_id in self._active_flows:
            f = self._active_flows[flow_id]
            f.last_seen = max(f.last_seen, d.get("flow_src_last_pkt_time", 0),
                              d.get("flow_dst_last_pkt_time", 0))

    def _build_summary(self, d: dict) -> FlowSummary:
        ndpi = d.get("ndpi", {})
        http = ndpi.get("http", {}) if isinstance(ndpi.get("http"), dict) else {}
        return FlowSummary(
            flow_id=d.get("flow_id", 0), thread_id=d.get("thread_id", 0),
            src_ip=d.get("src_ip", ""), dst_ip=d.get("dst_ip", ""),
            src_port=d.get("src_port"), dst_port=d.get("dst_port"),
            l4_proto=str(d.get("l4_proto", "")),
            proto_id=ndpi.get("proto_id"),
            flow_event_name=d.get("flow_event_name", ""),
            flow_state=d.get("flow_state", ""),
            entropy=ndpi.get("entropy"),
            detected_os=http.get("detected_os"),
            first_seen=d.get("flow_first_seen", 0),
            last_seen=max(d.get("flow_src_last_pkt_time", 0),
                          d.get("flow_dst_last_pkt_time", 0)),
            src_bytes=d.get("flow_src_tot_l4_payload_len", 0),
            dst_bytes=d.get("flow_dst_tot_l4_payload_len", 0),
        )

    def _archive_flow(self, flow_id: int) -> None:
        summary = self._active_flows.pop(flow_id, None)
        if summary:
            self.stats.recent_flows.insert(0, summary)
            if len(self.stats.recent_flows) > self._max_recent_flows:
                self.stats.recent_flows.pop()

    def _add_time_bucket(self, d: dict, **kwargs) -> None:
        ts_usec = d.get("thread_ts_usec", 0)
        bk = (ts_usec // 1_000_000) // 5 * 5
        if bk not in self.stats.time_series:
            self.stats.time_series[bk] = TimeBucket(ts=bk)
        b = self.stats.time_series[bk]
        b.new_flows += kwargs.get("new_flows", 0)
        b.ended_flows += kwargs.get("ended_flows", 0)
        b.new_risks += kwargs.get("new_risks", 0)