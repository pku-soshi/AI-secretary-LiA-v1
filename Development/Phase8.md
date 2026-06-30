# Phase 8 — マルチエージェント化

**状態:** 📅 予定  
**前提:** Phase 7 完了

---

## 概要

Phase 1〜7 で個別に構築した各機能を、**真のマルチエージェントシステム** として統合する。  
MCP（Model Context Protocol）と A2A（Agent-to-Agent）を採用し、Agent 同士が協調してタスクを処理できるようにする。  
長期記憶を導入し、ユーザーの好みや「いつものやり方」を学習する秘書らしい振る舞いを実現する。

---

## アーキテクチャ全体像

```mermaid
graph TB
    User["👤 ユーザー"]

    subgraph Frontend["フロントエンド"]
        Chat["💬 チャットUI"]
        Voice["🎙️ 音声UI (Phase9)"]
    end

    subgraph Orchestrator["🧠 オーケストレーター"]
        MainAI["メインAI\n(Claude / GPT-4)"]
        Memory["🗃️ 長期記憶\n(ベクトルDB)"]
        Planner["📋 タスクプランナー"]
        Router["🔀 Agent ルーター"]
    end

    subgraph MCPLayer["MCP サーバー群"]
        MailMCP["📧 Gmail MCP"]
        CalMCP["📅 Calendar MCP"]
        NewsMCP["📰 News MCP"]
        DocMCP["📁 Document MCP"]
        YouTubeMCP["🎥 YouTube MCP"]
        RestMCP["🍽️ Restaurant MCP"]
        ShopMCP["🛒 Shopping MCP"]
    end

    subgraph ExternalAPIs["外部API"]
        Google["Google APIs"]
        Amazon["Amazon API"]
        OpenRouter["OpenRouter API"]
    end

    User --> Chat
    User --> Voice
    Chat --> MainAI
    Voice --> MainAI
    MainAI <--> Memory
    MainAI --> Planner
    Planner --> Router
    Router --> MailMCP
    Router --> CalMCP
    Router --> NewsMCP
    Router --> DocMCP
    Router --> YouTubeMCP
    Router --> RestMCP
    Router --> ShopMCP
    MailMCP --> Google
    CalMCP --> Google
    YouTubeMCP --> Google
    ShopMCP --> Amazon
    MainAI --> OpenRouter
```

---

## MCP（Model Context Protocol）とは

```mermaid
flowchart LR
    subgraph Before["Phase 1〜7（従来型）"]
        AI1["LLM"] -->|"直接呼び出し"| API1["Gmail API"]
        AI1 -->|"直接呼び出し"| API2["Calendar API"]
        AI1 -->|"直接呼び出し"| API3["YouTube API"]
    end

    subgraph After["Phase 8（MCP採用）"]
        AI2["LLM"] -->|"標準プロトコル"| MCP["MCP Layer"]
        MCP --> Tool1["📧 gmail tool"]
        MCP --> Tool2["📅 calendar tool"]
        MCP --> Tool3["🎥 youtube tool"]
    end
```

**MCP のメリット:**
- Agent の追加がプラグイン的に行える
- LLM を Claude から GPT-4 に変更しても接続コードが変わらない
- ツールの再利用性が高い

---

## A2A（Agent-to-Agent）協調の例

```mermaid
sequenceDiagram
    actor User as 👤 ユーザー
    participant Main as 🧠 メインAI
    participant Rest as 🍽️ レストランAgent
    participant Cal as 📅 カレンダーAgent
    participant Mail as 📧 メールAgent

    User->>Main: 「田中さんと神田で焼肉、来週金曜」
    Main->>Rest: レストラン候補を検索
    Rest-->>Main: 候補3件
    Main-->>User: 候補提示 + 確認
    User->>Main: 「1番で予約して」
    Main->>Rest: 予約実行
    Rest-->>Main: 予約完了

    Note over Main: Agent間で自動連携

    Main->>Cal: カレンダーに追加\n「焼肉 / 田中さん / 神田○○店」
    Cal-->>Main: 追加完了
    Main->>Mail: 田中さんへ確認メール下書き作成
    Mail-->>Main: 下書き完了
    Main-->>User: 「予約・カレンダー登録・確認メール下書きが完了しました ✅\nメールを送信しますか？」
```

---

## 長期記憶（Memory）システム

