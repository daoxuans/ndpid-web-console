<script setup lang="ts">
import { showTopo } from '../stores/topo'
</script>

<template>
  <Teleport to="body">
    <!-- Collapsed tab (always visible when hidden) -->
    <div v-if="!showTopo" class="topo-tab" @click="showTopo = true" title="Show topology">
      <span class="tab-icon">◉</span>
      <span class="tab-label">拓扑图</span>
    </div>

    <!-- Expanded float -->
    <div v-if="showTopo" class="topo-float">
      <button class="topo-close" @click="showTopo = false" title="收起拓扑图">
        <span class="close-icon">▶</span>
        <span class="close-label">收起</span>
      </button>
      <div class="topo-inner">
        <div class="topo-title">南京润和5楼 · <strong>道轩</strong> WiFi 实时流量镜像分析</div>
        <svg viewBox="0 0 540 280" width="540" height="280">
          <defs>
            <filter id="sh" x="-20%" y="-20%" width="140%" height="140%">
              <feDropShadow dx="0" dy="3" stdDeviation="3" flood-opacity="0.10"/>
            </filter>
            <filter id="sh2" x="-20%" y="-20%" width="140%" height="140%">
              <feDropShadow dx="0" dy="1.5" stdDeviation="1.5" flood-opacity="0.08"/>
            </filter>
            <radialGradient id="glow" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stop-color="#7c3aed" stop-opacity="0.06"/>
              <stop offset="100%" stop-color="#7c3aed" stop-opacity="0"/>
            </radialGradient>
          </defs>

          <!-- Background glow around router -->
          <circle cx="220" cy="140" r="125" fill="url(#glow)"/>

          <!-- Wifi signal arcs -->
          <path d="M210,135 Q140,80 95,48" fill="none" stroke="#a78bfa" stroke-width="1" stroke-dasharray="3,5" opacity="0.35"/>
          <path d="M205,140 Q140,100 82,85" fill="none" stroke="#a78bfa" stroke-width="1" stroke-dasharray="3,5" opacity="0.35"/>
          <path d="M200,145 Q140,130 75,118" fill="none" stroke="#a78bfa" stroke-width="1" stroke-dasharray="3,5" opacity="0.35"/>
          <path d="M205,148 Q140,155 70,148" fill="none" stroke="#a78bfa" stroke-width="1" stroke-dasharray="3,5" opacity="0.35"/>

          <!-- Desktop PC -->
          <g filter="url(#sh2)" transform="translate(92, 24)">
            <rect x="0" y="0" width="24" height="16" rx="3" fill="#eef2ff" stroke="#6366f1" stroke-width="1.2"/>
            <rect x="2" y="2" width="20" height="10" rx="1" fill="#c7d2fe"/>
            <rect x="8" y="16" width="8" height="3" rx="1" fill="#6366f1"/>
            <rect x="5" y="19" width="14" height="2" rx="1" fill="#6366f1"/>
            <text x="12" y="27" text-anchor="middle" font-size="6" fill="#4338ca" font-weight="600">PC</text>
          </g>

          <!-- Laptop -->
          <g filter="url(#sh2)" transform="translate(57, 58)">
            <rect x="2" y="0" width="26" height="16" rx="3" fill="#eef2ff" stroke="#6366f1" stroke-width="1.2"/>
            <rect x="4" y="2" width="22" height="10" rx="1.5" fill="#c7d2fe"/>
            <path d="M6,16 L15,21 L24,16 L15,22 Z" fill="#6366f1" opacity="0.7"/>
            <text x="15" y="28" text-anchor="middle" font-size="6" fill="#4338ca" font-weight="600">Laptop</text>
          </g>

          <!-- Servers x3 -->
          <g filter="url(#sh2)" transform="translate(38, 96)">
            <rect x="0" y="0" width="12" height="20" rx="2" fill="#fef3c7" stroke="#d97706" stroke-width="1.2"/>
            <rect x="3" y="3" width="6" height="3" rx="0.5" fill="#fcd34d"/>
            <rect x="3" y="8" width="6" height="3" rx="0.5" fill="#fcd34d"/>
            <rect x="3" y="13" width="6" height="3" rx="0.5" fill="#fcd34d"/>
            <circle cx="4" cy="3" r="1" fill="#16a34a" opacity="0.7"/>
            <circle cx="4" cy="13" r="1" fill="#16a34a" opacity="0.7"/>
            <text x="6" y="27" text-anchor="middle" font-size="6" fill="#b45309" font-weight="600">Srv</text>
          </g>
          <g filter="url(#sh2)" transform="translate(54, 96)">
            <rect x="0" y="0" width="12" height="20" rx="2" fill="#fef3c7" stroke="#d97706" stroke-width="1.2"/>
            <rect x="3" y="3" width="6" height="3" rx="0.5" fill="#fcd34d"/>
            <rect x="3" y="8" width="6" height="3" rx="0.5" fill="#fcd34d"/>
            <rect x="3" y="13" width="6" height="3" rx="0.5" fill="#fcd34d"/>
            <circle cx="4" cy="3" r="1" fill="#16a34a" opacity="0.7"/>
            <circle cx="4" cy="13" r="1" fill="#16a34a" opacity="0.7"/>
            <text x="6" y="27" text-anchor="middle" font-size="6" fill="#b45309" font-weight="600">Srv</text>
          </g>
          <g filter="url(#sh2)" transform="translate(70, 96)">
            <rect x="0" y="0" width="12" height="20" rx="2" fill="#fef3c7" stroke="#d97706" stroke-width="1.2"/>
            <rect x="3" y="3" width="6" height="3" rx="0.5" fill="#fcd34d"/>
            <rect x="3" y="8" width="6" height="3" rx="0.5" fill="#fcd34d"/>
            <rect x="3" y="13" width="6" height="3" rx="0.5" fill="#fcd34d"/>
            <circle cx="4" cy="3" r="1" fill="#16a34a" opacity="0.7"/>
            <circle cx="4" cy="13" r="1" fill="#16a34a" opacity="0.7"/>
            <text x="6" y="27" text-anchor="middle" font-size="6" fill="#b45309" font-weight="600">Srv</text>
          </g>

          <!-- Phone/Tablet/IoT -->
          <g filter="url(#sh2)" transform="translate(42, 138)">
            <rect x="0" y="0" width="12" height="22" rx="3" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.2"/>
            <rect x="2" y="3" width="8" height="14" rx="1" fill="#bbf7d0"/>
            <circle cx="6" cy="19" r="1.5" fill="#16a34a"/>
            <rect x="4" y="1" width="4" height="1" rx="0.5" fill="#16a34a"/>
            <text x="6" y="28" text-anchor="middle" font-size="6" fill="#15803d" font-weight="600">Phone</text>
          </g>
          <g filter="url(#sh2)" transform="translate(67, 144)">
            <rect x="0" y="0" width="18" height="24" rx="4" fill="#fef2f2" stroke="#ef4444" stroke-width="1.2"/>
            <rect x="2" y="3" width="14" height="16" rx="1.5" fill="#fecaca"/>
            <circle cx="9" cy="22" r="1.5" fill="#ef4444"/>
            <text x="9" y="31" text-anchor="middle" font-size="6" fill="#dc2626" font-weight="600">Tab</text>
          </g>
          <g filter="url(#sh2)" transform="translate(98, 150)">
            <rect x="0" y="0" width="14" height="14" rx="7" fill="#f5f3ff" stroke="#8b5cf6" stroke-width="1.2"/>
            <circle cx="7" cy="7" r="3.5" fill="#ddd6fe"/>
            <circle cx="7" cy="7" r="1.5" fill="#8b5cf6"/>
            <text x="7" y="20" text-anchor="middle" font-size="6" fill="#7c3aed" font-weight="600">IoT</text>
          </g>

          <!-- More device tags -->
          <g transform="translate(125, 72)">
            <rect x="0" y="0" width="14" height="10" rx="2" fill="#fff7ed" stroke="#f97316" stroke-width="1"/>
            <text x="7" y="7" text-anchor="middle" font-size="5" fill="#ea580c" font-weight="700">AI</text>
          </g>
          <g transform="translate(130, 102)">
            <rect x="0" y="0" width="14" height="10" rx="2" fill="#ecfdf5" stroke="#10b981" stroke-width="1"/>
            <text x="7" y="7" text-anchor="middle" font-size="5" fill="#059669" font-weight="700">AI</text>
          </g>
          <g transform="translate(115, 130)">
            <rect x="0" y="0" width="14" height="10" rx="2" fill="#fffbeb" stroke="#f59e0b" stroke-width="1"/>
            <text x="7" y="7" text-anchor="middle" font-size="5" fill="#d97706" font-weight="700">AI</text>
          </g>
          <g transform="translate(128, 120)">
            <rect x="0" y="0" width="14" height="10" rx="2" fill="#f0f9ff" stroke="#0ea5e9" stroke-width="1"/>
            <text x="7" y="7" text-anchor="middle" font-size="5" fill="#0284c7" font-weight="700">AI</text>
          </g>
          <text x="128" y="168" text-anchor="middle" font-size="9" fill="#8c8a82">... 20+ devices</text>

          <!-- Home WiFi Router -->
          <g filter="url(#sh)" transform="translate(190, 108)">
            <polygon points="30,28 50,20 70,28 70,46 50,54 30,46" fill="#ddd6fe" stroke="#6d28d9" stroke-width="1.3"/>
            <polygon points="30,28 50,20 50,38 30,46" fill="#ede9fe" stroke="#6d28d9" stroke-width="1"/>
            <polygon points="50,20 70,28 50,38" fill="#c4b5fd" stroke="#6d28d9" stroke-width="0.8" opacity="0.7"/>
            <circle cx="36" cy="31" r="1.5" fill="#16a34a"/>
            <circle cx="40" cy="30" r="1.5" fill="#22c55e"/>
            <circle cx="44" cy="29" r="1.5" fill="#f59e0b"/>
          </g>
          <line x1="240" y1="128" x2="240" y2="100" stroke="#7c3aed" stroke-width="1.8"/>
          <circle cx="240" cy="100" r="2" fill="#8b5cf6"/>
          <path d="M244,104 Q252,98 260,104" fill="none" stroke="#8b5cf6" stroke-width="1" opacity="0.6"/>
          <path d="M244,100 Q255,90 266,100" fill="none" stroke="#8b5cf6" stroke-width="0.8" opacity="0.4"/>
          <path d="M244,96 Q258,82 272,96" fill="none" stroke="#8b5cf6" stroke-width="0.6" opacity="0.25"/>
          <text x="240" y="172" text-anchor="middle" font-size="9" fill="#5b21b6" font-weight="700">Home WiFi</text>
          <text x="240" y="183" text-anchor="middle" font-size="6.5" fill="#8b5cf6">Router</text>

          <!-- Mirror line -->
          <line x1="270" y1="132" x2="320" y2="132" stroke="#dc2626" stroke-width="1.5" stroke-dasharray="5,4" opacity="0.5"/>
          <polygon points="317,128 325,132 317,136" fill="#dc2626" opacity="0.6"/>
          <text x="295" y="124" text-anchor="middle" font-size="6.5" fill="#dc2626" font-weight="600">Port Mirror</text>

          <!-- Probe -->
          <g filter="url(#sh)" transform="translate(335, 108)">
            <polygon points="20,10 36,4 52,10 52,32 36,38 20,32" fill="#fef2f2" stroke="#dc2626" stroke-width="1.3"/>
            <circle cx="36" cy="20" r="7" fill="none" stroke="#ef4444" stroke-width="1.5"/>
            <line x1="40" y1="24" x2="47" y2="31" stroke="#dc2626" stroke-width="2" stroke-linecap="round"/>
          </g>
          <text x="371" y="168" text-anchor="middle" font-size="9" fill="#991b1b" font-weight="700">Traffic Probe</text>
          <text x="371" y="180" text-anchor="middle" font-size="6.5" fill="#b91c1c">nDPI Engine</text>

          <!-- Dashboard -->
          <line x1="393" y1="125" x2="425" y2="125" stroke="#16a34a" stroke-width="1.3"/>
          <polygon points="422,122 429,125 422,128" fill="#16a34a"/>
          <rect x="432" y="110" width="50" height="30" rx="5" fill="rgba(22,163,74,0.06)" stroke="rgba(22,163,74,0.2)" stroke-width="1"/>
          <text x="457" y="123" text-anchor="middle" font-size="7" fill="#15803d" font-weight="700">Dashboard</text>
          <text x="457" y="134" text-anchor="middle" font-size="5.5" fill="#166534">nDPI AI Analyzer</text>

          <!-- AI Agent badge bar -->
          <g transform="translate(30, 220)">
            <rect x="0" y="0" width="480" height="32" rx="7" fill="#faf5ff" stroke="rgba(124,58,237,0.15)" stroke-width="1"/>
            <rect x="12" y="7" width="54" height="18" rx="4" fill="#d97706" opacity="0.12"/>
            <text x="39" y="19" text-anchor="middle" font-size="7.5" fill="#d97706" font-weight="700">Claude Code</text>
            <rect x="72" y="7" width="44" height="18" rx="4" fill="#10a37f" opacity="0.12"/>
            <text x="94" y="19" text-anchor="middle" font-size="7.5" fill="#10a37f" font-weight="700">Copilot</text>
            <rect x="122" y="7" width="54" height="18" rx="4" fill="#2563eb" opacity="0.12"/>
            <text x="149" y="19" text-anchor="middle" font-size="7.5" fill="#2563eb" font-weight="700">DeepSeek</text>
            <rect x="182" y="7" width="50" height="18" rx="4" fill="#dc2626" opacity="0.12"/>
            <text x="207" y="19" text-anchor="middle" font-size="7.5" fill="#dc2626" font-weight="700">Doubao</text>
            <rect x="238" y="7" width="40" height="18" rx="4" fill="#6366f1" opacity="0.12"/>
            <text x="258" y="19" text-anchor="middle" font-size="7.5" fill="#6366f1" font-weight="700">Qoder</text>
            <rect x="284" y="7" width="38" height="18" rx="4" fill="#ef4444" opacity="0.12"/>
            <text x="303" y="19" text-anchor="middle" font-size="7.5" fill="#ef4444" font-weight="700">Trae</text>
            <rect x="328" y="7" width="52" height="18" rx="4" fill="#f97316" opacity="0.12"/>
            <text x="354" y="19" text-anchor="middle" font-size="7.5" fill="#f97316" font-weight="700">Lingma</text>
            <text x="402" y="19" font-size="7.5" fill="#8c8a82" font-weight="600">+ more...</text>
          </g>
        </svg>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
