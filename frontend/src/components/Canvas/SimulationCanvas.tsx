import { useRef, MouseEvent } from 'react'
import { ParticleState } from '../../types/particle'
import { useCanvas } from '../../hooks/useCanvas'

interface Props {
  width: number
  height: number
  particles: ParticleState[]
  onMouseMove?: (x: number, y: number) => void
  onClick?: (x: number, y: number) => void
}

export function SimulationCanvas({ width, height, particles, onMouseMove, onClick }: Props) {
  const canvasRef = useCanvas(particles)

  const handleMouseMove = (e: MouseEvent<HTMLCanvasElement>) => {
    const rect = e.currentTarget.getBoundingClientRect()
    onMouseMove?.(e.clientX - rect.left, e.clientY - rect.top)
  }

  const handleClick = (e: MouseEvent<HTMLCanvasElement>) => {
    const rect = e.currentTarget.getBoundingClientRect()
    onClick?.(e.clientX - rect.left, e.clientY - rect.top)
  }

  return (
    <canvas
      ref={canvasRef}
      width={width}
      height={height}
      onMouseMove={handleMouseMove}
      onClick={handleClick}
      style={{ cursor: 'crosshair', border: '1px solid #333', borderRadius: 8 }}
    />
  )
}
