"""Main API router aggregating all v1 endpoints."""

from fastapi import APIRouter

from backend.api.v1.endpoints import health, particles, simulation

router = APIRouter()
router.include_router(health.router)
router.include_router(simulation.router)
router.include_router(particles.router)