/* ── Expanded float ── */
.topo-float {
  position: fixed;
  top: 16px;
  right: 16px;
  z-index: 9999;
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  box-shadow: 0 12px 40px rgba(0,0,0,0.12), 0 4px 10px rgba(0,0,0,0.06);
  padding: 0;
  max-width: 580px;
  transition: transform 0.25s ease, opacity 0.25s ease;
}

.topo-close {
  position: absolute;
  top: 10px;
  left: 14px;
  background: none;
  border: none;
  font-size: 14px;
  color: var(--text-muted);
  cursor: pointer;
  line-height: 1;
  padding: 4px 7px;
  border-radius: 6px;
  z-index: 1;
  transition: all 0.15s;
}
.topo-close:hover { background: var(--bg-hover); color: var(--text); }

.topo-inner {
  padding: 14px 18px 14px;
}

.topo-title {
  font-size: 0.68rem;
  font-weight: 600;
  color: var(--text-secondary);
  text-align: center;
  margin-bottom: 8px;
}

.topo-title strong {
  font-weight: 750;
  color: var(--text);
}

/* ── Collapsed side tab ── */
.topo-tab {
  position: fixed;
  right: 0;
  top: 50%;
  transform: translateY(-50%);
  z-index: 9999;
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-right: none;
  border-radius: 10px 0 0 10px;
  padding: 10px 6px;
  cursor: pointer;
  writing-mode: vertical-rl;
  text-orientation: mixed;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  box-shadow: -2px 0 12px rgba(0,0,0,0.06);
  transition: all 0.2s ease;
  user-select: none;
}
.topo-tab:hover {
  background: var(--accent-dim);
  border-color: var(--accent);
  box-shadow: -4px 0 18px rgba(92,108,240,0.15);
}
.topo-tab:hover .tab-icon { color: var(--accent); }

.tab-icon {
  font-size: 14px;
  color: var(--text-muted);
  transition: color 0.15s;
}

.tab-label {
  font-size: 11px;
  font-weight: 600;
  color: var(--text-secondary);
  letter-spacing: 0.1em;
}
</style>
