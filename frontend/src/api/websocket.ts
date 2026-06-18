import type { WsMessage } from '../types/session'

export type WsCallback = (msg: WsMessage) => void

export class WsClient {
  private ws: WebSocket | null = null
  private callback: WsCallback | null = null
  private reconnectTimer: number | null = null
  private baseUrl: string = ''

  connect(callback: WsCallback) {
    this.callback = callback
    this.baseUrl = window.location.host
    this._doConnect()
  }

  private _doConnect() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const url = `${protocol}//${this.baseUrl}/api/v1/ws`
    this.ws = new WebSocket(url)
    this.ws.onmessage = (event) => {
      try {
        const msg: WsMessage = JSON.parse(event.data)
        this.callback?.(msg)
      } catch { /* ignore parse errors */ }
    }
    this.ws.onclose = () => {
      this.ws = null
      this.reconnectTimer = window.setTimeout(() => {
        if (this.callback) this._doConnect()
      }, 3000)
    }
    this.ws.onerror = () => {
      this.ws?.close()
    }
  }

  disconnect() {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }
    this.ws?.close()
    this.ws = null
    this.callback = null
  }

  ping() {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ type: 'ping' }))
    }
  }
}
