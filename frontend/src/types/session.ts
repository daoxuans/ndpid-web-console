export interface AIFlowDetail {
  src_ip: string; dst_ip: string
  src_port?: number; dst_port?: number
  proto: string; hostname: string; confidence: string
  ai_vendor: string; ai_service: string
  ai_svc_type: string; ai_color: string
  ai_agent: string; ai_agent_confidence: number
  ja4: string; ja3: string; user_agent: string
  mcp_method: string; mcp_tool_name: string
  ollama_action: string; ollama_model: string
  vllm_action: string; vllm_model: string
  triton_endpoint: string; triton_model: string
}

export interface AgentFingerprint {
  vendor: string; agent: string; service: string
  svc_type: string; color: string; confidence: number
  ja4: string; ja3: string
  hostname: string; hit_count: number
}

export interface EndpointSummary {
  ip: string; owner: string; flow_count: number
  agents: Record<string,number>
  services: Record<string,number>
  hostnames: string[]
}

export interface AIStats {
  total_flows: number; percentage: number
  service_counts: Record<string,number>
  svc_type_counts: Record<string,number>
  vendor_counts: Record<string,number>
  agent_counts: Record<string,number>
  flow_details: AIFlowDetail[]
  agent_fingerprints: AgentFingerprint[]
  endpoint_summary: EndpointSummary[]
}

export interface SnapshotData {
  total_events: number; total_flows: number
  active_flows: number; ended_flows: number; idle_flows: number
  total_risks: number; risky_flows: number
  detected_flows: number; guessed_flows: number; not_detected_flows: number
  detection_updates: number
  protocol_counts: Record<string,number>
  protocol_id_counts: Record<string,number>
  top_protocols: {name:string;count:number}[]
  category_counts: Record<string,number>
  confidence_counts: Record<string,number>
  entropy_avg: number
  risk_counts: Record<string,number>
  risk_by_severity: Record<string,number>
  top_risks: {risk:string;count:number}[]
  time_series: Record<string,TimeBucket>
  recent_flows: FlowSummary[]
  ai: AIStats
}

export interface TimeBucket { ts: number; new_flows: number; ended_flows: number; new_risks: number }
export interface FlowSummary {
  flow_id: number; src_ip: string; dst_ip: string; src_port?: number; dst_port?: number
  proto?: string; proto_id?: string; category?: string; hostname?: string; risk_count: number
  entropy?: number; detected_os?: string
  flow_event_name: string; src_bytes?: number; dst_bytes?: number
}
export interface WsMessage { type: string; data?: any }
