# 基本設計書（Basic Design Document）

## 1. システム概要

### 1.1 プロジェクト名
**PyAI Physics Simulation** ― 磁力粒子シミュレーション Web アプリケーション

### 1.2 目的
マウスカーソルを磁石に見立て、画面上の粒子が引き寄せられたり反発したりする
物理シミュレーションをブラウザ上でリアルタイムに表示するシステム。

### 1.3 ユーザーストーリー

```
1. ユーザーがブラウザを開くと「New Simulation」ボタンが表示される
2. ボタンを押すとシミュレーション空間（キャンバス）が現れる
3. キャンバスをクリックすると粒子が追加される（赤＝正電荷、青＝負電荷）
4. 「Start」を押すとシミュレーション開始
5. マウスカーソルを動かすと磁力が働き、粒子が動く
6. 「Stop」を押すと停止し、粒子の位置がデータベースに保存される
7. ブラウザをリロードしても状態が復元できる
```

---

## 2. システム構成図

```
┌──────────────────────────────────────────────────────────────┐
│                        ブラウザ (Client)                      │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  React + TypeScript + Canvas API                       │  │
│  │  ・粒子の描画（Canvas 2D）                              │  │
│  │  ・マウスカーソル位置の送信                              │  │
│  │  ・REST API 呼び出し（CRUD操作）                        │  │
│  │  ・WebSocket でリアルタイム更新を受信                    │  │
│  └──────────────┬──────────────────┬──────────────────────┘  │
└─────────────────┼──────────────────┼─────────────────────────┘
                  │ HTTP (REST)      │ WebSocket
                  ▼                  ▼
┌──────────────────────────────────────────────────────────────┐
│                   バックエンド (Server)                       │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  FastAPI（Webフレームワーク）                          │   │
│  │  ・REST API エンドポイント                             │   │
│  │  ・WebSocket エンドポイント                            │   │
│  │  ・リクエストの受付・レスポンスの返却                    │   │
│  └──────────────┬───────────────────────────────────────┘   │
│                  │                                           │
│  ┌──────────────▼───────────────────────────────────────┐   │
│  │  サービス層（ビジネスロジック）                         │   │
│  │  ・SimulationService: シミュレーション管理              │   │
│  │  ・StateService: 状態スナップショット管理               │   │
│  │  ・PhysicsEngine: 物理演算（クーロン力, 60FPS）        │   │
│  └──────────────┬───────────────────────────────────────┘   │
│                  │                                           │
│  ┌──────────────▼───────────────────────────────────────┐   │
│  │  データアクセス層（リポジトリ）                         │   │
│  │  ・SimulationRepository                                │   │
│  │  ・ParticleRepository                                  │   │
│  │  ・SQLAlchemy 2.0（非同期ORM）                         │   │
│  └──────────────┬───────────────────────────────────────┘   │
└─────────────────┼────────────────────────────────────────────┘
                  │ SQL
                  ▼
┌──────────────────────────────────────────────────────────────┐
│              PostgreSQL（データベース）                       │
│  ・simulations テーブル: シミュレーション情報                 │
│  ・particles テーブル: 粒子の状態                            │
│  ・Docker コンテナで起動                                     │
└──────────────────────────────────────────────────────────────┘
```

---

## 3. 技術スタック

### 3.1 一覧

| 区分 | 技術 | 役割 | なぜ選んだか |
|------|------|------|-------------|
| **フロントエンド** | React 18 | UI構築 | コンポーネントベースで再利用性が高い |
| | TypeScript 5 | 型安全性 | バグを事前に防ぐ |
| | Vite | ビルドツール | 高速な開発サーバー |
| | Canvas API | 描画 | 2D粒子の描画に最適 |
| **バックエンド** | FastAPI | Webフレームワーク | Python最速、自動API文書生成 |
| | SQLAlchemy 2.0 | ORM | 非同期DB操作、型安全 |
| | Alembic | マイグレーション | DBスキーマの変更管理 |
| | Pydantic 2.0 | データ検証 | 型ベースの入出力バリデーション |
| **データベース** | PostgreSQL 15 | データ保存 | 高信頼性、本番環境対応 |
| **インフラ** | Docker | コンテナ化 | 環境差を吸収、簡単セットアップ |
| | Poetry | パッケージ管理 | 依存関係の厳密管理 |

### 3.2 通信方式

| 通信 | プロトコル | 用途 |
|------|-----------|------|
| シミュレーションCRUD | REST API (HTTP) | 作成・取得・更新・削除 |
| リアルタイム更新 | WebSocket | 粒子位置の60FPS配信 |
| カーソル位置送信 | WebSocket | クライアント→サーバー |

---

## 4. アーキテクチャ

### 4.1 レイヤードアーキテクチャ（4層構造）

```
   ① API層           ← ユーザーからのリクエストを受け付ける（FastAPIルーター）
   ② サービス層       ← ビジネスロジックを実行する（物理演算、CRUD操作）
   ③ データアクセス層  ← データベースとやり取りする（リポジトリパターン）
   ④ データベース      ← データを保存する（PostgreSQL）
```

