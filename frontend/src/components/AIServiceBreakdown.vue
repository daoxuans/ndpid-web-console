<script setup lang="ts">
import { computed } from 'vue'
import { useSessionStore } from '../stores/session'

const store = useSessionStore()
const ai = computed(() => store.snapshot?.ai)

const topSvcs = computed(() => {
  const sc = ai.value?.service_counts; if (!sc) return []
  return Object.entries(sc).sort(([,a],[,b])=>b-a).slice(0, 12)
})
const svcMax = computed(() => Math.max(...topSvcs.value.map(x=>x[1]), 1))
</script>

<template>
  <div class="card">
    <div class="card-title">AI Service Breakdown</div>
    <div class="bar-list">
      <div v-for="[s,c] in topSvcs" :key="s" class="bar-row">
        <span class="bar-lbl">{{ s }}</span>
        <div class="bar-trk"><div class="bar-fill" :style="{width:(c/svcMax*100)+'%'}"></div></div>
        <span class="bar-num">{{ c }}</span>
      </div>
    </div>
    <div v-if="!topSvcs.length" style="height:80px;display:flex;align-items:center;justify-content:center;color:var(--text-muted);font-size:0.78rem">Waiting for AI data…</div>
  </div>
</template>

<style scoped>
.bar-list { display:flex; flex-direction:column; gap:3px; }
.bar-row { display:flex; align-items:center; gap:6px; }
.bar-lbl { font-size:.68rem; width:80px; text-align:right; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; color:var(--text-secondary); }
.bar-trk { flex:1; height:12px; background:var(--border-light); border-radius:3px; overflow:hidden; }
.bar-fill { height:100%; background:linear-gradient(90deg,#5c6cf0,#818cf8); border-radius:3px; min-width:2px; transition:width .3s; }
.bar-num { font-size:.68rem; color:var(--text-muted); width:24px; text-align:right; font-variant-numeric:tabular-nums; }
</style>