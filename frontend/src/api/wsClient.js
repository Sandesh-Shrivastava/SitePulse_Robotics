const WS_BASE = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000'

/**
 * WebSocket client with auto-reconnect for the operator feed.
 * 
 * Usage:
 *   const client = createWsClient((msg) => console.log(msg))
 *   client.connect()
 *   // later:
 *   client.disconnect()
 */
export function createWsClient(onMessage, onStatusChange) {
  let ws = null
  let reconnectTimer = null
  let reconnectDelay = 1000
  let shouldReconnect = true

  function connect() {
    if (ws && ws.readyState === WebSocket.OPEN) return
    onStatusChange?.('connecting')

    ws = new WebSocket(`${WS_BASE}/ws/operator`)

    ws.onopen = () => {
      onStatusChange?.('connected')
      reconnectDelay = 1000  // Reset backoff
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        onMessage(data)
      } catch (e) {
        console.warn('[WS] Failed to parse message:', e)
      }
    }

    ws.onerror = (err) => {
      console.error('[WS] Error:', err)
      onStatusChange?.('error')
    }

    ws.onclose = () => {
      onStatusChange?.('disconnected')
      if (shouldReconnect) {
        reconnectTimer = setTimeout(() => {
          reconnectDelay = Math.min(reconnectDelay * 1.5, 10000)  // Exponential backoff, max 10s
          connect()
        }, reconnectDelay)
      }
    }
  }

  function disconnect() {
    shouldReconnect = false
    clearTimeout(reconnectTimer)
    ws?.close()
  }

  return { connect, disconnect }
}
