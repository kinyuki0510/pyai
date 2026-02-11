import { useRef, useEffect } from 'react'
import { ParticleState } from '../types/particle'

export function useCanvas(particles: ParticleState[]) {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    ctx.clearRect(0, 0, canvas.width, canvas.height)

    // Draw background
    ctx.fillStyle = '#0a0a1a'
    ctx.fillRect(0, 0, canvas.width, canvas.height)

    // Draw particles
    for (const p of particles) {
      const gradient = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.radius)
      if (p.charge > 0) {
        gradient.addColorStop(0, '#ff6b6b')
        gradient.addColorStop(1, '#c0392b')
      } else {
        gradient.addColorStop(0, '#74b9ff')
        gradient.addColorStop(1, '#2980b9')
      }
      ctx.beginPath()
      ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2)
      ctx.fillStyle = gradient
      ctx.fill()
      ctx.strokeStyle = p.charge > 0 ? '#ff4757' : '#0984e3'
      ctx.lineWidth = 1.5
      ctx.stroke()
    }
  }, [particles])

  return canvasRef
}
