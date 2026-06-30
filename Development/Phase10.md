# Phase 10 — サービス化・会社化

**状態:** 📅 予定  
**前提:** Phase 9 完了

---

## 概要

個人用 AI 秘書「LiA」を **プロダクト・サービスとして世に出す** フェーズ。  
インフラを AWS に移行し、複数ユーザーが利用できる SaaS 形態を構築。  
将来的には法人化・スタートアップとしての事業展開を視野に入れる。

---

## 目標

- 個人利用からマルチユーザー SaaS への進化
- AWS クラウドインフラへの移行
- セキュリティ・プライバシーの強化
- 料金プランの設計と決済基盤の構築
- ポートフォリオ・事業計画書としての完成

---

## システムアーキテクチャ（SaaS版）

```mermaid
graph TB
    subgraph Users["ユーザー"]
        U1["👤 ユーザーA"]
        U2["👤 ユーザーB"]
        U3["👤 ユーザーC"]
    end

    subgraph Frontend["フロントエンド"]
        WebApp["🌐 Web アプリ\n(React / Next.js)"]
        MobileApp["📱 モバイルアプリ\n(将来)"]
    end

    subgraph AWS["AWS インフラ"]
        CF["☁️ CloudFront\n(CDN)"]
        ECS["🐳 ECS / Fargate\n(FastAPI コンテナ)"]
        RDS["🗄️ RDS PostgreSQL\n(マルチユーザーDB)"]
        S3["📦 S3\n(ファイルストレージ)"]
        Lambda["⚡ Lambda\n(非同期処理)"]
        Cognito["🔐 Cognito\n(認証)"]
    end

    subgraph Monitoring["監視・運用"]
        CloudWatch["📊 CloudWatch"]
        Sentry["🚨 Sentry\n(エラー追跡)"]
    end

    U1 --> WebApp
    U2 --> WebApp
    U3 --> MobileApp
    WebApp --> CF
    MobileApp --> CF
    CF --> ECS
    ECS --> RDS
    ECS --> S3
    ECS --> Lambda
    Cognito --> ECS
    ECS --> CloudWatch
    ECS --> Sentry
```

---

## インフラ移行ロードマップ

```mermaid
flowchart LR
    Local["💻 ローカル開発\n(Phase 1〜9)"]
    -->|"コンテナ化"| Docker["🐳 Docker化\nFastAPI + Streamlit"]
    --> |"クラウド移行"| AWS["☁️ AWS\nECS + RDS + S3"]
    -->|"スケール"| SaaS["🚀 SaaS\nマルチユーザー対応"]
```

---

## マルチユーザー対応の設計

```mermaid
erDiagram
    USERS {
        UUID user_id PK
        TEXT email
        TEXT name
        TEXT plan
        TIMESTAMP created_at
    }

    USER_SETTINGS {
        UUID user_id FK
        TEXT google_token
        TEXT preferences
        TEXT memory_data
    }

    CONVERSATIONS {
        INTEGER id PK
        UUID user_id FK
        TEXT session_id
        TEXT role
        TEXT content
        TIMESTAMP created_at
    }

    USERS ||--|| USER_SETTINGS : "設定"
    USERS ||--o{ CONVERSATIONS : "会話履歴"
```

---

## 料金プラン（案）

```mermaid
graph LR
    subgraph Free["🆓 フリープラン"]
        F1["チャット: 月50回"]
        F2["メール下書き: 月10件"]
        F3["ニュース収集: なし"]
    end

    subgraph Standard["💳 スタンダード ¥980/月"]
        S1["チャット: 無制限"]
        S2["メール・カレンダー連携"]
        S3["ニュース収集: 毎日"]
        S4["ドキュメント整理"]
    end

    subgraph Pro["🚀 プロ ¥2,980/月"]
        P1["スタンダードの全機能"]
        P2["YouTube運営支援"]
        P3["レストラン予約"]
        P4["買い物支援"]
        P5["音声対話"]
        P6["優先サポート"]
    end
```

---

## 事業化ロードマップ

```mermaid
timeline
    title LiA 事業化タイムライン
    2026年前半 : Phase 1〜3 完了
                : 技術基盤の構築
    2026年後半 : Phase 4〜7 完了
                : 主要機能の実装
    2027年前半 : Phase 8〜9 完了
                : マルチエージェント + 音声対応
    2027年後半 : Phase 10
                : β版リリース
                : 初期ユーザー獲得
    2028年     : 正式リリース
                : 法人化検討
                : シリーズA資金調達検討
```

