<script setup lang="ts">
import { computed, watch, ref, onUnmounted } from 'vue'
import { useSessionStore } from '../stores/session'
import * as echarts from 'echarts'

const store = useSessionStore()
const chartRef = ref<HTMLDivElement>()
let chart: echarts.ECharts | null = null

const top10 = computed(() => store.snapshot?.top_protocols?.slice(0, 12) ?? [])

watch(top10, () => renderChart(), { deep: true })

function renderChart() {
  if (!chartRef.value || !top10.value.length) return
  if (!chart) chart = echarts.init(chartRef.value, undefined, { renderer: 'canvas' })
  chart.setOption({
    tooltip: {
      trigger: 'axis', axisPointer: { type: 'shadow' },
      backgroundColor: '#fff', borderColor: '#e6e4df',
      textStyle: { color: '#1a1a18', fontSize: 11 },
    },
    grid: { left: 2, right: 2, top: 6, bottom: 22, containLabel: true },
    xAxis: {
      type: 'value', axisLabel: { color: '#8c8a82', fontSize: 10 },
      splitLine: { lineStyle: { color: '#f0efed' } },
    },
    yAxis: {
      type: 'category', data: [...top10.value].reverse().map(p => p.name.length > 18 ? p.name.slice(0, 16) + '…' : p.name),
      axisLabel: { color: '#5c5a54', fontSize: 10 },
      axisLine: { show: false }, axisTick: { show: false },
    },
    series: [{
      type: 'bar', data: [...top10.value].reverse().map(p => p.count),
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
          { offset: 0, color: '#5c6cf0' }, { offset: 1, color: '#818cf8' },
        ]),
        borderRadius: [0, 4, 4, 0],
      },
      barMaxWidth: 20,
    }],
  })
}

onUnmounted(() => chart?.dispose())
</script>

<template>
  <div class="card">
    <div class="card-title">Top Protocols</div>
    <div ref="chartRef" style="height: 260px"></div>
    <div v-if="!top10.length" style="height:260px;display:flex;align-items:center;justify-content:center;color:var(--text-muted);font-size:0.82rem">Waiting for data…</div>
  </div>
</template>
