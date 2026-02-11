import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import App from '../App'

vi.mock('../services/simulationService', () => ({
  simulationService: {
    list: vi.fn().mockResolvedValue([]),
    create: vi.fn(),
    get: vi.fn(),
    start: vi.fn(),
    stop: vi.fn(),
    addParticle: vi.fn(),
    deleteParticle: vi.fn(),
  },
}))

describe('App', () => {
  it('renders the new simulation button when no simulation exists', () => {
    render(<App />)
    expect(screen.getByText('New Simulation')).toBeTruthy()
  })
})
