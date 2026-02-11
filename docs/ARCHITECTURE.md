# Architecture

## Overview

Layered architecture with clean separation between API, business logic, and data access.

```
┌─────────────────────────────────────────┐
│   API Layer (FastAPI Routes + WebSocket)│
├─────────────────────────────────────────┤
│   Business Logic (Services)             │
├─────────────────────────────────────────┤
│   Data Access (Repositories)            │
├─────────────────────────────────────────┤
│   Database (PostgreSQL)                 │
└─────────────────────────────────────────┘
```

## Design Patterns

- **Repository Pattern**: `SimulationRepository`, `ParticleRepository`
- **Service Layer**: `SimulationService`, `StateService`
- **Dependency Injection**: FastAPI `Depends()`
- **Observer Pattern**: WebSocket broadcast

## Data Flow

1. REST request → Router → Service → Repository → DB
2. WebSocket → `ConnectionManager` → `PhysicsEngine` → broadcast

## Database Schema

See `backend/db/migrations/versions/001_initial_schema.py`.
