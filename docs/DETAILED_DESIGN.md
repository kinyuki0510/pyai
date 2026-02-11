# 詳細設計書（Detailed Design Document）

## 1. プロジェクト構造

```
pyai/
├── pyproject.toml              # Poetry 依存関係定義
├── poetry.lock                 # 依存関係ロックファイル
├── docker-compose.yml          # PostgreSQL コンテナ定義
├── alembic.ini                 # Alembicマイグレーション設定
├── .env                        # 環境変数（gitignore対象）
├── .env.example                # 環境変数テンプレート
│
├── backend/                    # Python バックエンド
│   ├── main.py                 # FastAPI アプリケーション起動点
│   ├── config.py               # 設定管理 (Pydantic Settings)
│   ├── dependencies.py         # DI（依存性注入）設定
│   │
│   ├── api/                    # API層（リクエスト受付）
│   │   ├── router.py           # ルーター集約
│   │   ├── middleware/
│   │   │   └── error_handler.py # 例外→HTTPレスポンス変換
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── health.py    # GET /health
│   │       │   ├── simulation.py # /simulations CRUD + start/stop
│   │       │   └── particles.py  # /particles CRUD
│   │       └── websocket/
│   │           └── simulation_ws.py # WebSocket ハンドラ
│   │
│   ├── core/                   # ビジネスロジック層
│   │   ├── exceptions.py       # カスタム例外クラス
│   │   ├── physics/            # 物理エンジン
│   │   │   ├── vector.py       # 2Dベクトル演算
│   │   │   ├── particle.py     # 粒子クラス
│   │   │   ├── forces.py       # 力の計算（クーロン力等）
│   │   │   └── engine.py       # シミュレーションエンジン
│   │   └── services/           # ビジネスロジックサービス
│   │       ├── simulation_service.py # CRUD + 物理エンジン統合
│   │       └── state_service.py      # スナップショット管理
│   │
│   ├── models/                 # データモデル
│   │   ├── database/           # ORM モデル (SQLAlchemy)
│   │   │   ├── simulation.py   # SimulationModel
│   │   │   └── particle.py     # ParticleModel
│   │   ├── domain/             # ドメインモデル (純粋 Python)
│   │   │   ├── simulation.py   # SimulationDomain
│   │   │   └── particle.py     # ParticleDomain
│   │   └── schemas/            # API スキーマ (Pydantic)
│   │       ├── simulation.py   # Create/Update/Response
│   │       └── particle.py     # Create/Update/Response
│   │
│   ├── db/                     # データアクセス層
│   │   ├── base.py             # SQLAlchemy Base + Mixins
│   │   ├── session.py          # DB セッション管理
│   │   ├── repositories/       # リポジトリパターン
│   │   │   ├── base.py         # 汎用 CRUD リポジトリ
│   │   │   ├── simulation.py   # シミュレーション固有クエリ
│   │   │   └── particle.py     # 粒子固有クエリ
│   │   └── migrations/         # Alembic マイグレーション
│   │       ├── env.py          # 環境設定
│   │       ├── script.py.mako  # テンプレート
│   │       └── versions/
│   │           └── 001_initial_schema.py
│   │
│   └── tests/                  # テスト
│       ├── conftest.py         # 共有フィクスチャ
│       ├── unit/               # ユニットテスト
│       └── integration/        # 統合テスト
│
├── frontend/                   # React フロントエンド
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts          # Vite 設定（プロキシ含む）
│   ├── index.html
│   └── src/
│       ├── main.tsx            # エントリーポイント
│       ├── App.tsx             # メインコンポーネント
│       ├── types/              # TypeScript 型定義
│       ├── services/           # API・WebSocket クライアント
│       ├── hooks/              # React カスタムフック
│       └── components/         # UI コンポーネント
│
├── docs/                       # ドキュメント
└── infrastructure/             # デプロイ設定
    └── azure/docker/           # Dockerfiles
```

---

## 2. バックエンド詳細設計

### 2.1 起動フロー

```python
# backend/main.py の処理の流れ

1. create_app() が呼ばれる
   ├─ FastAPI インスタンス作成
   ├─ CORS ミドルウェア登録
   │   └─ フロントエンド (localhost:5173) からのリクエストを許可
   ├─ 例外ハンドラ登録
   │   └─ AppError → 適切な HTTP ステータスコードに変換
   ├─ REST API ルーター登録 (prefix="/api/v1")
   │   ├─ health.router  → GET /api/v1/health
   │   ├─ simulation.router → /api/v1/simulations/*
   │   └─ particles.router → /api/v1/simulations/{id}/particles/*
   └─ WebSocket ルーター登録
       └─ ws_router → WS /ws/simulations/{id}

2. uvicorn が app を起動
   └─ http://localhost:8000 でリクエスト待受開始

3. lifespan ハンドラ
   ├─ startup: （初期化処理なし、SQLAlchemy は遅延初期化）
   └─ shutdown: DB エンジンを dispose（接続プール解放）
```

