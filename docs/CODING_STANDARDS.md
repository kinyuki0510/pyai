# PyAI Physics Simulation - コーディング規約

このドキュメントは、PyAI プロジェクトにおけるコーディング規約を定義します。
これらの規約に従うことで、コードの一貫性、可読性、保守性が向上します。

## 目次

1. [Python コーディング規約](#python-コーディング規約)
2. [TypeScript/React コーディング規約](#typescriptreact-コーディング規約)
3. [Git コミット規約](#git-コミット規約)
4. [テスト規約](#テスト規約)
5. [ドキュメント規約](#ドキュメント規約)

---

## Python コーディング規約

### 基本原則

- **PEP 8** に準拠する
- **PEP 257** (Docstring規約) に準拠する
- **型ヒント** を必ず使用する（PEP 484）
- **明確さ** を優先し、トリッキーなコードは避ける

### 命名規則

```python
# クラス名: PascalCase
class ParticleSimulator:
    pass

# 関数名、変数名: snake_case
def calculate_net_force(particle_id: int) -> float:
    magnetic_force = 0.0
    return magnetic_force

# 定数: UPPER_SNAKE_CASE
MAX_PARTICLES = 50
DEFAULT_CHARGE = 1.0

# プライベートメンバー: _leading_underscore
class Particle:
    def __init__(self):
        self._internal_state = {}

    def _calculate_internal(self):
        pass

# 保護されたメンバー: __double_leading_underscore（名前マングリングが必要な場合のみ）
class BaseClass:
    def __init__(self):
        self.__private = "private"
```

### 型ヒント

すべての関数シグネチャには型ヒントを付けることを **必須** とします。

```python
from typing import List, Optional, Dict, Any, Union
from uuid import UUID

# 良い例
def get_particle_by_id(
    particle_id: UUID,
    include_deleted: bool = False,
) -> Optional[Particle]:
    """指定されたIDの粒子を取得します。"""
    pass

# 悪い例（型ヒントなし）
def get_particle_by_id(particle_id, include_deleted=False):
    pass

# 複雑な型の場合は型エイリアスを使用
ParticleDict = Dict[str, Union[int, float, str]]

def create_particle_from_dict(data: ParticleDict) -> Particle:
    pass

# ジェネリクス型の使用
from typing import TypeVar, Generic

T = TypeVar('T')

class Repository(Generic[T]):
    def get_by_id(self, id: UUID) -> Optional[T]:
        pass
```

### Docstring

Google スタイルの Docstring を使用します。

```python
def calculate_magnetic_force(
    particle1: Particle,
    particle2: Particle,
    k_constant: float = 8.99e9,
) -> Vector:
    """2つの粒子間の磁力を計算します。

    クーロンの法則に基づいて、2つの荷電粒子間の磁力を計算します。
    同符号の電荷は反発し、異符号の電荷は引き合います。

    Args:
        particle1: 1つ目の粒子。
        particle2: 2つ目の粒子。
        k_constant: クーロン定数（デフォルト: 8.99e9 N⋅m²/C²）。

    Returns:
        particle1 に作用する力ベクトル。

    Raises:
        ValueError: 粒子間の距離が0の場合。

    Examples:
        >>> p1 = Particle(position=Vector(0, 0), charge=1.0)
        >>> p2 = Particle(position=Vector(1, 0), charge=-1.0)
        >>> force = calculate_magnetic_force(p1, p2)
        >>> print(force.x)
        8990000000.0
    """
    distance = (particle2.position - particle1.position).magnitude()

    if distance == 0:
        raise ValueError("Particles cannot be at the same position")

    # 力の大きさを計算
    force_magnitude = k_constant * abs(particle1.charge * particle2.charge) / (distance ** 2)

    # 力の方向を計算
    direction = (particle2.position - particle1.position).normalize()

    # 同符号なら反発、異符号なら引力
    if particle1.charge * particle2.charge > 0:
        direction = -direction

    return direction * force_magnitude
```

**Docstring の必須要素:**
- すべてのパブリック関数、クラス、メソッドに Docstring を記述
- 簡潔な説明（1行）
- 詳細な説明（必要に応じて）
- `Args`: すべての引数の説明
- `Returns`: 戻り値の説明
- `Raises`: 発生する可能性のある例外
- `Examples`: 使用例（複雑な関数の場合）

### インポート順序

インポートは以下の順序で記述し、各グループは空行で区切ります。

```python
# 1. 標準ライブラリ
import os
import sys
from typing import List, Optional
from uuid import UUID

# 2. サードパーティライブラリ
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import Column, Integer

# 3. ローカルアプリケーション
from backend.core.physics.vector import Vector
from backend.models.domain.particle import Particle
from backend.db.repositories.base import BaseRepository
```

**インポートのルール:**
- `import` 文と `from ... import` 文を混在させない
- `from ... import *` は使用しない
- 相対インポートは避け、絶対インポートを使用

### コードフォーマット

#### 行の長さ
- **最大100文字** を推奨
- 長い行は適切に分割

```python
# 良い例
result = some_function_with_long_name(
    first_parameter=value1,
    second_parameter=value2,
    third_parameter=value3,
)

# 悪い例
result = some_function_with_long_name(first_parameter=value1, second_parameter=value2, third_parameter=value3)
```

#### インデント
- **4スペース** を使用（タブは使用しない）

#### 空行
- トップレベルの関数やクラスの間: 2行
- クラス内のメソッドの間: 1行
- 論理的なコードブロックの間: 1行

```python
# 良い例
class Particle:
    """粒子を表すクラス。"""

    def __init__(self, position: Vector, charge: float):
        """初期化メソッド。"""
        self.position = position
        self.charge = charge

    def update(self, dt: float) -> None:
        """粒子の状態を更新します。"""
        self.position += self.velocity * dt


class Simulation:
    """シミュレーションを管理するクラス。"""
    pass
```

### エラーハンドリング

```python
# 良い例: 具体的な例外をキャッチ
try:
    particle = await repository.get_by_id(particle_id)
except ParticleNotFoundError as e:
    logger.error(f"Particle not found: {particle_id}", exc_info=e)
    raise HTTPException(status_code=404, detail="Particle not found")
except DatabaseError as e:
    logger.error(f"Database error: {e}", exc_info=e)
    raise HTTPException(status_code=500, detail="Internal server error")

# 悪い例: すべての例外をキャッチ
try:
    particle = await repository.get_by_id(particle_id)
except Exception:
    pass  # 何も処理しない

# カスタム例外の定義
class SimulationError(Exception):
    """シミュレーション関連のエラーの基底クラス。"""
    pass

class ParticleNotFoundError(SimulationError):
    """粒子が見つからない場合のエラー。"""
    pass
```

### ロギング

```python
import structlog

logger = structlog.get_logger(__name__)

# 良い例: 構造化ロギング
logger.info(
    "simulation_started",
    simulation_id=str(simulation.id),
    particle_count=len(simulation.particles),
    user_id=str(user.id),
)

logger.error(
    "calculation_failed",
    particle_id=str(particle.id),
    error_type=type(error).__name__,
    exc_info=error,
)

# 悪い例: 単純な文字列
logger.info(f"Simulation {simulation.id} started with {len(simulation.particles)} particles")
```

### 非同期処理

```python
from typing import List
import asyncio

# 良い例: async/await の適切な使用
async def get_all_particles(simulation_id: UUID) -> List[Particle]:
    """すべての粒子を取得します。"""
    async with database.session() as session:
        result = await session.execute(
            select(ParticleModel).where(ParticleModel.simulation_id == simulation_id)
        )
        return result.scalars().all()

# 複数の非同期処理を並行実行
async def fetch_simulation_data(simulation_id: UUID) -> SimulationData:
    """シミュレーションデータを並行して取得します。"""
    particles, metadata, history = await asyncio.gather(
        get_particles(simulation_id),
        get_metadata(simulation_id),
        get_history(simulation_id),
    )
    return SimulationData(
        particles=particles,
        metadata=metadata,
        history=history,
    )
```

---

## TypeScript/React コーディング規約

### 基本原則

- **関数コンポーネント** と **Hooks** を使用
- **TypeScript の厳密モード** を有効化
- **明示的な型定義** を優先

### 命名規則

```typescript
// コンポーネント: PascalCase
const SimulationCanvas: React.FC<SimulationCanvasProps> = () => {
  return <canvas />;
};

// 関数、変数: camelCase
const calculateForce = (particle: Particle): Vector => {
  const netForce = { x: 0, y: 0 };
  return netForce;
};

// 定数: UPPER_SNAKE_CASE
const MAX_PARTICLES = 50;
const DEFAULT_CANVAS_WIDTH = 800;

// インターフェース、型: PascalCase
interface Particle {
  id: string;
  position: Vector;
  charge: number;
}

type SimulationStatus = 'idle' | 'running' | 'paused';

// カスタムフック: use で始まる camelCase
const useSimulation = (simulationId: string) => {
  const [state, setState] = useState<SimulationState>();
  return { state, setState };
};
```

### 型定義

```typescript
// 良い例: 明示的な型定義
interface ParticleProps {
  id: string;
  position: Vector;
  charge: number;
  onUpdate?: (particle: Particle) => void;
}

const Particle: React.FC<ParticleProps> = ({ id, position, charge, onUpdate }) => {
  // 実装
};

// ジェネリック型の使用
interface ApiResponse<T> {
  data: T;
  status: number;
  message: string;
}

const fetchSimulation = async (id: string): Promise<ApiResponse<Simulation>> => {
  // 実装
};

// 型ガード
function isParticle(obj: unknown): obj is Particle {
  return (
    typeof obj === 'object' &&
    obj !== null &&
    'id' in obj &&
    'position' in obj &&
    'charge' in obj
  );
}
```

### コンポーネント設計

```typescript
// 良い例: 小さく、再利用可能なコンポーネント
interface ParticleRendererProps {
  particles: Particle[];
  canvasRef: React.RefObject<HTMLCanvasElement>;
}

export const ParticleRenderer: React.FC<ParticleRendererProps> = ({
  particles,
  canvasRef,
}) => {
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // 描画ロジック
    particles.forEach((particle) => {
      drawParticle(ctx, particle);
    });
  }, [particles, canvasRef]);

  return null; // Canvas は親コンポーネントで管理
};

// カスタムフック
export const useWebSocket = (url: string) => {
  const [socket, setSocket] = useState<WebSocket | null>(null);
  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    const ws = new WebSocket(url);

    ws.onopen = () => setIsConnected(true);
    ws.onclose = () => setIsConnected(false);

    setSocket(ws);

    return () => {
      ws.close();
    };
  }, [url]);

  return { socket, isConnected };
};
```

---

## Git コミット規約

### コミットメッセージフォーマット

```
<type>(<scope>): <subject>

<body>

<footer>
```

#### Type (必須)
- `feat`: 新機能
- `fix`: バグ修正
- `docs`: ドキュメントのみの変更
- `style`: コードの意味に影響しない変更（フォーマット、セミコロンなど）
- `refactor`: バグ修正や機能追加ではないコード変更
- `perf`: パフォーマンス改善
- `test`: テストの追加や修正
- `chore`: ビルドプロセスや補助ツールの変更

#### 例

```
feat(physics): add magnetic force calculation

Implement Coulomb's law for calculating magnetic forces between charged particles.
The force follows inverse square law and handles both attraction and repulsion.

Closes #123
```

```
fix(api): handle null particle position in simulation update

Fixed a bug where particles with null positions caused the simulation to crash.
Now validates particle data before processing.

Fixes #456
```

---

## テスト規約

### テストファイル命名

```
backend/tests/
├── unit/
│   └── core/
│       └── physics/
│           ├── test_vector.py     # vector.py のテスト
│           └── test_forces.py     # forces.py のテスト
├── integration/
│   └── test_api.py
└── e2e/
    └── test_simulation_flow.py
```

### テスト関数命名

```python
def test_vector_addition_returns_correct_result():
    """ベクトル加算が正しい結果を返すことをテストします。"""
    v1 = Vector(1.0, 2.0)
    v2 = Vector(3.0, 4.0)
    result = v1 + v2
    assert result.x == 4.0
    assert result.y == 6.0

def test_particle_with_zero_charge_has_no_force():
    """電荷ゼロの粒子に力が働かないことをテストします。"""
    p1 = Particle(position=Vector(0, 0), charge=0.0)
    p2 = Particle(position=Vector(1, 0), charge=1.0)
    force = calculate_magnetic_force(p1, p2)
    assert force.magnitude() == 0.0
```

### テストカバレッジ

- **全体**: 80%以上
- **コアロジック** (physics, services): 95%以上
- **API エンドポイント**: 90%以上

---

## ドキュメント規約

### README.md

- プロジェクト概要
- クイックスタート
- インストール手順
- 使用方法
- ライセンス

### API ドキュメント

- FastAPI の自動生成ドキュメントを活用
- すべてのエンドポイントに説明を追加
- リクエスト/レスポンスの例を含める

### コードコメント

```python
# 良い例: 「なぜ」を説明
# NOTE: SQLAlchemy 2.0 では async session を使用する必要があります
async with database.session() as session:
    result = await session.execute(query)

# 悪い例: 「何を」するか説明（コードを読めば分かる）
# result に query の結果を代入
result = await session.execute(query)

# 複雑なアルゴリズムの場合は詳細なコメント
def calculate_optimal_particle_position(particles: List[Particle]) -> Vector:
    """粒子の最適な配置位置を計算します。

    バーンズ・ハットアルゴリズムを使用して、O(n log n) の時間複雑度で
    すべての粒子からの力の合計を最小化する位置を見つけます。
    """
    # 1. 四分木を構築
    quadtree = build_quadtree(particles)

    # 2. 各ノードの重心を計算
    calculate_center_of_mass(quadtree)

    # 3. 近似力を計算
    force = approximate_force(quadtree, theta=0.5)

    return optimal_position_from_force(force)
```

---

## ツール設定

### Ruff (リンター/フォーマッター)

`pyproject.toml` で設定済み:

```bash
# コードのフォーマット
poetry run ruff format .

# リントチェック
poetry run ruff check .

# 自動修正
poetry run ruff check --fix .
```

### MyPy (型チェック)

```bash
# 型チェック実行
poetry run mypy backend/
```

### Pytest (テスト)

```bash
# すべてのテスト実行
poetry run pytest

# カバレッジ付きで実行
poetry run pytest --cov

# 特定のテストのみ実行
poetry run pytest backend/tests/unit/core/physics/
```

---

## まとめ

これらの規約に従うことで:

✅ コードの一貫性が保たれる
✅ 可読性が向上する
✅ バグが減少する
✅ チーム開発が容易になる
✅ レビューが効率的になる

新しいコードを書く前に、このドキュメントを確認してください。
質問がある場合は、チームメンバーに相談してください。
