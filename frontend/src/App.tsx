import { useState, useEffect } from 'react'
import { SimulationCanvas } from './components/Canvas/SimulationCanvas'
import { SimulationControls } from './components/Controls/SimulationControls'
import { useSimulation } from './hooks/useSimulation'
import { useWebSocket } from './hooks/useWebSocket'
import { ParticleState } from './types/particle'

export default function App() {
  const { simulation, loading, error, createSimulation, startSimulation, stopSimulation, addParticle } =
    useSimulation()
  const { particles: wsParticles, sendCursor } = useWebSocket(
    simulation?.is_running ? simulation.id : null,
  )

  const [displayParticles, setDisplayParticles] = useState<ParticleState[]>([])

  // Use WebSocket particles when running, fall back to REST particles
  useEffect(() => {
    if (simulation?.is_running && wsParticles.length > 0) {
      setDisplayParticles(wsParticles)
    } else if (simulation) {
      setDisplayParticles(
        simulation.particles.map((p) => ({
          id: p.id,
          x: p.position_x,
          y: p.position_y,
          vx: p.velocity_x,
          vy: p.velocity_y,
          charge: p.charge,
          radius: p.radius,
        })),
      )
    }
  }, [simulation, wsParticles])

  const handleMouseMove = (x: number, y: number) => {
    sendCursor(x, y, -1.0)
  }

  const handleCanvasClick = (x: number, y: number) => {
    if (simulation && !simulation.is_running) {
      addParticle(x, y, Math.random() > 0.5 ? 1.0 : -1.0)
    }
  }

  if (!simulation) {
    return (
      <div style={{ padding: 24 }}>
        <h1>Physics Simulation</h1>
        <button onClick={() => createSimulation('My Simulation')} disabled={loading}>
          {loading ? 'Creating...' : 'New Simulation'}
        </button>
        {error && <p style={{ color: 'red' }}>{error}</p>}
      </div>
    )
  }

  return (
    <div style={{ padding: 24 }}>
      <h1>{simulation.name}</h1>
      <p style={{ color: '#888', fontSize: 12 }}>
        {simulation.is_running ? '🟢 Running' : '⚫ Stopped'} · {displayParticles.length} particles
        {!simulation.is_running && ' · Click canvas to add particles'}
      </p>
      <SimulationControls
        isRunning={simulation.is_running}
        onStart={startSimulation}
        onStop={stopSimulation}
        onAddParticle={(charge) => {
          addParticle(
            Math.random() * simulation.width,
            Math.random() * simulation.height,
            charge,
          )
        }}
      />
      <SimulationCanvas
        width={simulation.width}
        height={simulation.height}
        particles={displayParticles}
        onMouseMove={handleMouseMove}
        onClick={handleCanvasClick}
      />
      {error && <p style={{ color: 'red' }}>{error}</p>}
    </div>
  )
}