**なぜこの構造？**
- 各層が独立しているのでテストが書きやすい
- データベースを変えてもサービス層は変更不要
- 層ごとに担当を分けられるのでチーム開発にも適している

### 4.2 採用した設計パターン

| パターン | どこで使うか | 何をするか |
|---------|-------------|-----------|
| **Repository** | データアクセス層 | DB操作を抽象化し、SQL直書きを避ける |
| **Service Layer** | サービス層 | ビジネスロジックを一箇所にまとめる |
| **Dependency Injection** | 全層 | 依存関係を外から注入してテストしやすくする |
| **DTO (Data Transfer Object)** | API層 | リクエスト/レスポンスの型を明確に定義する |

### 4.3 データの流れ

```
【シミュレーション作成の場合】

ブラウザ
  │ POST /api/v1/simulations {"name": "My Sim"}
  ▼
FastAPI ルーター (simulation.py)
  │ リクエストを受け取り、Pydanticで入力検証
  ▼
SimulationService (simulation_service.py)
  │ SimulationModel を作成
  ▼
SimulationRepository (simulation.py)
  │ INSERT INTO simulations ...
  ▼
PostgreSQL
  │ データ保存完了
  ▼
レスポンス返却
  │ {"id": "...", "name": "My Sim", ...}
  ▼
ブラウザ（UIを更新）
```

```
【リアルタイムシミュレーションの場合】

ブラウザ ← WebSocket接続 → FastAPI
  │                           │
  │ カーソル位置を送信          │ 物理エンジンが毎フレーム計算
  │ {"type":"cursor_position"} │ (60FPS = 約16ms間隔)
  │                           │
  │                           │ 全粒子の位置を計算
  │                           │
  │ 粒子位置を受信            │ ブロードキャスト
  │ {"type":"simulation_update",│
  │  "particles": [...]}      │
  │                           │
  ▼ Canvas に描画              │
```

---

## 5. 画面設計

### 5.1 画面一覧

| 画面 | 説明 |
|------|------|
| **初期画面** | 「New Simulation」ボタンのみ表示 |
| **シミュレーション画面** | キャンバス + コントロールボタン |

### 5.2 シミュレーション画面構成

```
┌─────────────────────────────────────────────┐
│  My Simulation                              │
│  🟢 Running · 15 particles                  │
│                                             │
│  [▶ Start/⏹ Stop] [➕ Positive] [➕ Negative]│
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │                                     │    │
│  │     🔴        🔵                    │    │
│  │          🔴          🔵             │    │
│  │     🔵        🔴                    │    │
│  │          🔵     🔴     🔵           │    │
│  │     🔴              🔴              │    │
│  │          🔵     🔵                  │    │
│  │               🖱️ カーソル（磁石）    │    │
│  │                                     │    │
│  └─────────────────────────────────────┘    │
│      800 x 600 ピクセル Canvas              │
└─────────────────────────────────────────────┘

🔴 = 正電荷の粒子（赤系グラデーション）
🔵 = 負電荷の粒子（青系グラデーション）
🖱️ = マウスカーソル（負電荷の磁石として機能）
```

---

## 6. API 設計

### 6.1 REST API エンドポイント一覧

| メソッド | エンドポイント | 説明 |
|---------|---------------|------|
| `GET` | `/api/v1/health` | ヘルスチェック |
| `POST` | `/api/v1/simulations` | シミュレーション作成 |
| `GET` | `/api/v1/simulations` | シミュレーション一覧取得 |
| `GET` | `/api/v1/simulations/{id}` | シミュレーション詳細取得 |
| `PUT` | `/api/v1/simulations/{id}` | シミュレーション更新 |
| `DELETE` | `/api/v1/simulations/{id}` | シミュレーション削除 |
| `POST` | `/api/v1/simulations/{id}/start` | シミュレーション開始 |
| `POST` | `/api/v1/simulations/{id}/stop` | シミュレーション停止 |
| `GET` | `/api/v1/simulations/{id}/particles` | 粒子一覧取得 |
| `POST` | `/api/v1/simulations/{id}/particles` | 粒子追加 |
| `PUT` | `/api/v1/simulations/{id}/particles/{pid}` | 粒子更新 |
| `DELETE` | `/api/v1/simulations/{id}/particles/{pid}` | 粒子削除 |

### 6.2 WebSocket エンドポイント

| エンドポイント | 説明 |
|---------------|------|
| `ws://localhost:8000/ws/simulations/{id}` | リアルタイム通信 |

### 6.3 リクエスト・レスポンス例

**シミュレーション作成**
```
POST /api/v1/simulations
Content-Type: application/json

リクエスト:
{
  "name": "My Simulation",
  "width": 800,
  "height": 600
}

レスポンス (201 Created):
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "My Simulation",
  "width": 800,
  "height": 600,
  "is_running": false,
  "created_at": "2026-02-08T12:00:00Z",
  "updated_at": "2026-02-08T12:00:00Z"
}
```

