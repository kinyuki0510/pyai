import { WebSocketMessage } from '../types/simulation'

type MessageHandler = (message: WebSocketMessage) => void

export class WebSocketService {
  private ws: WebSocket | null = null
  private handlers: MessageHandler[] = []

  connect(simulationId: string): void {
    const url = `ws://${window.location.host}/ws/simulations/${simulationId}`
    this.ws = new WebSocket(url)
    this.ws.onmessage = (event) => {
      try {
        const message: WebSocketMessage = JSON.parse(event.data)
        this.handlers.forEach((h) => h(message))
      } catch {
        // ignore malformed messages
      }
    }
  }

  disconnect(): void {
    this.ws?.close()
    this.ws = null
  }

  sendCursorPosition(x: number, y: number, charge: number): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ type: 'cursor_position', x, y, charge }))
    }
  }

  onMessage(handler: MessageHandler): () => void {
    this.handlers.push(handler)
    return () => {
      this.handlers = this.handlers.filter((h) => h !== handler)
    }
  }
}
