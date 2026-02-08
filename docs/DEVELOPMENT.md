# PyAI Physics Simulation - 開発環境セットアップガイド

このドキュメントでは、ローカル開発環境のセットアップ方法を説明します。

## 目次

1. [必要な環境](#必要な環境)
2. [初回セットアップ](#初回セットアップ)
3. [開発サーバーの起動](#開発サーバーの起動)
4. [テストの実行](#テストの実行)
5. [よくある問題と解決方法](#よくある問題と解決方法)

---

## 必要な環境

開発を開始する前に、以下のツールがインストールされていることを確認してください。

### 必須

- **Python 3.10+** (3.10.12 推奨)
- **Poetry** (Python 依存関係管理)
- **Docker & Docker Compose** (PostgreSQL コンテナ用)
- **Node.js 18+** (フロントエンド開発用)
- **npm または yarn** (Node.js パッケージマネージャー)
- **Git**

### 推奨

- **VSCode** (推奨 IDE)
  - 拡張機能: Python, Pylance, Ruff, ESLint, Prettier
- **pgAdmin 4** (データベース管理ツール - Docker Compose に含まれています)

---

## 初回セットアップ

### 1. リポジトリのクローン

```bash
git clone <repository-url>
cd pyai
```

### 2. Poetry のインストール

Poetry がインストールされていない場合:

```bash
# Linux, macOS, Windows (WSL)
curl -sSL https://install.python-poetry.org | python3 -

# または pip 経由
pip install poetry
```

Poetry のバージョン確認:

```bash
poetry --version
```

### 3. Python 依存関係のインストール

```bash
# プロジェクトルートで実行
poetry install
```

これにより、仮想環境が自動的に作成され、すべての依存関係がインストールされます。

### 4. 環境変数の設定

`.env.example` をコピーして `.env` ファイルを作成します:

```bash
cp .env.example .env
```

必要に応じて `.env` ファイルを編集します（デフォルト値で問題なく動作します）。

### 5. PostgreSQL コンテナの起動

```bash
docker-compose up -d postgres
```

PostgreSQL が起動するまで数秒待ちます:

```bash
# ヘルスチェックの確認
docker-compose ps
```

`postgres` サービスが `healthy` 状態になっていることを確認してください。

### 6. データベースマイグレーションの実行

```bash
# Alembic の初期化（初回のみ）
poetry run alembic init backend/db/migrations

# マイグレーションの実行
poetry run alembic upgrade head
```

### 7. フロントエンド依存関係のインストール

```bash
cd frontend
npm install
# または
yarn install
```

---

## 開発サーバーの起動

### バックエンド（FastAPI）

**ターミナル 1:**

```bash
# プロジェクトルートで実行
poetry run uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

- API サーバー: http://localhost:8000
- API ドキュメント (Swagger): http://localhost:8000/docs
- 代替ドキュメント (ReDoc): http://localhost:8000/redoc

### フロントエンド（React + Vite）

**ターミナル 2:**

```bash
cd frontend
npm run dev
# または
yarn dev
```

- フロントエンド: http://localhost:5173

### データベース管理（pgAdmin）

```bash
# pgAdmin コンテナの起動
docker-compose up -d pgadmin
```

- pgAdmin: http://localhost:5050
  - Email: `admin@pyai.local`
  - Password: `admin`

**pgAdmin で PostgreSQL に接続:**

1. pgAdmin にログイン
2. 「Add New Server」をクリック
3. 設定:
   - **Name**: PyAI Local
   - **Host**: `postgres` (コンテナ名)
   - **Port**: `5432`
   - **Username**: `pyai_user`
   - **Password**: `pyai_password`
   - **Database**: `pyai_db`

---

## テストの実行

### バックエンドテスト

```bash
# すべてのテストを実行
poetry run pytest

# カバレッジ付きで実行
poetry run pytest --cov

# 特定のテストのみ実行
poetry run pytest backend/tests/unit/core/physics/

# 詳細な出力
poetry run pytest -v

# 失敗したテストのみ再実行
poetry run pytest --lf
```

### フロントエンドテスト

```bash
cd frontend

# すべてのテストを実行
npm test
# または
yarn test

# カバレッジ付きで実行
npm run test:coverage
```

### リント・フォーマットチェック

```bash
# Python (Ruff)
poetry run ruff check .
poetry run ruff format --check .

# 自動修正
poetry run ruff check --fix .
poetry run ruff format .

# 型チェック (MyPy)
poetry run mypy backend/

# TypeScript (ESLint + Prettier)
cd frontend
npm run lint
npm run format:check

# 自動修正
npm run lint:fix
npm run format
```

---

## よくある問題と解決方法

### 1. Poetry の仮想環境が見つからない

**問題:**
```
poetry: command not found
```

**解決方法:**
```bash
# Poetry のパスを追加
export PATH="$HOME/.local/bin:$PATH"

# または Poetry を再インストール
curl -sSL https://install.python-poetry.org | python3 -
```

### 2. PostgreSQL に接続できない

**問題:**
```
asyncpg.exceptions.InvalidCatalogNameError: database "pyai_db" does not exist
```

**解決方法:**
```bash
# Docker コンテナを再起動
docker-compose down
docker-compose up -d postgres

# ログを確認
docker-compose logs postgres
```

### 3. ポートが既に使用されている

**問題:**
```
ERROR: Address already in use
```

**解決方法:**
```bash
# ポート 8000 を使用しているプロセスを確認
lsof -i :8000

# プロセスを終了
kill -9 <PID>

# または別のポートを使用
poetry run uvicorn backend.main:app --reload --port 8001
```

### 4. 依存関係のバージョン競合

**問題:**
```
SolverProblemError: ...
```

**解決方法:**
```bash
# Poetry のロックファイルを削除して再インストール
rm poetry.lock
poetry install

# キャッシュをクリア
poetry cache clear pypi --all
```

### 5. Alembic マイグレーションエラー

**問題:**
```
alembic.util.exc.CommandError: Can't locate revision identified by 'xxxx'
```

**解決方法:**
```bash
# データベースをリセット
docker-compose down -v
docker-compose up -d postgres

# マイグレーションを最初から実行
poetry run alembic upgrade head
```

---

## 開発ワークフロー

### 典型的な開発サイクル

1. **機能ブランチを作成**
   ```bash
   git checkout -b feature/new-feature
   ```

2. **コードを書く**
   - バックエンド: `backend/` ディレクトリ
   - フロントエンド: `frontend/src/` ディレクトリ

3. **テストを書く**
   - バックエンド: `backend/tests/` ディレクトリ
   - フロントエンド: `frontend/src/__tests__/` ディレクトリ

4. **テストを実行**
   ```bash
   poetry run pytest
   cd frontend && npm test
   ```

5. **リント・フォーマット**
   ```bash
   poetry run ruff check --fix .
   poetry run ruff format .
   cd frontend && npm run lint:fix && npm run format
   ```

6. **コミット**
   ```bash
   git add .
   git commit -m "feat(scope): add new feature"
   ```

7. **プッシュ（ユーザーが手動で実行）**
   ```bash
   git push origin feature/new-feature
   ```

---

## 便利なコマンド集

### データベース操作

```bash
# データベースに直接接続
docker exec -it pyai_postgres psql -U pyai_user -d pyai_db

# データベースをリセット
docker-compose down -v
docker-compose up -d postgres
poetry run alembic upgrade head

# バックアップ
docker exec pyai_postgres pg_dump -U pyai_user pyai_db > backup.sql

# リストア
cat backup.sql | docker exec -i pyai_postgres psql -U pyai_user -d pyai_db
```

### マイグレーション

```bash
# 新しいマイグレーションを作成
poetry run alembic revision --autogenerate -m "add new table"

# マイグレーション履歴を確認
poetry run alembic history

# 特定のバージョンまでマイグレート
poetry run alembic upgrade <revision>

# ロールバック
poetry run alembic downgrade -1
```

### Docker

```bash
# すべてのコンテナを起動
docker-compose up -d

# すべてのコンテナを停止
docker-compose down

# ボリュームも削除して完全にクリーンアップ
docker-compose down -v

# ログを確認
docker-compose logs -f postgres

# コンテナに入る
docker exec -it pyai_postgres bash
```

### Poetry

```bash
# 依存関係を追加
poetry add <package-name>

# 開発用依存関係を追加
poetry add --group dev <package-name>

# 依存関係を削除
poetry remove <package-name>

# 仮想環境をアクティベート
poetry shell

# 仮想環境のパスを確認
poetry env info

# 仮想環境を削除
poetry env remove python
```

---

## IDE 設定（VSCode）

### 推奨拡張機能

`.vscode/extensions.json` (自動で作成されます):

```json
{
  "recommendations": [
    "ms-python.python",
    "ms-python.vscode-pylance",
    "charliermarsh.ruff",
    "ms-azuretools.vscode-docker",
    "dbaeumer.vscode-eslint",
    "esbenp.prettier-vscode",
    "bradlc.vscode-tailwindcss"
  ]
}
```

### VSCode 設定

`.vscode/settings.json`:

```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python",
  "python.linting.enabled": true,
  "python.linting.ruffEnabled": true,
  "python.formatting.provider": "none",
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
      "source.organizeImports": true
    }
  },
  "[typescript]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode",
    "editor.formatOnSave": true
  },
  "[typescriptreact]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode",
    "editor.formatOnSave": true
  }
}
```

---

## 次のステップ

開発環境のセットアップが完了したら:

1. [コーディング規約](./CODING_STANDARDS.md) を確認
2. [アーキテクチャドキュメント](./ARCHITECTURE.md) を読む
3. [API ドキュメント](./API.md) を参照
4. 既存のテストを実行して動作を確認
5. 簡単な機能から実装を開始

質問がある場合は、チームメンバーに相談してください。

Happy Coding! 🚀