### 2.2 設定管理 (config.py)

```python
class Settings(BaseSettings):
    # .env ファイルと環境変数から自動読み込み
    database_url: PostgresDsn    # DB接続URL
    debug: bool                  # デバッグモード
    max_particles: int           # 粒子上限 (default=50)
    simulation_fps: int          # FPS (default=60)
    cors_origins: List[str]      # 許可オリジン
    ...
```

**設定の優先順位**: 環境変数 > .env ファイル > デフォルト値

### 2.3 依存性注入 (dependencies.py)

```
リクエスト到着
    │
    ├─ get_db() が AsyncSession を生成
    │   └─ リクエスト完了後に自動 commit / rollback
    │
    ├─ get_simulation_service(session) が SimulationService を生成
    │   ├─ SimulationRepository(session) を内部で作成
    │   ├─ ParticleRepository(session) を内部で作成
    │   └─ 共有エンジンレジストリ (_engine_registry) を注入
    │
    └─ エンドポイント関数に SimulationService が渡される
```

**重要: エンジンレジストリはプロセス全体で共有するシングルトン**
```python
_engine_registry: dict[UUID, PhysicsEngine] = {}
# ↑ シミュレーションID → PhysicsEngine のマッピング
#   start_simulation 時に登録、stop_simulation 時に削除
#   WebSocket ハンドラからもアクセスされる
```

### 2.4 データベースセッション管理 (session.py)

```python
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session           # ← エンドポイントに session を渡す
            await session.commit()  # ← 正常完了時に commit
        except Exception:
            await session.rollback() # ← エラー時に rollback
            raise
```

**セッションのライフサイクル:**
```
リクエスト開始 → セッション生成 → エンドポイント実行 → commit → セッション解放
                                    ↓（エラー時）
                                 rollback → 例外を再送出
```

### 2.5 リポジトリ層

**BaseRepository[T] - 汎用 CRUD 操作**

```python
class BaseRepository(Generic[ModelT]):
    async def get(id: UUID) -> ModelT | None     # SELECT WHERE id = ?
    async def get_all() -> list[ModelT]           # SELECT ALL
    async def create(instance: ModelT) -> ModelT  # INSERT + flush + refresh
    async def update(instance: ModelT) -> ModelT  # UPDATE + flush + refresh
    async def delete(instance: ModelT) -> None    # DELETE + flush
```

**SimulationRepository - 追加メソッド**
```python
async def get_with_particles(id) -> SimulationModel | None
    # selectinload で particles を一括読み込み（N+1問題を回避）

async def get_all_with_particles() -> list[SimulationModel]
    # 全シミュレーションを particles 付きで取得
```

**ParticleRepository - 追加メソッド**
```python
async def get_by_simulation(simulation_id) -> list[ParticleModel]
    # 特定シミュレーションの粒子を全取得

async def delete_by_simulation(simulation_id) -> int
    # 特定シミュレーションの粒子を全削除
```

### 2.6 SimulationService 詳細

```
┌──────────────────────────────────────────────────────────┐
│ SimulationService                                        │
├──────────────────────────────────────────────────────────┤
│ 依存: SimulationRepository, ParticleRepository,          │
│       共有エンジンレジストリ                               │
├──────────────────────────────────────────────────────────┤
│ CRUD操作:                                                │
│   create_simulation(data) → SimulationModel              │
│   get_simulation(id) → SimulationModel                   │
│   get_simulation_with_particles(id) → SimulationModel    │
│   list_simulations() → list[SimulationModel]             │
│   update_simulation(id, data) → SimulationModel          │
│   delete_simulation(id) → None                           │
├──────────────────────────────────────────────────────────┤
│ ライフサイクル操作:                                       │
│   start_simulation(id) → SimulationModel                 │
│     1. DBからシミュレーション＋粒子を読み込み               │
│     2. PhysicsEngine を作成                               │
│     3. DB上の粒子を Particle に変換してエンジンに登録       │
│     4. エンジンレジストリに登録                            │
│     5. is_running = True に更新                           │
│                                                          │
│   stop_simulation(id) → SimulationModel                  │
│     1. エンジンから現在の粒子位置を取得                    │
│     2. DBの粒子レコードを更新（位置・速度を同期）          │
│     3. エンジンレジストリから削除                          │
│     4. is_running = False に更新                          │
├──────────────────────────────────────────────────────────┤
│ 粒子操作:                                                │
│   add_particle(sim_id, data) → ParticleModel             │
│     ※ MAX_PARTICLES (50) を超えるとエラー                 │
│     ※ エンジン稼働中ならエンジンにも即時追加               │
│                                                          │
│   update_particle(sim_id, particle_id, data)             │
│   delete_particle(sim_id, particle_id)                   │
│     ※ エンジン稼働中ならエンジンからも即時削除             │
└──────────────────────────────────────────────────────────┘
```

