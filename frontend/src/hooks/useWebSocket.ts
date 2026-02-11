import { useEffect, useRef, useState } from 'react'
import { ParticleState } from '../types/particle'
import { WebSocketService } from '../services/websocketService'

export function useWebSocket(simulationId: string | null) {
  const [particles, setParticles] = useState<ParticleState[]>([])
  const serviceRef = useRef<WebSocketService | null>(null)

  useEffect(() => {
    if (!simulationId) return

    const service = new WebSocketService()
    serviceRef.current = service
    service.connect(simulationId)

    const unsubscribe = service.onMessage((msg) => {
      if (msg.type === 'simulation_update' && msg.particles) {
        setParticles(msg.particles)
      }
    })

    return () => {
      unsubscribe()
      service.disconnect()
    }
  }, [simulationId])

  const sendCursor = (x: number, y: number, charge: number) => {
    serviceRef.current?.sendCursorPosition(x, y, charge)
  }

  return { particles, sendCursor }
}
