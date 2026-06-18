<script setup lang="ts">
import { onMounted } from 'vue'
import { useSessionStore } from '../stores/session'
import StatsOverview from '../components/StatsOverview.vue'
import ProtocolTopN from '../components/ProtocolTopN.vue'
import DetectionPie from '../components/DetectionPie.vue'
import RiskDistribution from '../components/RiskDistribution.vue'
import AIServiceBreakdown from '../components/AIServiceBreakdown.vue'
import AIAgentBreakdown from '../components/AIAgentBreakdown.vue'
import AIProtocolPanel from '../components/AIProtocolPanel.vue'
import AIEndpointSummary from '../components/AIEndpointSummary.vue'
import FlowList from '../components/FlowList.vue'
import FlowHistory from '../components/FlowHistory.vue'
import ControlBar from '../components/ControlBar.vue'
import TopoFloat from '../components/TopoFloat.vue'

const store = useSessionStore()

onMounted(async () => {
  await store.init()
})
</script>

<template>
  <div class="dash">
    <TopoFloat />
    <ControlBar />

    <template v-if="store.snapshot">
      <div class="grid">
        <StatsOverview />
        <ProtocolTopN />
        <DetectionPie />
        <RiskDistribution />
        <AIServiceBreakdown />
        <AIAgentBreakdown />
      </div>
      <AIEndpointSummary />
      <AIProtocolPanel />
      <FlowList />
      <FlowHistory />
    </template>

    <div v-else class="loading-state">
      <p>Waiting for data from nDPIsrvd...</p>
    </div>
  </div>
</template>

<style scoped>
.dash { padding: 28px 32px; max-width: 1440px; margin: 0 auto; }

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}

.loading-state {
  text-align: center;
  padding: 60px 20px;
  color: var(--text-muted);
  font-size: 0.9rem;
}
</style>
