"""WebSocket handler for real-time simulation updates.

Manages client connections and broadcasts particle states at ~60 FPS.
Accepts cursor position messages from clients.
"""

import asyncio
import json
import time
import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.config import settings
from backend.core.physics.engine import PhysicsEngine
from backend.core.physics.vector import Vector2D

ws_router = APIRouter()


class ConnectionManager:
    """Manages active WebSocket connections for simulations."""

    def __init__(self) -> None:
        """Initialize the connection manager."""
        self._connections: dict[uuid.UUID, list[WebSocket]] = {}

    async def connect(self, simulation_id: uuid.UUID, websocket: WebSocket) -> None:
        """Accept and register a new WebSocket connection.

        Args:
            simulation_id: The simulation this client is watching.
            websocket: The WebSocket connection.
        """
        await websocket.accept()
        if simulation_id not in self._connections:
            self._connections[simulation_id] = []
        self._connections[simulation_id].append(websocket)

    def disconnect(self, simulation_id: uuid.UUID, websocket: WebSocket) -> None:
        """Remove a WebSocket connection.

        Args:
            simulation_id: The simulation this client was watching.
            websocket: The WebSocket connection to remove.
        """
        connections = self._connections.get(simulation_id, [])
        if websocket in connections:
            connections.remove(websocket)

    async def broadcast(self, simulation_id: uuid.UUID, message: dict) -> None:
        """Broadcast a message to all clients watching a simulation.

        Args:
            simulation_id: The target simulation.
            message: The message payload to send.
        """
        connections = list(self._connections.get(simulation_id, []))
        disconnected = []
        for ws in connections:
            try:
                await ws.send_json(message)
            except Exception:
                disconnected.append(ws)
        for ws in disconnected:
            self.disconnect(simulation_id, ws)


manager = ConnectionManager()


@ws_router.websocket("/ws/simulations/{simulation_id}")
async def simulation_websocket(
    websocket: WebSocket,
    simulation_id: uuid.UUID,
) -> None:
    """WebSocket endpoint for real-time simulation updates.

    Sends particle positions at ~60 FPS while the simulation is running.
    Accepts cursor position messages from clients.

    Message format (server → client):
        {"type": "simulation_update", "timestamp": ..., "particles": [...]}

    Message format (client → server):
        {"type": "cursor_position", "x": ..., "y": ..., "charge": ...}
    """
    from backend.dependencies import get_engine_registry

    engine_registry = get_engine_registry()
    await manager.connect(simulation_id, websocket)
    try:
        await _handle_session(websocket, simulation_id, engine_registry)
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(simulation_id, websocket)


async def _handle_session(
    websocket: WebSocket,
    simulation_id: uuid.UUID,
    engine_registry: dict[uuid.UUID, PhysicsEngine],
) -> None:
    """Run the receive and step loops concurrently.

    Args:
        websocket: The client WebSocket.
        simulation_id: The simulation being watched.
        engine_registry: The shared engine registry.
    """
    tick_interval = settings.simulation_tick_interval

    async def receive_loop() -> None:
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=tick_interval)
                message = json.loads(data)
                if message.get("type") == "cursor_position":
                    engine = engine_registry.get(simulation_id)
                    if engine is not None:
                        engine.update_cursor(
                            position=Vector2D(
                                float(message.get("x", 0)),
                                float(message.get("y", 0)),
                            ),
                            charge=float(message.get("charge", -1.0)),
                            active=True,
                        )
            except asyncio.TimeoutError:
                pass
            except Exception:
                return

    async def step_loop() -> None:
        while True:
            await asyncio.sleep(tick_interval)
            engine = engine_registry.get(simulation_id)
            if engine is None:
                continue
            engine.step(tick_interval)
            particles_data = [
                {
                    "id": str(p.id),
                    "x": round(p.position.x, 2),
                    "y": round(p.position.y, 2),
                    "vx": round(p.velocity.x, 2),
                    "vy": round(p.velocity.y, 2),
                    "charge": p.charge,
                    "radius": p.radius,
                }
                for p in engine.particles
            ]
            await manager.broadcast(
                simulation_id,
                {
                    "type": "simulation_update",
                    "timestamp": int(time.time() * 1000),
                    "particles": particles_data,
                },
            )

    await asyncio.gather(receive_loop(), step_loop())
