<script setup lang="ts">
import DashboardView from './views/DashboardView.vue'
</script>

<template>
  <DashboardView />
</template>

<style>
/* ── Design System — Light Theme ────────────────────────────── */
:root {
  --bg-base: #f6f5f3;
  --bg-surface: #ffffff;
  --bg-elevated: #f9f9f8;
  --bg-hover: #f0efed;
  --border: #e6e4df;
  --border-light: #edece7;
  --text: #1a1a18;
  --text-secondary: #5c5a54;
  --text-muted: #8c8a82;
  --accent: #5c6cf0;
  --accent-hover: #4955d4;
  --accent-dim: rgba(92, 108, 240, 0.08);
  --success: #16a34a;
  --warning: #d97706;
  --danger: #dc2626;
  --info: #2563eb;
  --radius: 8px;
  --radius-lg: 12px;
  --shadow-sm: 0 1px 2px rgba(0,0,0,0.04);
  --shadow: 0 1px 4px rgba(0,0,0,0.06), 0 2px 8px rgba(0,0,0,0.04);
  --shadow-lg: 0 4px 16px rgba(0,0,0,0.08);
  --transition: 160ms ease;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  font-family: "Segoe UI", "Helvetica Neue", Helvetica, Arial, sans-serif;
  background: var(--bg-base);
  color: var(--text);
  line-height: 1.55;
  letter-spacing: -0.01em;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #d4d2cc; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #b8b5ae; }

/* ── Common Card ───────────────────────────────────────────── */
.card {
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px;
  box-shadow: var(--shadow-sm);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.card-title {
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--text-muted);
}

/* ── Common Table ──────────────────────────────────────────── */
.table-wrap { overflow-x: auto; }

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.8rem;
}

thead th {
  text-align: left;
  padding: 8px 10px;
  color: var(--text-muted);
  font-weight: 600;
  font-size: 0.68rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  border-bottom: 1px solid var(--border);
  white-space: nowrap;
}

tbody td {
  padding: 6px 10px;
  border-bottom: 1px solid var(--border-light);
  white-space: nowrap;
}

tbody tr:hover td { background: var(--bg-hover); }

/* ── Badges ────────────────────────────────────────────────── */
.badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 0.7rem;
  font-weight: 500;
}

.badge-proto {
  background: rgba(37, 99, 235, 0.08);
  color: #1d4ed8;
}

.badge-risk {
  background: rgba(220, 38, 38, 0.08);
  color: #b91c1c;
}

.badge-conf {
  background: rgba(92, 90, 84, 0.06);
  color: var(--text-secondary);
}

/* ── Buttons ───────────────────────────────────────────────── */
.btn {
  padding: 8px 18px;
  border: none;
  border-radius: var(--radius);
  font-size: 0.84rem;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition);
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.btn:disabled { opacity: 0.35; cursor: not-allowed; }

.btn-primary {
  background: var(--accent);
  color: #fff;
}
.btn-primary:hover:not(:disabled) { background: var(--accent-hover); }

.btn-success {
  background: var(--success);
  color: #fff;
}
.btn-success:hover:not(:disabled) { background: #15803d; }

.btn-danger {
  background: var(--danger);
  color: #fff;
}
.btn-danger:hover:not(:disabled) { background: #b91c1c; }

.btn-ghost {
  background: transparent;
  color: var(--text-secondary);
  border: 1px solid var(--border);
}
.btn-ghost:hover:not(:disabled) {
  background: var(--bg-hover);
  color: var(--text);
}

/* ── Status dots ───────────────────────────────────────────── */
.status-dot {
  display: inline-block;
  width: 8px; height: 8px;
  border-radius: 50%;
  margin-right: 6px;
}
.status-dot.running { background: var(--success); box-shadow: 0 0 6px rgba(22,163,74,0.4); animation: pulse-dot 2s infinite; }
.status-dot.stopped { background: var(--text-muted); }
.status-dot.failed { background: var(--danger); }
@keyframes pulse-dot { 0%,100%{opacity:1} 50%{opacity:.3} }

/* ── Input ─────────────────────────────────────────────────── */
.input {
  background: var(--bg-base);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 8px 12px;
  font-size: 0.84rem;
  outline: none;
  transition: border-color var(--transition);
}
.input:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 2px var(--accent-dim);
}
select.input { cursor: pointer; }
</style>
