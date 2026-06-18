<script setup lang="ts">
import { computed } from 'vue'
import { useSessionStore } from '../stores/session'

const store = useSessionStore()
const flows = computed(() => store.snapshot?.recent_flows ?? [])

function trunc(s: string, n: number) {
  return s && s.length > n ? s.slice(0, n) + '…' : s || '—'
}
</script>

<template>
  <div class="card">
    <div class="card-header">
      <span class="card-title">Active Flows ({{ flows.length }})</span>
    </div>
    <div class="table-wrap">
      <table v-if="flows.length">
        <thead>
          <tr>
            <th style="width:40px">ID</th>
            <th style="width:120px">Source</th>
            <th style="width:120px">Destination</th>
            <th style="width:90px">Protocol</th>
            <th style="width:70px">Category</th>
            <th style="min-width:80px">Hostname</th>
            <th style="width:40px">Risks</th>
            <th style="width:70px">Event</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="f in flows.slice(0, 50)" :key="f.flow_id">
            <td class="mono">{{ f.flow_id }}</td>
            <td class="mono">{{ trunc(f.src_ip, 14) }}<i v-if="f.src_port">:{{ f.src_port }}</i></td>
            <td class="mono">{{ trunc(f.dst_ip, 14) }}<i v-if="f.dst_port">:{{ f.dst_port }}</i></td>
            <td><span class="badge badge-proto">{{ f.proto || '—' }}</span></td>
            <td class="dim">{{ f.category || '—' }}</td>
            <td class="mono dim" :title="f.hostname">{{ trunc(f.hostname, 20) }}</td>
            <td><span :class="['badge', f.risk_count ? 'badge-risk' : '']">{{ f.risk_count || 0 }}</span></td>
            <td><span class="evt-tag" :class="f.flow_event_name">{{ f.flow_event_name }}</span></td>
          </tr>
        </tbody>
      </table>
      <div v-else class="empty">No active flows…</div>
    </div>
  </div>
</template>

<style scoped>
.mono { font-family: "SF Mono", "Cascadia Code", Consolas, monospace; font-size: 0.7rem; }
.mono i { color: var(--text-muted); font-style: normal; }
.dim { color: var(--text-secondary); font-size: 0.72rem; }
.empty { padding: 40px; text-align: center; color: var(--text-muted); font-size: 0.82rem; }

.evt-tag { font-size: 0.62rem; padding: 1px 6px; border-radius: 3px; font-weight: 500; }
.evt-tag.detected { background: rgba(22,163,74,0.08); color: var(--success); }
.evt-tag.guessed { background: rgba(217,119,6,0.08); color: var(--warning); }
.evt-tag.not-detected { background: rgba(220,38,38,0.08); color: var(--danger); }
.evt-tag.end { background: rgba(140,138,130,0.06); color: var(--text-muted); }
.evt-tag.idle { background: rgba(140,138,130,0.06); color: var(--text-muted); }
.evt-tag.new { background: rgba(37,99,235,0.06); color: #1d4ed8; }
</style>