---

## ポートフォリオとしての価値

このプロジェクトは以下の観点で **AI エンジニアとしての総合力** を示すポートフォリオとなる。

| 観点 | 内容 |
|---|---|
| **設計力** | 要件定義 → システム設計 → DB 設計 → API 設計の全工程 |
| **実装力** | FastAPI / Streamlit / SQLite → PostgreSQL / AWS |
| **AI 活用** | LLM オーケストレーション / MCP / A2A / RAG |
| **セキュリティ** | OAuth2 / 安全設計の思想 / 段階的な権限管理 |
| **スケーラビリティ** | ローカル → クラウド → SaaS の設計進化 |
| **ビジネス視点** | 料金プラン設計 / ユーザー獲得戦略 / 事業化構想 |

---

## 追加が必要なファイル構成

```
infrastructure/              # (新規) インフラ設定
├── docker/
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── docker-compose.yml
├── terraform/               # AWS インフラ as Code
│   ├── main.tf
│   ├── ecs.tf
│   └── rds.tf
└── .github/
    └── workflows/
        └── deploy.yml       # CI/CD パイプライン
```

---

## 動作確認チェックリスト

### 事前準備

```bash
# Docker がインストールされていること
# AWS CLI が設定されていること（aws configure）
# Terraform がインストールされていること

# コンテナビルド確認
docker build -t lia-backend .
docker build -t lia-frontend .
docker-compose up
```

---

### ✅ 確認1：マルチユーザー対応

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | ユーザーAでログインして「私の名前は田中です」と送信 | ユーザーA の会話履歴に保存される |
| 2 | ユーザーBでログインして「私の名前は何ですか？」と送信 | **「知らない」と返答される**（ユーザー間でデータが混在しない） |
| 3 | ユーザーAで再ログインして「私の名前は？」と送信 | 「田中」と答える（ユーザーA のデータが正しく保持されている） |

---

### ✅ 確認2：認証フロー

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 未ログイン状態でチャット画面にアクセス | ログイン画面にリダイレクトされる |
| 2 | 正しいメール・パスワードでログイン | チャット画面に遷移する |
| 3 | 間違ったパスワードでログインを試みる | エラーメッセージが表示される（アカウントがロックされない） |
| 4 | ログアウト後にチャット画面のURLに直接アクセス | ログイン画面に戻される |

---

### ✅ 確認3：AWS デプロイ確認

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | `terraform apply` を実行 | AWS にインフラが作成される（ECS, RDS, S3） |
| 2 | 発行された URL（CloudFront）にアクセス | LiA のチャット画面が表示される |
| 3 | ローカル環境と同じ操作を AWS 上で実行 | 全機能（メール・カレンダー・ニュースなど）が動作する |
| 4 | `terraform destroy` で環境を削除 | AWS リソースが全て削除される（残課金がない） |

---

### ✅ 確認4：料金プランの動作

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | フリープランユーザーで月50回チャットする | 50回で上限に達し、「プランをアップグレードしてください」と表示される |
| 2 | スタンダードプランに課金（Stripe テストモード） | 制限が解除されてチャットが継続できる |
| 3 | Stripe のダッシュボードで支払いを確認 | テスト決済が記録されている |

---

### ✅ 確認5：負荷テスト

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 10ユーザーが同時にチャットを送信（locust などで自動化） | 全リクエストが5秒以内に返答される |
| 2 | 100ユーザーに増やして同様のテスト | レスポンスタイムの増加はあるが、タイムアウト・クラッシュは発生しない |
| 3 | CloudWatch でメトリクスを確認 | CPU・メモリ使用率が許容範囲内（80%以下） |

---

### ✅ 確認6：セキュリティ確認

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 他ユーザーのセッションIDを使ってAPIを直接叩く | 401 Unauthorized が返る |
| 2 | SQLインジェクション文字列（`' OR 1=1 --`）をチャットに入力 | 通常メッセージとして処理され、DBが汚染されない |
| 3 | `.env` ファイルが公開リポジトリに含まれていないか確認 | `.gitignore` に `.env` が含まれており、Git 管理外 |

---

## 追加パッケージ・ツール

```
# インフラ
terraform           # インフラ as Code
docker              # コンテナ化

# 認証・セキュリティ
python-jose         # JWT
passlib             # パスワードハッシュ
stripe              # 決済（Stripe API）

# 監視
sentry-sdk          # エラー追跡
```
