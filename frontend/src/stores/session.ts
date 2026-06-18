import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { SnapshotData, WsMessage } from '../types/session'
import { fetchStats } from '../api/stats'
import { WsClient } from '../api/websocket'

export const useSessionStore = defineStore('session', () => {
  const snapshot = ref<SnapshotData | null>(null)
  const connected = ref(false)
  const wsClient = new WsClient()

  function onWsMessage(msg: WsMessage) {
    if (msg.type === 'snapshot' && msg.data) {
      snapshot.value = msg.data
    }
  }

  async function init() {
    // Load initial state from REST API
    try {
      const stats = await fetchStats()
      snapshot.value = stats
    } catch {
      // OK — WS will fill it in shortly
    }
    // Connect WebSocket for live updates
    wsClient.connect(onWsMessage)
    connected.value = true
  }

  return {
    snapshot,
    connected,
    init,
  }
})
