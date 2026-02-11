export interface Particle {
  id: string
  simulation_id: string
  position_x: number
  position_y: number
  velocity_x: number
  velocity_y: number
  charge: number
  mass: number
  radius: number
  created_at: string
}

export interface ParticleCreate {
  position_x?: number
  position_y?: number
  velocity_x?: number
  velocity_y?: number
  charge?: number
  mass?: number
  radius?: number
}

/** Compact particle state received from WebSocket updates */
export interface ParticleState {
  id: string
  x: number
  y: number
  vx: number
  vy: number
  charge: number
  radius: number
}
