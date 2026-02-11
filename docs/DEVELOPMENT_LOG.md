# 開発ログ（Development Log）

## サマリー

| 項目 | 内容 |
|------|------|
| **開発期間** | 2026-02-08 ～ 2026-02-09 |
| **フェーズ数** | 14フェーズ（全完了） |
| **バックエンドファイル数** | 約35ファイル |
| **フロントエンドファイル数** | 約15ファイル |
| **主要バグ修正** | 2件 |
| **技術的判断** | 5件 |

---

## 1. インストールしたパッケージ一覧

### 1.1 バックエンド（Python）

**本番依存 (dependencies)**

| パッケージ | バージョン | 用途 |
|-----------|-----------|------|
| `fastapi` | ^0.109.0 | Web フレームワーク（REST API + WebSocket） |
| `uvicorn[standard]` | ^0.27.0 | ASGI サーバー（FastAPI を実行） |
| `sqlalchemy` | ^2.0.25 | ORM（非同期対応、データベース操作） |
| `alembic` | ^1.13.0 | データベースマイグレーション管理 |
| `asyncpg` | ^0.29.0 | PostgreSQL 非同期ドライバ |
| `pydantic` | ^2.5.3 | データバリデーション・シリアライゼーション |
| `pydantic-settings` | ^2.1.0 | 環境変数から設定を読み込み |
| `python-dotenv` | ^1.0.0 | .env ファイル読み込み |
| `structlog` | ^24.1.0 | 構造化ログ出力 |
| `python-multipart` | ^0.0.6 | ファイルアップロード対応（FastAPI依存） |
| `websockets` | ^12.0 | WebSocket プロトコル実装 |

**開発依存 (dev dependencies)**

| パッケージ | バージョン | 用途 |
|-----------|-----------|------|
| `pytest` | ^7.4.4 | テストフレームワーク |
| `pytest-asyncio` | ^0.23.3 | 非同期テスト対応 |
| `pytest-cov` | ^4.1.0 | テストカバレッジ計測 |
| `httpx` | ^0.26.0 | 非同期 HTTP テストクライアント |
| `faker` | ^22.2.0 | テストデータ自動生成 |
| `factory-boy` | ^3.3.0 | テスト用ファクトリパターン |
| `ruff` | ^0.1.14 | Pythonリンター/フォーマッター |
| `mypy` | ^1.8.0 | 静的型チェック |
| `pytest-mock` | ^3.12.0 | テスト用モックライブラリ |

### 1.2 フロントエンド（Node.js）

**本番依存**

| パッケージ | バージョン | 用途 |
|-----------|-----------|------|
| `react` | ^18.2.0 | UI フレームワーク |
| `react-dom` | ^18.2.0 | React DOM レンダリング |
| `axios` | ^1.6.5 | HTTP クライアント（API呼び出し） |

**開発依存**

| パッケージ | バージョン | 用途 |
|-----------|-----------|------|
| `typescript` | ^5.3.3 | 型安全な JavaScript |
| `vite` | ^5.0.12 | 開発サーバー＋ビルドツール |
| `@vitejs/plugin-react` | ^4.2.1 | Vite用Reactプラグイン |
| `vitest` | ^1.2.1 | テストフレームワーク |
| `@testing-library/react` | ^14.1.2 | React コンポーネントテスト |
| `@testing-library/jest-dom` | ^6.2.0 | DOM アサーション拡張 |
| `eslint` | ^8.56.0 | JavaScriptリンター |
| `@typescript-eslint/*` | ^6.19.1 | TypeScript用ESLintプラグイン |

### 1.3 インフラ・ツール

| ツール | 用途 | インストール方法 |
|--------|------|-----------------|
| `Docker` | PostgreSQL コンテナ実行 | 事前インストール済み |
| `PostgreSQL 15` | データベース | `docker compose up -d postgres` |
| `pip` | Python パッケージマネージャ | `curl get-pip.py \| python3` |
| `Poetry 2.3.2` | Python依存関係管理 | `python3 -m pip install --user poetry` |
| `Node.js 22.22.0` | フロントエンド実行環境 | 事前インストール済み |
| `npm 10.9.4` | Node.js パッケージマネージャ | 事前インストール済み |

---

## 2. Try & Error 記録

