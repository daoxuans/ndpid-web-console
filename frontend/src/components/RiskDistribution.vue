<script setup lang="ts">
import { computed, watch, ref, onUnmounted } from 'vue'
import { useSessionStore } from '../stores/session'
import * as echarts from 'echarts'

const store = useSessionStore()
const chartRef = ref<HTMLDivElement>()
let chart: echarts.ECharts | null = null

const topRisks = computed(() => store.snapshot?.top_risks?.slice(0, 8) ?? [])

watch(topRisks, () => renderChart(), { deep: true })

function renderChart() {
  if (!chartRef.value || !topRisks.value.length) return
  if (!chart) chart = echarts.init(chartRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, backgroundColor: '#fff', borderColor: '#e6e4df', textStyle: { color: '#1a1a18', fontSize: 11 } },
    grid: { left: 2, right: 16, top: 6, bottom: 24, containLabel: true },
    xAxis: {
      type: 'category', data: topRisks.value.map(r => r.risk.length > 14 ? r.risk.slice(0, 12) + '…' : r.risk),
      axisLabel: { color: '#5c5a54', fontSize: 9, rotate: 25 },
      axisLine: { show: false },
    },
    yAxis: { type: 'value', axisLabel: { color: '#8c8a82', fontSize: 10 }, splitLine: { lineStyle: { color: '#f0efed' } } },
    series: [{
      type: 'bar', data: topRisks.value.map(r => r.count),
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#ef4444' }, { offset: 1, color: '#fca5a5' },
        ]),
        borderRadius: [4, 4, 0, 0],
      },
      barMaxWidth: 28,
    }],
  })
}

onUnmounted(() => chart?.dispose())
</script>

<template>
  <div class="card">
    <div class="card-title">Top Risks</div>
    <div ref="chartRef" style="height:200px"></div>
    <div v-if="!topRisks.length" style="height:200px;display:flex;align-items:center;justify-content:center;color:var(--text-muted);font-size:0.82rem">
      {{ store.snapshot?.total_risks ? 'No risk data' : 'Waiting for data…' }}
    </div>
  </div>
</template>