### 2.7 物理エンジン詳細

**Vector2D (vector.py)**

```python
@dataclass(frozen=True)  # イミュータブル（変更不可）
class Vector2D:
    x: float
    y: float

    # 演算子オーバーロード
    __add__: Vector2D + Vector2D → Vector2D  # 加算
    __sub__: Vector2D - Vector2D → Vector2D  # 減算
    __mul__: Vector2D * float → Vector2D     # スカラー倍
    __truediv__: Vector2D / float → Vector2D # スカラー除算
    __neg__: -Vector2D → Vector2D            # 反転

    # メソッド
    dot(other) → float      # 内積
    magnitude() → float     # 大きさ（ユークリッド距離）
    normalize() → Vector2D  # 単位ベクトル化
    distance_to(other) → float  # 2点間距離
```

**Particle (particle.py)**

```python
@dataclass
class Particle:
    id: UUID
    position: Vector2D    # 現在位置
    velocity: Vector2D    # 速度
    charge: float         # 電荷 (+1.0 or -1.0)
    mass: float           # 質量 (F=ma の m)
    radius: float         # 描画半径
    acceleration: Vector2D # 加速度（毎フレームリセット）

    apply_force(force):
        # a = a + F/m （力を加速度に蓄積）

    update(dt):
        # velocity = velocity + acceleration × dt
        # position = position + velocity × dt
        # acceleration = (0, 0)  ← リセット
```

**PhysicsEngine (engine.py) - メインループ**

```python
def step(dt: float):
    particles = self.particles

    for particle in particles:
        # 1. 粒子間のクーロン力
        for other in particles:
            if other.id != particle.id:
                force = calculate_coulomb_force(particle, other)
                particle.apply_force(force)

        # 2. カーソルからの磁力
        if cursor.active:
            cursor_force = calculate_cursor_force(particle, cursor)
            particle.apply_force(cursor_force)

        # 3. 境界反発力（画面外に出ないように）
        boundary_force = apply_boundary_force(particle, width, height)
        particle.apply_force(boundary_force)

    # 4. 位置更新 + 減衰
    for particle in particles:
        particle.update(dt)
        particle.velocity *= 0.98  # エネルギー減衰
```

### 2.8 WebSocket 詳細

```
クライアント接続
    │
    ├─ ConnectionManager.connect(sim_id, websocket)
    │   └─ WebSocket を accept し、接続リストに追加
    │
    ├─ 2つのループを並行実行 (asyncio.gather)
    │
    │  [receive_loop]              [step_loop]
    │  クライアントからの受信        物理演算＋ブロードキャスト
    │    │                            │
    │    ├─ JSON パース                ├─ 16.67ms 待機
    │    ├─ cursor_position?           ├─ engine.step(dt) 実行
    │    │  → engine.update_cursor()   ├─ 粒子データを JSON化
    │    └─ ループ                      ├─ 全クライアントに broadcast
    │                                  └─ ループ
    │
    └─ 切断時: ConnectionManager.disconnect(sim_id, websocket)
```

### 2.9 例外ハンドリング

```
例外クラス階層:
  AppError (基底)
    ├─ NotFoundError → 404 Not Found
    ├─ ValidationError → 422 Unprocessable Entity
    └─ SimulationError → 409 Conflict
        └─ MaxParticlesExceededError → 422 Unprocessable Entity

error_handler.py が AppError を捕捉し HTTP レスポンスに変換
```

---

## 3. フロントエンド詳細設計

### 3.1 コンポーネントツリー

