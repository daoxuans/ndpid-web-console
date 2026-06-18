<script setup lang="ts">
import { computed } from 'vue'
import { useSessionStore } from '../stores/session'

const store = useSessionStore()
const ai = computed(() => store.snapshot?.ai)

const topAgents = computed(() => {
  const ac = ai.value?.agent_counts; if (!ac) return []
  return Object.entries(ac).sort(([,a],[,b])=>b-a)
})
const agtMax = computed(() => Math.max(...topAgents.value.map(x=>x[1]), 1))
</script>

<template>
  <div class="card">
    <div class="card-title">AI Agent Breakdown</div>
    <div class="bar-list">
      <div v-for="[a,c] in topAgents" :key="a" class="bar-row">
        <span class="agt-lbl">{{ a }}</span>
        <div class="bar-trk"><div class="bar-fill" :style="{width:(c/agtMax*100)+'%'}"></div></div>
        <span class="bar-num">{{ c }}</span>
      </div>
    </div>
    <div v-if="!topAgents.length" style="height:80px;display:flex;align-items:center;justify-content:center;color:var(--text-muted);font-size:0.78rem">Inferred from multi-signal analysis…</div>
  </div>
</template>

<style scoped>
.bar-list { display:flex; flex-direction:column; gap:3px; }
.bar-row { display:flex; align-items:center; gap:6px; }
.agt-lbl { font-size:.68rem; font-weight:500; width:80px; text-align:right; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; color:#5b21b6; }
.bar-trk { flex:1; height:12px; background:var(--border-light); border-radius:3px; overflow:hidden; }
.bar-fill { height:100%; background:linear-gradient(90deg,#7c3aed,#a78bfa); border-radius:3px; min-width:2px; transition:width .3s; }
.bar-num { font-size:.68rem; color:var(--text-muted); width:24px; text-align:right; font-variant-numeric:tabular-nums; }
</style>
