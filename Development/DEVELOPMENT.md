# LiA プロジェクト 開発ガイド

> **LiA（リア）** — 日常業務を代行し、自律的に行動できる個人向けAIエージェント

---

## ビジョン

「○○しておいて」と言えば、AIが実行する世界。

会話だけで日常業務を自動化し、ユーザーの時間と認知負荷を解放する **AI秘書** を目指す。

---

## システム全体アーキテクチャ

```mermaid
graph LR
    User["👤 ユーザー"]

    subgraph Frontend["フロントエンド"]
        Chat["💬 チャット UI\n(Streamlit)"]
        Voice["🎙️ 音声 UI\n(Phase9)"]
    end

    subgraph Backend["バックエンド (FastAPI)"]
        MainAI["🧠 メインAI\n(LLM Orchestrator)"]
        Memory["🗃️ 長期記憶\n(Phase8)"]
    end

    subgraph Agents["専門エージェント群 (Phase8~)"]
        MailAgent["📧 メールAgent"]
        CalAgent["📅 カレンダーAgent"]
        NewsAgent["📰 ニュースAgent"]
        DocAgent["📁 ドキュメントAgent"]
        YouTubeAgent["🎥 YouTubeAgent"]
        RestAgent["🍽️ レストランAgent"]
        ShopAgent["🛒  買い物Agent"]
    end

    subgraph ExternalAPIs["外部API"]
        Gmail["Gmail API"]
        GCal["Google Calendar API"]
        YouTube["YouTube Data API"]
        Places["Google Places API"]
        OpenRouter["OpenRouter API\n(LLM)"]
    end

    subgraph DB["データストア"]
        SQLite["SQLite\n(会話履歴)"]
        Postgres["PostgreSQL\n(Phase10)"]
    end

    User --> Chat
    User --> Voice
    Chat --> MainAI
    Voice --> MainAI
    MainAI <--> Memory
    MainAI --> MailAgent
    MainAI --> CalAgent
    MainAI --> NewsAgent
    MainAI --> DocAgent
    MainAI --> YouTubeAgent
    MainAI --> RestAgent
    MainAI --> ShopAgent
    MailAgent --> Gmail
    CalAgent --> GCal
    YouTubeAgent --> YouTube
    RestAgent --> Places
    MainAI --> OpenRouter
    MainAI --> SQLite
    SQLite -.->|"Phase10"| Postgres
```

---

## 安全設計原則

LiA は「勝手に何でも実行するAI」ではなく、**安全性を最優先** とする。

```mermaid
flowchart LR
    Request["ユーザーの依頼"]
    Request --> Check{リスク判定}

    Check -->|低リスク| Auto["✅ 自動実行"]
    Check -->|中リスク| Confirm["⚠️ 確認後に実行"]
    Check -->|高リスク| Block["🚫 実行禁止"]

    Auto --> A1["AIニュース収集"]
    Auto --> A2["ドキュメント整理\n(削除以外)"]
    Auto --> A3["情報検索"]
    Auto --> A4["メール下書き作成"]

    Confirm --> C1["メール送信"]
    Confirm --> C2["レストラン予約"]
    Confirm --> C3["商品購入"]
    Confirm --> C4["カレンダー変更"]

    Block --> B1["ファイル削除"]
    Block --> B2["高額決済"]
    Block --> B3["リスクの高い操作"]
```

---

## フェーズロードマップ

```mermaid
gantt
    title LiA 開発ロードマップ
    dateFormat  YYYY-MM
    axisFormat  %Y年%m月

    section 基盤構築
    Phase1: チャットUI + LLM          :done, p1, 2026-01, 2026-06
    Phase2: Gmail + Google Calendar  :active, p2, 2026-07, 1M
    Phase3: AIニュース収集             :p3, after p2, 1M

    section 自動化機能
    Phase4: ドキュメント整理           :p4, after p3, 1M
    Phase5: YouTube運営支援           :p5, after p4, 2M

    section 外部サービス連携
    Phase6: レストラン検索・予約       :p6, after p5, 1M
    Phase7: EC・買い物支援            :p7, after p6, 1M

    section エージェント進化
    Phase8: マルチエージェント化       :p8, after p7, 2M
    Phase9: 音声対話対応              :p9, after p8, 2M

    section 事業化
    Phase10: サービス化・会社化        :p10, after p9, 3M
```

---

## 技術スタック

| 分類 | 現在（Phase1） | 将来（Phase8+） |
|---|---|---|
| Frontend | Streamlit | Web アプリ / LINE / 音声 |
| Backend | FastAPI | FastAPI + MCP Server |
| Language | Python 3.13 | Python |
| DB | SQLite | PostgreSQL |
| LLM | OpenRouter (OpenAI互換) | OpenAI / Claude / Gemini |
| Agent Framework | なし | MCP + A2A |
| Automation | なし | n8n |
| Infrastructure | ローカル | AWS |
| 外部API | なし | Gmail / GCal / YouTube / Places |

---

## 開発フロー

```mermaid
flowchart LR
    Plan["📋 要件定義・設計"] --> Dev["💻 実装"]
    Dev --> Test["🧪 ローカル動作確認"]
    Test --> Review["👁️ コードレビュー"]
    Review -->|修正あり| Dev
    Review -->|OK| Doc["📄 ドキュメント更新"]
    Doc --> Next["➡️ 次のPhaseへ"]
```

### ブランチ戦略

```
main
 └── develop
      ├── feature/phase2-gmail
      ├── feature/phase2-calendar
      └── feature/phase3-news
```

---

## ローカル開発環境セットアップ

### 前提条件

- Python 3.9+
- UV（パッケージマネージャー）
- Git

### セットアップ手順

```bash
# 1. 仮想環境作成
uv venv

# 2. 有効化（Windows）
.venv\Scripts\activate

# 3. 依存パッケージインストール
uv pip install -r requirements.txt

# 4. 環境変数設定
copy .env.example .env
# .env を編集して API キーを設定
```

### 起動手順

```bash
# ターミナル1: バックエンド
uvicorn backend.main:app --reload

# ターミナル2: フロントエンド
streamlit run frontend/app.py
```

| サービス | URL |
|---|---|
| Streamlit (フロントエンド) | http://localhost:8501 |
| FastAPI (バックエンド) | http://localhost:8000 |
| FastAPI ドキュメント | http://localhost:8000/docs |

---

## フェーズ別ドキュメント

| フェーズ | 内容 | 状態 | ドキュメント |
|---|---|---|---|
| Phase 1 | チャットUI + LLM | ✅ 完了 | [Phase1.md](Phase1.md) |
| Phase 2 | Gmail + Google Calendar | 🔜 次のフェーズ | [Phase2.md](Phase2.md) |
| Phase 3 | AIニュース収集 | 📅 予定 | [Phase3.md](Phase3.md) |
| Phase 4 | ドキュメント整理 | 📅 予定 | [Phase4.md](Phase4.md) |
| Phase 5 | YouTube運営支援 | 📅 予定 | [Phase5.md](Phase5.md) |
| Phase 6 | レストラン検索・予約 | 📅 予定 | [Phase6.md](Phase6.md) |
| Phase 7 | EC・買い物支援 | 📅 予定 | [Phase7.md](Phase7.md) |
| Phase 8 | マルチエージェント化 | 📅 予定 | [Phase8.md](Phase8.md) |
| Phase 9 | 音声対話対応 | 📅 予定 | [Phase9.md](Phase9.md) |
| Phase 10 | サービス化・会社化 | 📅 予定 | [Phase10.md](Phase10.md) |