### 2.1 【解決済み】Poetry コマンドが見つからない

**発生タイミング**: フェーズ2（Alembic初期化時）

**症状**:
```bash
$ poetry run alembic init backend/db/migrations
/bin/bash: poetry: command not found
```

**原因**: WSL2環境にPoetryもpipもインストールされていなかった。

**試行と解決**:
```
❌ 試行1: poetry コマンドを直接実行 → command not found
❌ 試行2: $HOME/.local/bin/poetry → No such file or directory
✅ 解決: pip をブートストラップ → Poetry を pip でインストール → python3 -m poetry で実行
```

```bash
# 解決手順
curl -sS https://bootstrap.pypa.io/get-pip.py | python3 - --user
python3 -m pip install --user poetry
python3 -m poetry install  # ← python3 -m 経由で実行
```

**教訓**: Poetryは `python3 -m poetry` でも実行可能。PATH設定が不完全な環境では `python3 -m` を使うのが確実。

---

### 2.2 【解決済み】.env ファイルの CORS_ORIGINS パースエラー

**発生タイミング**: Alembic マイグレーション実行時

**症状**:
```
pydantic_settings.exceptions.SettingsError:
  error parsing value for field "cors_origins" from source "DotEnvSettingsSource"
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
```

**原因**: `pydantic-settings` v2 はリスト型のフィールドを .env から読み込む際、**JSON配列形式** を期待する。カンマ区切り文字列は直接パースできない。

**修正前 (.env)**:
```env
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
ALLOWED_HOSTS=localhost,127.0.0.1
```

**修正後 (.env)**:
```env
CORS_ORIGINS='["http://localhost:5173","http://localhost:3000"]'
ALLOWED_HOSTS='["localhost","127.0.0.1"]'
```

**補足**: `config.py` には `parse_string_list` バリデーターが定義されているが、`pydantic-settings` が先にJSON解析を試みるため、.env 側をJSON形式にする必要があった。

**教訓**: Pydantic Settings v2 で List 型を .env から読む場合は JSON 配列形式で記述する。

---

### 2.3 【解決済み】シミュレーション作成後に 404 NotFound

**発生タイミング**: フロントエンドからの動作テスト時

**症状**:
```
AxiosError: Request failed with status code 404
  at async Object.get (simulationService.ts:12:22)
```

- `POST /api/v1/simulations` → **201 成功**（作成できている）
- `GET /api/v1/simulations/{id}` → **404 Not Found**（直後に取得できない）

**原因**: `get_db()` で `session.commit()` を呼んでいなかった。

```python
# 修正前: flush するが commit しない
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session  # ← commit がないのでDBに保存されない

# リポジトリ内で flush() はしているが、commit() は呼ばれない
# → 次のリクエスト（別セッション）からは見えない
```

**修正後 (session.py)**:
```python
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()   # ← 正常完了時に commit
        except Exception:
            await session.rollback()  # ← エラー時に rollback
            raise
```

**デバッグ過程**:
```
1. ブラウザで "Failed to create simulation" エラーを確認
2. curl で直接 POST → 成功（201）
3. 直後に curl で GET → 404 ← ここで DB commit 問題を特定
4. session.py を修正
5. curl で POST → GET → 成功（200）
6. ブラウザでも動作確認 → 成功
```

**教訓**: SQLAlchemy の `flush()` はSQLを発行するがトランザクション内。`commit()` しないと他のセッションからは見えない。FastAPIのDI依存関数で commit/rollback を管理するのが定番パターン。

---

### 2.4 【設計判断】エンジンレジストリのシングルトン化

**課題**: `SimulationService` はリクエストごとに新規作成されるため、物理エンジンのインスタンスがリクエスト間で共有されない。

**初期設計**:
```python
class SimulationService:
    def __init__(self):
        self._engines = {}  # ← リクエストごとに空のdictが作られる
```

**問題**: `start_simulation` でエンジンを登録しても、次のリクエストでは消えている。WebSocketハンドラからもアクセスできない。

**解決**: モジュールレベルのシングルトンを `dependencies.py` で管理し、コンストラクタ引数で注入。

```python
# dependencies.py
_engine_registry: dict[UUID, PhysicsEngine] = {}  # プロセス全体で共有

async def get_simulation_service(session):
    return SimulationService(sim_repo, part_repo, _engine_registry)
```

