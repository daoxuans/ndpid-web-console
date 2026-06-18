<script setup lang="ts">
import { computed, watch, ref, onUnmounted } from 'vue'
import { useSessionStore } from '../stores/session'
import * as echarts from 'echarts'

const store = useSessionStore()
const chartRef = ref<HTMLDivElement>()
let chart: echarts.ECharts | null = null

const pieData = computed(() => {
  const s = store.snapshot; if (!s) return []
  return [
    { name: 'Detected', value: s.detected_flows },
    { name: 'Guessed', value: s.guessed_flows },
    { name: 'Not Detected', value: s.not_detected_flows },
  ].filter(d => d.value > 0)
})

watch(pieData, () => renderChart(), { deep: true })

function renderChart() {
  if (!chartRef.value || !pieData.value.length) return
  if (!chart) chart = echarts.init(chartRef.value)
  chart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)', backgroundColor: '#fff', borderColor: '#e6e4df', textStyle: { color: '#1a1a18', fontSize: 11 } },
    series: [{
      type: 'pie', radius: ['34%', '64%'], center: ['50%', '50%'],
      data: pieData.value,
      label: { color: '#5c5a54', fontSize: 11 },
      labelLine: { lineStyle: { color: '#d4d2cc' } },
      itemStyle: { borderRadius: 3, borderColor: '#fff', borderWidth: 2 },
      color: ['#16a34a', '#d97706', '#dc2626'],
    }],
  })
}

onUnmounted(() => chart?.dispose())
</script>

<template>
  <div class="card">
    <div class="card-title">Detection Results</div>
    <div ref="chartRef" style="height:200px"></div>
    <div v-if="!pieData.length" style="height:200px;display:flex;align-items:center;justify-content:center;color:var(--text-muted);font-size:0.82rem">Waiting for data…</div>
  </div>
</template>
