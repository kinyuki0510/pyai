# PyAI Physics Simulation

マウスカーソルを磁石に見立てて粒子が引き寄せられる物理シミュレーション Web アプリ。

## Tech Stack

- **Backend**: FastAPI + SQLAlchemy 2.0 + PostgreSQL
- **Frontend**: React 18 + TypeScript + Vite
- **Physics**: カスタム物理エンジン（クーロン力）
- **Real-time**: WebSocket (60 FPS)

## Quick Start

```bash
# 1. 依存関係インストール
poetry install

# 2. PostgreSQL 起動
docker-compose up -d postgres

# 3. 環境変数設定
cp .env.example .env

# 4. マイグレーション
poetry run alembic upgrade head

# 5. バックエンド起動
poetry run uvicorn backend.main:app --reload

# 6. フロントエンド (別ターミナル)
cd frontend && npm install && npm run dev
```

バックエンド API ドキュメント: http://localhost:8000/docs
フロントエンド: http://localhost:5173

## Testing

```bash
poetry run pytest
```