---

### 2.5 【設計判断】Alembic 手動セットアップ

**課題**: `alembic init` コマンドが実行できない（Poetryが未インストールの段階）。

**解決**: Alembic が生成するファイルを手動で作成。

| 手動作成したファイル | 内容 |
|---------------------|------|
| `alembic.ini` | DB接続URL、ログ設定 |
| `env.py` | 非同期エンジン対応のマイグレーション環境 |
| `script.py.mako` | マイグレーションファイルテンプレート |
| `001_initial_schema.py` | 初期テーブル作成（simulations + particles） |

---

## 3. 実装フェーズ詳細

| フェーズ | 内容 | ファイル数 | 主な技術的ポイント |
|---------|------|-----------|-------------------|
| 1 | プロジェクト基盤 | 6 | Poetry, Docker Compose, Pydantic Settings |
| 2 | データベース層 | 10 | SQLAlchemy 2.0 async, Repository パターン, Alembic |
| 3 | 物理エンジン | 4 | Vector2D (frozen dataclass), クーロン力, Euler積分 |
| 4 | ドメインモデル・スキーマ | 5 | Pydantic v2 schemas, カスタム例外 |
| 5 | サービス層 | 2 | SimulationService (CRUD + Engine管理), StateService |
| 6 | REST API | 7 | FastAPI Router, DI, CORS, Error Handler |
| 7 | WebSocket | 1 | asyncio.gather, ConnectionManager, 60FPS |
| 8 | バックエンドテスト | 5 | pytest-asyncio, インメモリ SQLite |
| 9 | フロントエンド基盤 | 8 | Vite, TypeScript, axios, WebSocket client |
| 10-11 | React + Canvas | 6 | useCanvas, Canvas 2D, RadialGradient |
| 12-14 | テスト・ドキュメント・Azure | 6 | Vitest, Dockerfile, nginx |

---

## 4. 環境情報

| 項目 | 値 |
|------|------|
| OS | WSL2 (Linux 6.6.87.2-microsoft-standard-WSL2) |
| Python | 3.10.12 |
| Node.js | 22.22.0 |
| npm | 10.9.4 |
| Poetry | 2.3.2 |
| Docker | 28.0.4 |
| Docker Compose | 2.15.1 |
| PostgreSQL | 15 (Docker) |

---

## 5. 起動手順（確定版）

```bash
# 1. pip をインストール（初回のみ）
curl -sS https://bootstrap.pypa.io/get-pip.py | python3 - --user

# 2. Poetry をインストール（初回のみ）
python3 -m pip install --user poetry

# 3. Python 依存関係をインストール
python3 -m poetry install

# 4. PostgreSQL を Docker で起動
docker compose up -d postgres

# 5. .env を作成（初回のみ）
cp .env.example .env
# → CORS_ORIGINS と ALLOWED_HOSTS を JSON配列形式に修正すること！

# 6. DB マイグレーション実行
python3 -m poetry run alembic upgrade head

# 7. バックエンド起動
python3 -m poetry run uvicorn backend.main:app --reload &

# 8. フロントエンド依存関係インストール（初回のみ）
cd frontend && npm install

# 9. フロントエンド起動
npm run dev &

# → ブラウザで http://localhost:5173 にアクセス
# → API ドキュメント: http://localhost:8000/docs
```

### .env 修正箇所（重要）

```env
# ❌ この書き方だとパースエラーになる
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# ✅ JSON配列形式にする
CORS_ORIGINS='["http://localhost:5173","http://localhost:3000"]'
ALLOWED_HOSTS='["localhost","127.0.0.1"]'
```

---

## 6. 今後の改善候補

| 優先度 | 項目 | 説明 |
|--------|------|------|
| 高 | .env.example の修正 | JSON配列形式に統一 |
| 高 | テストカバレッジ向上 | 現在のユニットテストに加え、サービス層のモックテスト追加 |
| 中 | フロントエンドのUI改善 | CSS フレームワーク導入、レスポンシブ対応 |
| 中 | 複数シミュレーション管理 | 一覧画面の追加、シミュレーション切替 |
| 低 | パフォーマンス最適化 | 粒子数100以上での最適化（空間分割など） |
| 低 | Azure デプロイ | Container Apps + Static Web Apps |
