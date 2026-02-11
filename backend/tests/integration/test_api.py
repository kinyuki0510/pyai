"""Integration tests for the REST API."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_create_simulation(client: AsyncClient):
    response = await client.post(
        "/api/v1/simulations",
        json={"name": "Test Sim", "width": 800, "height": 600},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Sim"
    assert data["is_running"] is False


@pytest.mark.asyncio
async def test_get_simulation(client: AsyncClient):
    create = await client.post(
        "/api/v1/simulations",
        json={"name": "Get Test"},
    )
    sim_id = create.json()["id"]
    response = await client.get(f"/api/v1/simulations/{sim_id}")
    assert response.status_code == 200
    assert response.json()["id"] == sim_id


@pytest.mark.asyncio
async def test_add_and_list_particles(client: AsyncClient):
    create = await client.post("/api/v1/simulations", json={"name": "Particle Test"})
    sim_id = create.json()["id"]

    await client.post(
        f"/api/v1/simulations/{sim_id}/particles",
        json={"position_x": 100, "position_y": 200, "charge": 1.0},
    )
    response = await client.get(f"/api/v1/simulations/{sim_id}/particles")
    assert response.status_code == 200
    assert len(response.json()) == 1


@pytest.mark.asyncio
async def test_delete_simulation(client: AsyncClient):
    create = await client.post("/api/v1/simulations", json={"name": "Delete Test"})
    sim_id = create.json()["id"]
    response = await client.delete(f"/api/v1/simulations/{sim_id}")
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_simulation_not_found(client: AsyncClient):
    response = await client.get("/api/v1/simulations/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
