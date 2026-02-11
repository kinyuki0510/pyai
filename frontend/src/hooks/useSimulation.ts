import { useState, useCallback } from 'react'
import { Simulation, SimulationDetail } from '../types/simulation'
import { simulationService } from '../services/simulationService'

export function useSimulation() {
  const [simulation, setSimulation] = useState<SimulationDetail | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const createSimulation = useCallback(async (name: string) => {
    setLoading(true)
    setError(null)
    try {
      const sim = await simulationService.create({ name, width: 800, height: 600 })
      const detail = await simulationService.get(sim.id)
      setSimulation(detail)
    } catch (e) {
      console.error('Failed to create simulation:', e)
      setError(`Failed to create simulation: ${e instanceof Error ? e.message : String(e)}`)
    } finally {
      setLoading(false)
    }
  }, [])

  const loadSimulation = useCallback(async (id: string) => {
    setLoading(true)
    setError(null)
    try {
      const detail = await simulationService.get(id)
      setSimulation(detail)
    } catch (e) {
      setError('Failed to load simulation')
    } finally {
      setLoading(false)
    }
  }, [])

  const startSimulation = useCallback(async () => {
    if (!simulation) return
    try {
      const updated = await simulationService.start(simulation.id)
      setSimulation((prev) => prev ? { ...prev, ...updated } : null)
    } catch (e) {
      setError('Failed to start simulation')
    }
  }, [simulation])

  const stopSimulation = useCallback(async () => {
    if (!simulation) return
    try {
      const updated = await simulationService.stop(simulation.id)
      setSimulation((prev) => prev ? { ...prev, ...updated } : null)
    } catch (e) {
      setError('Failed to stop simulation')
    }
  }, [simulation])

  const addParticle = useCallback(
    async (x: number, y: number, charge: number) => {
      if (!simulation) return
      try {
        await simulationService.addParticle(simulation.id, {
          position_x: x,
          position_y: y,
          charge,
        })
        const updated = await simulationService.get(simulation.id)
        setSimulation(updated)
      } catch (e) {
        setError('Failed to add particle')
      }
    },
    [simulation],
  )

  return {
    simulation,
    loading,
    error,
    createSimulation,
    loadSimulation,
    startSimulation,
    stopSimulation,
    addParticle,
  }
}