**粒子追加**
```
POST /api/v1/simulations/{id}/particles
Content-Type: application/json

リクエスト:
{
  "position_x": 400.0,
  "position_y": 300.0,
  "charge": 1.0,
  "mass": 1.0,
  "radius": 10.0
}

レスポンス (201 Created):
{
  "id": "...",
  "simulation_id": "...",
  "position_x": 400.0,
  "position_y": 300.0,
  "velocity_x": 0.0,
  "velocity_y": 0.0,
  "charge": 1.0,
  "mass": 1.0,
  "radius": 10.0,
  "created_at": "2026-02-08T12:00:00Z"
}
```

---

## 7. データベース設計

### 7.1 ER図

```
┌─────────────────────┐       ┌─────────────────────┐
│    simulations      │       │     particles        │
├─────────────────────┤       ├─────────────────────┤
│ PK id         UUID  │◄──┐   │ PK id         UUID  │
│    name       TEXT  │   │   │ FK simulation_id UUID│
│    width      INT   │   └───│    (ON DELETE CASCADE)│
│    height     INT   │       │    position_x  FLOAT │
│    is_running BOOL  │       │    position_y  FLOAT │
│    created_at TS    │       │    velocity_x  FLOAT │
│    updated_at TS    │       │    velocity_y  FLOAT │
└─────────────────────┘       │    charge      FLOAT │
                              │    mass        FLOAT │
  1つのシミュレーションに       │    radius     FLOAT │
  複数の粒子が紐づく            │    created_at  TS    │
  (1:N)                       └─────────────────────┘
```

### 7.2 テーブル定義

**simulations テーブル**

| カラム | 型 | 制約 | 説明 |
|-------|------|------|------|
| id | UUID | PK | 一意識別子（自動生成） |
| name | VARCHAR(255) | NOT NULL | シミュレーション名 |
| width | INTEGER | NOT NULL, default=800 | キャンバス幅 |
| height | INTEGER | NOT NULL, default=600 | キャンバス高さ |
| is_running | BOOLEAN | NOT NULL, default=false | 実行中か |
| created_at | TIMESTAMP WITH TZ | NOT NULL, default=now() | 作成日時 |
| updated_at | TIMESTAMP WITH TZ | NOT NULL, default=now() | 更新日時 |

**particles テーブル**

| カラム | 型 | 制約 | 説明 |
|-------|------|------|------|
| id | UUID | PK | 一意識別子（自動生成） |
| simulation_id | UUID | FK → simulations.id, NOT NULL | 親シミュレーション |
| position_x | FLOAT | NOT NULL, default=0 | X座標 |
| position_y | FLOAT | NOT NULL, default=0 | Y座標 |
| velocity_x | FLOAT | NOT NULL, default=0 | X方向速度 |
| velocity_y | FLOAT | NOT NULL, default=0 | Y方向速度 |
| charge | FLOAT | NOT NULL, default=1.0 | 電荷（正=赤, 負=青） |
| mass | FLOAT | NOT NULL, default=1.0 | 質量 |
| radius | FLOAT | NOT NULL, default=10.0 | 表示半径 |
| created_at | TIMESTAMP WITH TZ | NOT NULL, default=now() | 作成日時 |

---

## 8. 物理エンジン設計

### 8.1 物理モデル

**クーロン力（粒子間の相互作用）**

```
F = k × (q1 × q2) / r²

F : 力の大きさ
k : 定数 (8.99 × 10³, シミュレーション用にスケール済み)
q1, q2 : 各粒子の電荷
r : 粒子間の距離

・q1 × q2 > 0（同じ符号）→ 斥力（反発）
・q1 × q2 < 0（異なる符号）→ 引力（引き寄せ）
```

### 8.2 シミュレーションループ

```
毎フレーム (1/60秒 = 約16.67ms):
  1. 全粒子の加速度をリセット
  2. 全ペアの粒子間でクーロン力を計算し、加速度に蓄積
  3. カーソルがアクティブなら、カーソル→各粒子の磁力を追加
  4. 境界近くの粒子には反発力を追加（画面外に出ないように）
  5. 各粒子の速度と位置を更新（オイラー法）
  6. 速度に減衰をかける（0.98倍 = エネルギーが少しずつ減る）
  7. WebSocket で全クライアントに粒子位置をブロードキャスト
```

### 8.3 座標系

```
(0,0)──────────────────→ X (width=800)
  │
  │   シミュレーション空間
  │
  ▼
  Y (height=600)
```

---

## 9. 非機能要件

| 項目 | 要件 |
|------|------|
| **性能** | 60 FPS で50粒子をリアルタイム描画 |
| **粒子上限** | 1シミュレーションあたり最大50個 |
| **永続化** | 停止時にDBへ自動保存 |
| **可用性** | ローカル環境での動作を保証 |
| **拡張性** | Azure Container Apps への移行を想定した設計 |
| **テスト** | カバレッジ80%以上を目標 |
