interface Props {
  isRunning: boolean
  onStart: () => void
  onStop: () => void
  onAddParticle: (charge: number) => void
}

export function SimulationControls({ isRunning, onStart, onStop, onAddParticle }: Props) {
  return (
    <div style={{ display: 'flex', gap: 8, padding: '8px 0', flexWrap: 'wrap' }}>
      <button onClick={isRunning ? onStop : onStart}>
        {isRunning ? '⏹ Stop' : '▶ Start'}
      </button>
      <button onClick={() => onAddParticle(1.0)}>➕ Positive</button>
      <button onClick={() => onAddParticle(-1.0)}>➕ Negative</button>
    </div>
  )
}
