<script setup lang="ts">
import { computed } from 'vue'
import { useSessionStore } from '../stores/session'

const store = useSessionStore()
const ai = computed(() => store.snapshot?.ai)
const details = computed(() => ai.value?.flow_details ?? [])
const prints = computed(() => ai.value?.agent_fingerprints ?? [])

const aiHeader = computed(() => (
  { flows: ai.value?.total_flows ?? 0, pct: ai.value?.percentage ?? 0,
    svcs: Object.keys(ai.value?.service_counts ?? {}).length,
    agents: Object.keys(ai.value?.agent_counts ?? {}).length }
))
</script>

<template>
  <div class="ai-panel">
    <div class="ai-header">
      <div class="ai-title-group">
        <h2>AI Traffic</h2>
        <span v-if="ai" class="ai-summary">{{ aiHeader.flows }} flows &middot; {{ aiHeader.pct }}%</span>
      </div>
      <div class="ai-stats">
        <div class="ai-stat"><b>{{ aiHeader.flows }}</b><s>Flows</s></div>
        <div class="ai-stat"><b>{{ aiHeader.pct }}%</b><s>Total</s></div>
        <div class="ai-stat"><b>{{ aiHeader.svcs }}</b><s>Services</s></div>
        <div class="ai-stat"><b>{{ aiHeader.agents }}</b><s>Agents</s></div>
      </div>
    </div>

    <template v-if="ai && ai.total_flows > 0">
      <div class="ai-prints-section" v-if="prints.length">
        <div class="ai-col-title">Agent Fingerprints</div>
        <div class="prints-grid">
          <div v-for="fp in prints" :key="fp.agent" class="print-card">
            <div class="print-top">
              <span class="print-vendor" :style="{color:fp.color||'#6b7280'}">{{ fp.vendor }}</span>
              <span class="print-hits">{{ fp.hit_count }} hits</span>
            </div>
            <div class="print-agent">{{ fp.agent }}</div>
            <template v-if="fp.confidence">
              <div class="print-conf">
                <span class="conf-bar" :style="{width:(fp.confidence*100)+'%'}"></span>
                <span class="conf-text">{{ (fp.confidence*100).toFixed(0) }}% confidence</span>
              </div>
            </template>
            <div class="print-meta">
              <span v-if="fp.ja4" class="print-ja4">JA4:{{ fp.ja4.slice(0, 18) }}…</span>
              <span v-if="fp.hostname" class="print-host">{{ fp.hostname }}</span>
            </div>
          </div>
        </div>
      </div>

      <div class="ai-table-section">
        <div class="ai-col-title">Flow Details</div>
        <div class="table-wrap">
          <table>
            <thead><tr>
              <th style="width:88px">Agent</th>
              <th style="width:52px">Conf</th>
              <th style="width:110px">JA4</th>
              <th style="width:100px">Source</th>
              <th style="width:100px">Dest</th>
              <th style="width:80px">Service</th>
              <th style="min-width:60px">Hostname</th>
              <th style="width:70px">归属人</th>
              <th style="width:44px">By</th>
            </tr></thead>
            <tbody>
              <tr v-for="(f, i) in details.slice(0, 80)" :key="i">
                <td><span v-if="f.ai_agent" class="agt-tag">{{ f.ai_agent }}</span><span v-else class="na">—</span></td>
                <td>
                  <span v-if="f.ai_agent_confidence > 0" class="conf-chip" :title="'Confidence: '+(f.ai_agent_confidence*100).toFixed(0)+'%'">
                    {{ (f.ai_agent_confidence*100).toFixed(0) }}%
                  </span>
                  <span v-else class="na">—</span>
                </td>
                <td><span v-if="f.ja4" class="ja4-chip" :title="f.ja4">JA4:{{ f.ja4.slice(0, 14) }}…</span><span v-else-if="f.ja3" class="ja4-chip dim">JA3:{{ f.ja3.slice(0, 10) }}…</span><span v-else class="na">—</span></td>
                <td class="mono ip-cell">{{ f.src_ip }}<i v-if="f.src_port">:{{ f.src_port }}</i></td>
                <td class="mono ip-cell">{{ f.dst_ip }}<i v-if="f.dst_port">:{{ f.dst_port }}</i></td>
                <td><span class="svc-dot" :style="{background:f.ai_color||'#6b7280'}"></span><span class="svc-txt">{{ f.ai_service }}</span></td>
                <td class="cell-host" :title="f.hostname">{{ f.hostname||'—' }}</td>
                <td><span class="owner-tag">联动NAC后显示</span></td>
                <td><span class="src-tag">{{ f.ai_svc_type }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>

    <div v-else class="ai-empty">
      <p class="ai-empty-title">No AI protocol traffic detected</p>
      <p class="ai-empty-hint">Ollama · vLLM · NVIDIA Triton · MCP · GitHub Copilot</p>
      <p class="ai-empty-hint">Domains: anthropic.com · openai.com · deepseek.com · gemini.google.com · cursor.sh</p>
    </div>
  </div>
</template>

<style scoped>
.ai-panel {
  background: linear-gradient(135deg, #f8f6ff 0%, #faf5ff 40%, #f8f7f5 100%);
  border: 1px solid #d5c8f0; border-radius: var(--radius-lg);
  padding: 22px; margin-bottom: 20px; box-shadow: var(--shadow-sm);
}

.ai-header { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:18px; }
.ai-title-group { display:flex; align-items:baseline; gap:8px; }
.ai-title-group h2 { font-size:1rem; font-weight:600; color:#5b21b6; margin:0; }
.ai-summary { font-size:.74rem; color:var(--text-muted); }
.ai-stats { display:flex; gap:4px; }
.ai-stat {
  background:var(--bg-surface); border:1px solid var(--border);
  border-radius:6px; padding:6px 12px; text-align:center; min-width:52px;
}
.ai-stat b { display:block; font-size:.9rem; font-weight:700; color:#5b21b6; }
.ai-stat s { display:block; font-size:.56rem; color:var(--text-muted); text-transform:uppercase; letter-spacing:.04em; text-decoration:none; }

.ai-col-title { font-size:.68rem; font-weight:600; text-transform:uppercase; letter-spacing:.06em; color:var(--text-muted); margin-bottom:8px; }

.ai-prints-section { margin-bottom:14px; }
.prints-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:8px; margin-top:8px; }
.print-card {
  background:var(--bg-surface); border:1px solid var(--border);
  border-radius:8px; padding:12px; transition:border-color .15s;
}
.print-card:hover { border-color:#c4b5fd; }
.print-top { display:flex; justify-content:space-between; align-items:center; margin-bottom:4px; }
.print-vendor { font-size:.68rem; font-weight:600; text-transform:uppercase; letter-spacing:.04em; }
.print-hits { font-size:.6rem; color:var(--text-muted); background:var(--bg-base); padding:2px 8px; border-radius:10px; }
.print-agent { font-size:.8rem; font-weight:600; color:var(--text); margin-bottom:4px; }
.print-conf { display:flex; align-items:center; gap:6px; margin-bottom:6px; }
.conf-bar { height:4px; background:linear-gradient(90deg,#7c3aed,#a78bfa); border-radius:2px; min-width:2px; }
.conf-text { font-size:.6rem; color:var(--text-muted); }
.print-meta { display:flex; flex-wrap:wrap; gap:3px; align-items:center; }
.print-ja4 { font-family:"SF Mono",Consolas,monospace; font-size:.6rem; color:var(--text-muted); }
.print-host { font-size:.6rem; color:var(--text-muted); overflow:hidden; text-overflow:ellipsis; max-width:110px; }

.ai-table-section { margin-top:0; }
.agt-tag { background:rgba(124,58,237,.08); color:#5b21b6; padding:1px 6px; border-radius:3px; font-size:.64rem; font-weight:500; }
.na { color:var(--text-muted); font-size:.64rem; }
.conf-chip { font-size:.6rem; background:rgba(124,58,237,.08); color:#5b21b6; padding:1px 5px; border-radius:3px; font-variant-numeric:tabular-nums; }
.ja4-chip { font-family:"SF Mono",Consolas,monospace; font-size:.6rem; background:var(--bg-base); color:var(--text-secondary); padding:1px 4px; border-radius:3px; cursor:help; }
.ja4-chip.dim { color:var(--text-muted); }
.mono { font-family:"SF Mono",Consolas,monospace; font-size:.66rem; }
.ip-cell { color:var(--text-secondary); }
.ip-cell i { color:var(--text-muted); font-style:normal; }
.svc-dot { display:inline-block; width:6px; height:6px; border-radius:50%; margin-right:4px; vertical-align:middle; }
.svc-txt { font-size:.68rem; color:var(--text); }
.cell-host { max-width:80px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; color:var(--text-muted); font-size:.64rem; }
.owner-tag { font-size:.58rem; padding:1px 4px; border-radius:3px; background:rgba(250,204,21,0.10); color:#a16207; white-space:nowrap; }
.src-tag { font-size:.56rem; padding:1px 4px; border-radius:3px; background:rgba(92,108,240,.06); color:var(--accent); }

.ai-empty { text-align:center; padding:20px; }
.ai-empty-title { font-size:.78rem; color:var(--text-secondary); font-weight:500; margin-bottom:6px; }
.ai-empty-hint { font-size:.64rem; color:var(--text-muted); margin-bottom:2px; }
</style>