```mermaid
flowchart TB
    subgraph Memory["🗃️ 長期記憶"]
        Pref["好み・設定\n「焼肉は個室希望」\n「予算は3000円以内」"]
        Pattern["行動パターン\n「毎週金曜に買い物」\n「火曜にYouTube投稿」"]
        Contact["連絡先情報\n「田中さん = 田中太郎\ntanaka@example.com」"]
        History["重要な過去の記録\n「先月の予約履歴」"]
    end

    User["👤 ユーザーの発言"] -->|"記憶の更新"| Memory
    Memory -->|"コンテキストとして注入"| LLM["🧠 LLM"]
    LLM -->|"個人化された返答"| User
```

### 長期記憶の効果例

| ビフォー（記憶なし） | アフター（記憶あり） |
|---|---|
| 「焼肉屋を探して」→ 条件を毎回聞く | 「焼肉屋を探して」→ 「いつも通り個室・3000円以内で探しますか？」 |
| 「田中さんにメール」→ 誰かを確認 | 「田中さんにメール」→ 即座に田中太郎さんに下書き作成 |
| 毎週同じ依頼を繰り返す | パターンを検知して先回り提案 |

---

## 追加が必要なファイル構成

```
backend/
├── mcp/                     # (新規) MCP サーバー群
│   ├── gmail_mcp.py
│   ├── calendar_mcp.py
│   ├── youtube_mcp.py
│   ├── restaurant_mcp.py
│   └── shopping_mcp.py
├── orchestrator/            # (新規) オーケストレーター
│   ├── planner.py           # タスク分解・計画
│   ├── router.py            # Agent へのルーティング
│   └── memory.py            # 長期記憶管理
```

---

## 追加パッケージ

```
chromadb        # ベクトルDB（長期記憶）
langchain       # Agent オーケストレーション（検討）
mcp             # MCP SDK
```

---

## 動作確認チェックリスト

### 事前準備

```bash
# Phase1〜7 の全機能が動作していることを確認してから Phase8 の統合テストを行う
# MCP サーバーが全て起動していること
# ベクトルDB（ChromaDB）が起動していること

uvicorn backend.main:app --reload
streamlit run frontend/app.py
```

---

### ✅ 確認1：Agent ルーティング

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「メールを確認して」と送信 | メールAgent が呼び出される（ログで確認） |
| 2 | 「今日の予定は？」と送信 | カレンダーAgent が呼び出される |
| 3 | 「神田で焼肉を探して」と送信 | レストランAgent が呼び出される |
| 4 | バックエンドログで正しいAgentが呼ばれたことを確認 | `[MailAgent]`, `[CalendarAgent]`, `[RestaurantAgent]` などのログが出力される |

---

### ✅ 確認2：Agent 間の連携（クロスエージェントタスク）

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「田中さんと神田で焼肉、来週金曜」と送信 | レストランAgent → カレンダーAgent → メールAgent の順で連携が走る |
| 2 | 各 Agent の完了を確認する | 予約完了 + カレンダー登録 + 確認メール下書き がまとめて処理される |
| 3 | 「全部まとめて報告して」と送信 | 3つの処理結果がまとめて表示される |

---

### ✅ 確認3：長期記憶（Memory）

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「私の好みを覚えて：焼肉は個室、予算は3000円以内」と送信 | 「覚えました」と返答される |
| 2 | バックエンドを再起動する | — |
| 3 | 「焼肉を探して」と送信 | **確認なしで**「個室・3000円以内で探しますか？」と提案される（記憶が反映されている） |
| 4 | 「田中さんにメール」と送信 | 記憶に登録済みの田中さんのアドレスへの下書きが自動生成される |

---

### ✅ 確認4：MCPの標準化確認

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | MCP サーバーのログを確認しながらメール取得を実行 | 標準の MCP プロトコルでリクエスト・レスポンスが行われている |
| 2 | LLMを OpenRouter → OpenAI に切り替えて同じ操作を実行 | **接続コードの変更なしに**同じ動作をする（MCPの効果） |

---

### ✅ 確認5：パフォーマンス・安定性

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 複数の Agent を並列で呼び出すタスクを実行 | 30秒以内に全 Agent の処理が完了する |
| 2 | 1時間連続で使用する | メモリリーク・クラッシュが発生しない |
| 3 | 意図的にエラーが起きる Agent タスクを実行（例: インターネット切断） | エラーが発生した Agent のみ失敗し、他の Agent は正常に動作する |

---

## Phase9 への引き継ぎ事項

- マルチエージェント基盤が完成すれば、音声からの依頼もすべて同じ Agent群を経由して処理できる
- 長期記憶に声の特徴・話し方のパターンも蓄積する設計を検討する
