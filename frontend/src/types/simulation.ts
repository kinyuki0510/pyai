import { Particle } from './particle'

export interface Simulation {
  id: string
  name: string
  width: number
  height: number
  is_running: boolean
  created_at: string
  updated_at: string
}

export interface SimulationDetail extends Simulation {
  particles: Particle[]
}

export interface SimulationCreate {
  name?: string
  width?: number
  height?: number
}

export interface WebSocketMessage {
  type: string
  timestamp?: number
  particles?: import('./particle').ParticleState[]
}
