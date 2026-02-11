import api from './api'
import { Simulation, SimulationCreate, SimulationDetail } from '../types/simulation'
import { Particle, ParticleCreate } from '../types/particle'

export const simulationService = {
  async list(): Promise<Simulation[]> {
    const { data } = await api.get<Simulation[]>('/simulations')
    return data
  },

  async get(id: string): Promise<SimulationDetail> {
    const { data } = await api.get<SimulationDetail>(`/simulations/${id}`)
    return data
  },

  async create(payload: SimulationCreate): Promise<Simulation> {
    const { data } = await api.post<Simulation>('/simulations', payload)
    return data
  },

  async delete(id: string): Promise<void> {
    await api.delete(`/simulations/${id}`)
  },

  async start(id: string): Promise<Simulation> {
    const { data } = await api.post<Simulation>(`/simulations/${id}/start`)
    return data
  },

  async stop(id: string): Promise<Simulation> {
    const { data } = await api.post<Simulation>(`/simulations/${id}/stop`)
    return data
  },

  async addParticle(simulationId: string, payload: ParticleCreate): Promise<Particle> {
    const { data } = await api.post<Particle>(
      `/simulations/${simulationId}/particles`,
      payload,
    )
    return data
  },

  async deleteParticle(simulationId: string, particleId: string): Promise<void> {
    await api.delete(`/simulations/${simulationId}/particles/${particleId}`)
  },
}
