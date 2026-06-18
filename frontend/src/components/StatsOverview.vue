<script setup lang="ts">
import { computed } from 'vue'
import { useSessionStore } from '../stores/session'

const store = useSessionStore()
const s = computed(() => store.snapshot)

const metrics = computed(() => [
  { label: 'Total Flows', value: s.value?.total_flows ?? '—' },
  { label: 'Active', value: s.value?.active_flows ?? '—', color: '#16a34a' },
  { label: 'Ended', value: s.value?.ended_flows ?? '—', color: '#8c8a82' },
  { label: 'Idle', value: s.value?.idle_flows ?? '—', color: '#d97706' },
  { label: 'Detected', value: s.value?.detected_flows ?? '—', color: '#2563eb' },
  { label: 'Guessed', value: s.value?.guessed_flows ?? '—', color: '#d97706' },
  { label: 'Risks', value: s.value?.total_risks ?? '—', color: '#dc2626' },
  { label: 'Events', value: s.value?.total_events ?? '—', color: '#5c6cf0' },
])
</script>

<template>
  <div class="card">
    <div class="card-title">Overview</div>
    <div class="metric-grid">
      <div v-for="m in metrics" :key="m.label" class="metric">
        <span class="metric-value" :style="m.color ? { color: m.color } : {}">{{ m.value }}</span>
        <span class="metric-label">{{ m.label }}</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.card { min-height: 120px; }

.metric-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 6px;
}

.metric {
  text-align: center;
  padding: 10px 4px;
  background: var(--bg-base);
  border-radius: var(--radius);
}

.metric-value {
  display: block;
  font-size: 1.2rem;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.02em;
}

.metric-label {
  display: block;
  font-size: 0.66rem;
  color: var(--text-muted);
  margin-top: 1px;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
</style>