```
<App>
  ├─ 初期状態: simulation === null
  │   └─ "New Simulation" ボタン表示
  │
  └─ シミュレーション存在時:
      ├─ <SimulationControls>
      │   ├─ Start/Stop ボタン
      │   ├─ Positive 粒子追加ボタン
      │   └─ Negative 粒子追加ボタン
      │
      └─ <SimulationCanvas>
          ├─ width={800} height={600}
          ├─ particles → Canvas 2D で描画
          ├─ onMouseMove → WebSocket でカーソル位置送信
          └─ onClick → 粒子追加 (停止時のみ)
```

### 3.2 カスタムフック

**useSimulation()**
```
状態管理フック
  state:
    simulation: SimulationDetail | null  (現在のシミュレーション)
    loading: boolean                     (通信中フラグ)
    error: string | null                 (エラーメッセージ)

  actions:
    createSimulation(name)   → POST /simulations → GET /simulations/{id}
    loadSimulation(id)       → GET /simulations/{id}
    startSimulation()        → POST /simulations/{id}/start
    stopSimulation()         → POST /simulations/{id}/stop
    addParticle(x, y, charge) → POST /simulations/{id}/particles
```

**useWebSocket(simulationId)**
```
WebSocket 接続管理フック
  引数: simulationId (null なら接続しない)

  state:
    particles: ParticleState[]  (リアルタイム粒子位置)

  actions:
    sendCursor(x, y, charge)   → WebSocket で送信

  ライフサイクル:
    simulationId 変更 → 新しい接続を確立
    コンポーネント破棄 → 自動切断
```

**useCanvas(particles)**
```
Canvas 描画フック
  引数: particles (描画する粒子のリスト)
  戻り値: canvasRef (React ref を canvas 要素に割り当て)

  描画処理 (particles が変更されるたびに実行):
    1. キャンバスクリア
    2. 背景描画 (#0a0a1a ダークカラー)
    3. 各粒子を描画:
       ├─ RadialGradient でグラデーション作成
       ├─ charge > 0: 赤系 (#ff6b6b → #c0392b)
       └─ charge < 0: 青系 (#74b9ff → #2980b9)
```

### 3.3 データフロー（状態遷移）

```
[初期状態]
  simulation = null
    │
    │ ユーザーが "New Simulation" クリック
    │ → createSimulation("My Simulation")
    ▼
[シミュレーション作成済み・停止中]
  simulation = { id, name, is_running: false, particles: [] }
  displayParticles = simulation.particles から変換
    │
    │ キャンバスクリック → addParticle(x, y, charge)
    │ ボタンクリック → addParticle(random_x, random_y, charge)
    ▼
[粒子追加済み・停止中]
  simulation.particles = [p1, p2, ...]
    │
    │ "Start" クリック → startSimulation()
    ▼
[シミュレーション実行中]
  simulation.is_running = true
  WebSocket 接続確立 (useWebSocket)
  displayParticles = WebSocket から受信した粒子データ
  ← マウス移動で sendCursor() →
    │
    │ "Stop" クリック → stopSimulation()
    ▼
[シミュレーション停止]
  simulation.is_running = false
  WebSocket 切断
  粒子の最終位置がDBに保存済み
```

### 3.4 Vite プロキシ設定

```typescript
// vite.config.ts
server: {
  port: 5173,
  proxy: {
    '/api': 'http://localhost:8000',    // REST API
    '/ws': {                             // WebSocket
      target: 'ws://localhost:8000',
      ws: true,
    },
  },
}
```

**プロキシの流れ:**
```
ブラウザ → localhost:5173/api/v1/simulations
  ↓ (Vite が /api パスを検知)
  ↓ プロキシ転送
localhost:8000/api/v1/simulations ← FastAPI が処理
```

---

## 4. テスト設計

### 4.1 テストピラミッド

```
       /\
      /E2E\        10% - フルフロー
     /──────\
    /Integration\   20% - API + DB
   /──────────\
  /    Unit    \  70% - 物理エンジン + ロジック
/────────────────\
```

### 4.2 テスト構成

**ユニットテスト (DB不要・高速)**
```
test_vector.py     - Vector2D 全演算
test_particle.py   - 力の適用・位置更新
test_forces.py     - クーロン力（引力/斥力/距離減衰）
test_engine.py     - エンジンの粒子管理・ステップ実行
```

**統合テスト (インメモリSQLite使用)**
```
test_api.py        - 全 REST エンドポイント
  - ヘルスチェック
  - シミュレーション CRUD
  - 粒子の追加・一覧
  - 404 エラー
```

**テスト用データベース:**
```python
# conftest.py
# 本番: PostgreSQL (asyncpg)
# テスト: SQLite (aiosqlite) ← インメモリで高速
```
