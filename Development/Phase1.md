# Phase 1 — チャットUI + LLM

**状態:** ✅ 完了  
**期間:** 2026年1月〜6月

---

## 概要

LiA の最小構成（MVP）を実装する。外部サービス連携は行わず、まず **「会話できるAI秘書」** としての基盤を作る。

---

## 実装機能

- Streamlit によるチャット画面
- FastAPI によるバックエンドAPI
- OpenRouter の OpenAI互換API でAI応答を生成
- SQLite に会話履歴を保存
- セッション管理（UUIDによる識別）
- 会話リセット機能
- `.env` による設定管理

---

## システムアーキテクチャ

```mermaid
graph LR
    User["👤 ユーザー"]

    subgraph Frontend["フロントエンド :8501"]
        Streamlit["Streamlit\napp.py"]
    end

    subgraph Backend["バックエンド :8000"]
        FastAPI["FastAPI\nmain.py"]
        LLM["LLM連携\nllm.py"]
        DB["DB操作\ndatabase.py"]
        Config["設定\nconfig.py"]
    end

    subgraph External["外部サービス"]
        OpenRouter["OpenRouter API\n(LLM)"]
        SQLite["SQLite\nlia.db"]
    end

    User -->|"メッセージ入力"| Streamlit
    Streamlit -->|"POST /chat"| FastAPI
    FastAPI --> Config
    FastAPI --> LLM
    FastAPI --> DB
    LLM -->|"API呼び出し"| OpenRouter
    DB -->|"読み書き"| SQLite
    OpenRouter -->|"AI返答"| LLM
    FastAPI -->|"返答"| Streamlit
    Streamlit -->|"表示"| User
```

---

## ディレクトリ構成

```
lia_phase1_openrouter/
├── frontend/
│   └── app.py              # Streamlit チャット画面
├── backend/
│   ├── __init__.py
│   ├── main.py             # FastAPI エントリーポイント
│   ├── llm.py              # OpenRouter API 接続
│   ├── database.py         # SQLite 読み書き
│   ├── schemas.py          # Request/Response 定義
│   └── config.py           # 環境変数読み込み
├── data/
│   └── lia.db              # SQLite データベース（自動生成）
├── Development/            # 開発ドキュメント
├── .env                    # 環境変数（Git管理外）
├── .env.example
├── requirements.txt
└── README.md
```

---

## データフロー

```mermaid
sequenceDiagram
    actor User as 👤 ユーザー
    participant ST as Streamlit
    participant API as FastAPI
    participant DB as SQLite
    participant LLM as OpenRouter

    User->>ST: メッセージ入力
    ST->>API: POST /chat {message, session_id}
    API->>DB: 会話履歴取得（直近20件）
    DB-->>API: 履歴リスト
    API->>LLM: メッセージ + 履歴を送信
    LLM-->>API: AI返答
    API->>DB: ユーザー発言を保存
    API->>DB: AI返答を保存
    API-->>ST: {reply, session_id}
    ST-->>User: AI返答を表示
```

---

## APIエンドポイント

| メソッド | パス | 説明 |
|---|---|---|
| `GET` | `/` | ヘルスチェック |
| `POST` | `/chat` | チャット送受信 |
| `DELETE` | `/chat/{session_id}` | 会話履歴削除 |

### POST /chat

```json
// Request
{
  "message": "今日のタスクを整理して",
  "session_id": "abc123"
}

// Response
{
  "reply": "今日のタスクを優先度順に整理します。",
  "session_id": "abc123"
}
```

---

## データベーススキーマ

```mermaid
erDiagram
    CONVERSATIONS {
        INTEGER id PK
        TEXT session_id
        TEXT role
        TEXT content
        TIMESTAMP created_at
    }
```

```sql
CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,         -- "user" or "assistant"
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 使用パッケージ

| パッケージ | バージョン | 用途 |
|---|---|---|
| fastapi | 最新 | バックエンドAPI |
| uvicorn | 最新 | ASGIサーバー |
| streamlit | 最新 | チャットUI |
| openai | 最新 | OpenRouter接続（互換SDK） |
| python-dotenv | 最新 | 環境変数管理 |
| pydantic | 最新 | データバリデーション |
| requests | 最新 | HTTP通信 |

---

## 動作確認チェックリスト

### 事前準備

```bash
# ターミナル1: バックエンド起動
uvicorn backend.main:app --reload

# ターミナル2: フロントエンド起動
streamlit run frontend/app.py

# ブラウザで http://localhost:8501 を開く
```

---

### ✅ 確認1：基本チャット

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | チャット欄に「こんにちは」と入力して送信 | AI から日本語で返答が返る |
| 2 | 「今日の天気は？」と入力して送信 | AI が「リアルタイム情報はない」旨を説明して返答する |
| 3 | 「私の名前を教えて」と入力 | AI が名前を知らないと答える（記憶なし） |

---

### ✅ 確認2：会話の文脈継続

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「私の好きな食べ物はラーメンです」と送信 | AI が受け取る |
| 2 | 続けて「私の好きな食べ物は何ですか？」と送信 | AI が「ラーメン」と答える（文脈を保持している） |
| 3 | 「さっき何を話しましたか？」と送信 | AI が直前の会話内容を正確に返す |

---

### ✅ 確認3：セッション分離

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | ブラウザAで「私の名前は田中です」と送信 | AI が受け取る |
| 2 | 別のブラウザ（or シークレットウィンドウ）で「私の名前は何ですか？」と送信 | AI が「知らない」と答える（セッションが別なので混在しない） |

> セッションIDはサイドバーに表示されています。2つのブラウザで異なるIDであることを確認してください。

---

### ✅ 確認4：リセット機能

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 数回会話をする | 履歴が画面に表示されている |
| 2 | サイドバーの「会話をリセット」ボタンをクリック | 画面上の会話履歴が消える |
| 3 | 「さっき何を話しましたか？」と送信 | AI が「わからない」と答える（履歴が削除済み） |

---

### ✅ 確認5：履歴の永続化（SQLite）

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「私の名前は山田です」と送信する | AI が受け取る |
| 2 | バックエンドを Ctrl+C で停止し、再度 `uvicorn backend.main:app --reload` で起動 | エラーなく起動する |
| 3 | 「私の名前は何ですか？」と送信 | AI が「山田」と答える（SQLite に保存済みのため） |

---

### ✅ 確認6：バックエンド停止時のエラー表示

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | バックエンドを Ctrl+C で停止する | — |
| 2 | フロントエンドでメッセージを送信 | 「バックエンドに接続できません」のようなエラーメッセージが表示される（アプリがクラッシュしない） |
| 3 | バックエンドを再起動 | 通常通り動作が再開する |

---

### ✅ 確認7：API エンドポイント直接確認

ブラウザで `http://localhost:8000/docs` を開くと FastAPI の Swagger UI が表示されます。

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | `GET /` を実行 | `{"status":"ok","message":"LiA backend is running."}` |
| 2 | `POST /chat` に `{"message":"テスト","session_id":"check-001"}` を送信 | `reply` フィールドに AI の返答が返る |
| 3 | `DELETE /chat/check-001` を実行 | `{"status":"ok","message":"Conversation history cleared."}` |

---

## Phase2 への引き継ぎ事項

- セッション管理の仕組みは Phase2 以降でも流用可能
- `config.py` の `Settings` クラスに新しい環境変数を追加していく方針
- 会話履歴テーブルにメタデータ（タグ、種別など）を追加することを検討
