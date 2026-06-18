<script setup lang="ts">
import { showTopo } from '../stores/topo'
</script>

<template>
  <div class="control-card">
    <div class="control-layout">
      <div class="brand-row">
        <button class="topo-toggle" @click="showTopo = !showTopo" :title="showTopo ? 'Hide topology' : 'Show topology'">
          <span v-if="showTopo">◉</span>
          <span v-else>◎</span>
        </button>
        <span class="brand-mark">&#9670;</span>
        <h1>ISG-Probe Web Console</h1>
        <span class="version-tag">v0.1</span>
      </div>

      <div class="control-right">
        <div class="status-block">
          <span class="status-line">
            <span class="status-dot running"></span>
            <strong>Live</strong>
          </span>
          <span class="status-meta">monitoring nDPIsrvd</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.control-card {
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 16px 22px;
  box-shadow: var(--shadow);
  margin-bottom: 22px;
}

.control-layout {
  display: flex;
  align-items: center;
  gap: 18px;
  flex-wrap: wrap;
}

.brand-row {
  display: flex;
  align-items: center;
  gap: 7px;
  flex-shrink: 0;
}

.brand-mark {
  font-size: 1rem;
  color: var(--accent);
}

.brand-row h1 {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text);
}

.version-tag {
  font-size: 0.6rem;
  background: var(--accent-dim);
  color: var(--accent);
  padding: 1px 6px;
  border-radius: 4px;
  font-weight: 500;
}

.control-right {
  margin-left: auto;
}

.topo-toggle {
  background: none;
  border: 1px solid var(--border);
  border-radius: 50%;
  width: 26px;
  height: 26px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  cursor: pointer;
  color: var(--text-muted);
  transition: all 0.15s;
  padding: 0;
  line-height: 1;
}
.topo-toggle:hover {
  border-color: var(--accent);
  color: var(--accent);
  background: var(--accent-dim);
}

.status-block {
  display: flex;
  flex-direction: column;
  gap: 1px;
  font-size: 0.78rem;
}

.status-line {
  display: flex;
  align-items: center;
  gap: 4px;
}

.status-line strong {
  text-transform: capitalize;
  font-size: 0.82rem;
  color: var(--success);
}

.status-meta {
  font-family: "SF Mono", "Cascadia Code", Consolas, monospace;
  font-size: 0.7rem;
  color: var(--text-muted);
}

.status-dot.running { background: var(--success); box-shadow: 0 0 6px rgba(22,163,74,0.4); animation: pulse-dot 2s infinite; }
@keyframes pulse-dot { 0%,100%{opacity:1} 50%{opacity:.3} }
</style>
