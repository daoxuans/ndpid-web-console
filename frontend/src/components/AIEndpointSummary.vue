<script setup lang="ts">
import { computed } from 'vue'
import { useSessionStore } from '../stores/session'
import type { EndpointSummary } from '../types/session'

const store = useSessionStore()
const endpoints = computed<EndpointSummary[]>(() => store.snapshot?.ai?.endpoint_summary ?? [])

const totalIPs = computed(() => endpoints.value.length)
const totalAF = computed(() => endpoints.value.reduce((s, e) => s + e.flow_count, 0))

function agentList(e: EndpointSummary): string {
  return Object.entries(e.agents).map(([k, v]) => `${k}×${v}`).join(', ')
}
function svcList(e: EndpointSummary): string {
  return Object.entries(e.services).map(([k, v]) => `${k}×${v}`).join(', ')
}
</script>

<template>
  <div v-if="endpoints.length > 0" class="ep-card">
    <div class="ep-header">
      <div class="ep-title-group">
        <h2>AI Endpoint Summary</h2>
        <span class="ep-summary">{{ totalIPs }} IPs · {{ totalAF }} AI flows</span>
      </div>
    </div>

    <div class="ep-grid">
      <div v-for="ep in endpoints" :key="ep.ip" class="ep-item">
        <div class="ep-top">
          <div>
            <span class="ep-ip">{{ ep.ip }}</span>
            <span v-if="ep.owner" class="ep-owner">{{ ep.owner }}</span>
          </div>
          <span class="ep-count">{{ ep.flow_count }} flows</span>
        </div>
        <div class="ep-row">
          <span class="ep-label">Agents</span>
          <span class="ep-value" :title="agentList(ep)">{{ agentList(ep) }}</span>
        </div>
        <div class="ep-row">
          <span class="ep-label">Services</span>
          <span class="ep-value" :title="svcList(ep)">{{ svcList(ep) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.ep-card {
  background: linear-gradient(135deg, #f8f6ff 0%, #faf5ff 40%, #f8f7f5 100%);
  border: 1px solid #d5c8f0;
  border-radius: var(--radius-lg);
  padding: 18px 22px;
  margin-bottom: 16px;
  box-shadow: var(--shadow-sm);
}

.ep-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}

.ep-title-group {
  display: flex;
  align-items: baseline;
  gap: 8px;
}

.ep-title-group h2 {
  font-size: 0.9rem;
  font-weight: 600;
  color: #5b21b6;
  margin: 0;
}

.ep-summary {
  font-size: 0.7rem;
  color: var(--text-muted);
}

.ep-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 10px;
}

.ep-item {
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 12px 14px;
  transition: border-color 0.15s;
}

.ep-item:hover {
  border-color: #c4b5fd;
}

.ep-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.ep-ip {
  font-family: "SF Mono", Consolas, monospace;
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--text);
}

.ep-count {
  font-size: 0.64rem;
  color: var(--text-muted);
  background: var(--bg-base);
  padding: 2px 8px;
  border-radius: 10px;
}

.ep-row {
  display: flex;
  gap: 8px;
  margin-bottom: 3px;
  font-size: 0.68rem;
  line-height: 1.45;
}

.ep-label {
  flex-shrink: 0;
  width: 50px;
  color: var(--text-muted);
  font-weight: 500;
}

.ep-value {
  color: var(--text-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
