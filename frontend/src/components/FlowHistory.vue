<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'

const flows = ref<any[]>([])
const total = ref(0)
const protoF = ref('')
const ipF = ref('')
const loading = ref(false)
const page = ref(0)
const PAGE = 50

let timer: number | null = null

async function load() {
  loading.value = true
  try {
    const p = new URLSearchParams({ limit: String(PAGE), offset: String(page.value * PAGE) })
    if (protoF.value) p.set('proto', protoF.value)
    if (ipF.value) p.set('ip', ipF.value)
    const r = await fetch(`/api/v1/flows?${p}`)
    const d = await r.json()
    flows.value = d.flows ?? []; total.value = d.total ?? 0
  } catch { /* ignore */ }
  finally { loading.value = false }
}

function onFilter() {
  if (timer) clearTimeout(timer)
  timer = window.setTimeout(() => { page.value = 0; load() }, 400)
}

onMounted(() => { load() })

const pages = computed(() => Math.ceil(total.value / PAGE))
</script>

<template>
  <div class="card">
    <div class="card-header">
      <span class="card-title">Flow History ({{ total }} records)</span>
    </div>

    <div class="filter-row">
      <input v-model="protoF" class="input" placeholder="Protocol…" @input="onFilter" />
      <input v-model="ipF" class="input" placeholder="IP…" @input="onFilter" />
      <span class="filter-info" v-if="!loading">{{ flows.length }} / {{ total }}</span>
      <span class="filter-info" v-else>Loading…</span>
    </div>

    <div class="table-wrap">
      <table v-if="flows.length">
        <thead>
          <tr>
            <th>#</th><th>Protocol</th><th>Source</th><th></th><th>Destination</th>
            <th>Hostname</th><th>Risks</th><th>Bytes</th><th>Conf</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(f, i) in flows" :key="f.id ?? i">
            <td class="mono dim">{{ page * PAGE + i + 1 }}</td>
            <td><span class="badge badge-proto">{{ f.proto || '—' }}</span></td>
            <td class="mono cell-ip">{{ f.src_ip }}<i v-if="f.src_port">:{{ f.src_port }}</i></td>
            <td class="arrow">→</td>
            <td class="mono cell-ip">{{ f.dst_ip }}<i v-if="f.dst_port">:{{ f.dst_port }}</i></td>
            <td class="mono dim" :title="f.hostname">{{ (f.hostname || '—').slice(0, 24) }}</td>
            <td><span :class="['badge', f.risk_count ? 'badge-risk' : '']">{{ f.risk_count || 0 }}</span></td>
            <td class="mono dim">{{ ((f.src_bytes || 0) + (f.dst_bytes || 0)).toLocaleString() }}</td>
            <td><span class="badge badge-conf">{{ f.confidence || '—' }}</span></td>
          </tr>
        </tbody>
      </table>
      <div v-else class="empty">{{ loading ? 'Loading…' : 'No flow records yet. Flows are saved when they end.' }}</div>
    </div>

    <div v-if="pages > 1" class="pagination">
      <button class="btn btn-ghost btn-sm" :disabled="page === 0" @click="page--; load()">← Prev</button>
      <span class="page-info">{{ page + 1 }} / {{ pages }}</span>
      <button class="btn btn-ghost btn-sm" :disabled="(page + 1) * PAGE >= total" @click="page++; load()">Next →</button>
    </div>
  </div>
</template>

<style scoped>
.filter-row {
  display: flex; gap: 8px; margin-bottom: 12px; flex-wrap: wrap; align-items: center;
}
.filter-row .input { flex: 1; min-width: 120px; font-size: 0.76rem; padding: 6px 10px; }
.filter-info { font-size: 0.7rem; color: var(--text-muted); }

.mono { font-family: "SF Mono", "Cascadia Code", Consolas, monospace; font-size: 0.68rem; }
.mono i { color: var(--text-muted); font-style: normal; }
.dim { color: var(--text-muted); }
.cell-ip { max-width: 120px; overflow: hidden; text-overflow: ellipsis; }
.arrow { color: var(--text-muted); padding: 0 2px; font-size: 0.7rem; }

.empty { padding: 40px; text-align: center; color: var(--text-muted); font-size: 0.82rem; }
.pagination { display: flex; justify-content: center; align-items: center; gap: 12px; margin-top: 14px; }
.btn-sm { padding: 5px 12px; font-size: 0.74rem; }
.page-info { font-size: 0.72rem; color: var(--text-muted); }
</style>
