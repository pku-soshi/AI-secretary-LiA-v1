# Phase 2 — Gmail + Google Calendar 連携

**状態:** 🔜 次のフェーズ  
**前提:** Phase 1 完了

---

## 概要

AI秘書として最も需要の高い **メール** と **カレンダー** を連携する。  
ユーザーが「○○さんにメール送っておいて」「来週の予定を確認して」と言えば実行できる状態を目指す。

---

## 実装機能

### Gmail 連携
- 受信メール一覧の取得・要約
- メール内容の読み取りと返信下書き作成
- **送信は必ず人間が確認してから実行**（安全設計）

### Google Calendar 連携
- 予定の一覧確認（「今日の予定は？」）
- 予定の追加（確認後に実行）
- リマインダー設定

---

## システムアーキテクチャ

```mermaid
graph TB
    User["👤 ユーザー"]
    Streamlit["💬 Streamlit\n(フロントエンド)"]
    FastAPI["⚙️ FastAPI\n(バックエンド)"]
    MainAI["🧠 メインAI\n(LLM)"]

    subgraph Agents["専門Agent (Phase2追加)"]
        MailAgent["📧 メールAgent"]
        CalAgent["📅 カレンダーAgent"]
    end

    subgraph GoogleAPIs["Google APIs"]
        GmailAPI["Gmail API"]
        GCalAPI["Google Calendar API"]
    end

    subgraph Auth["認証"]
        OAuth2["OAuth 2.0\n(Google)"]
        Token["トークン管理\n(token.json)"]
    end

    User --> Streamlit
    Streamlit --> FastAPI
    FastAPI --> MainAI
    MainAI --> MailAgent
    MainAI --> CalAgent
    MailAgent --> GmailAPI
    CalAgent --> GCalAPI
    GmailAPI --> OAuth2
    GCalAPI --> OAuth2
    OAuth2 --> Token
```

---

## 会話フロー例

### メール送信フロー

```mermaid
sequenceDiagram
    actor User as 👤 ユーザー
    participant LiA as 🧠 LiA
    participant Agent as 📧 メールAgent
    participant Gmail as Gmail API

    User->>LiA: 「田中さんに明日の打ち合わせ確認のメールを送って」
    LiA->>Agent: 下書き作成依頼
    Agent->>Gmail: 既存スレッド検索
    Gmail-->>Agent: 過去のメール履歴
    Agent-->>LiA: 下書き作成
    LiA-->>User: 下書きを表示 + 「送信しますか？」
    User->>LiA: 「OK、送って」
    LiA->>Agent: 送信実行
    Agent->>Gmail: メール送信
    Gmail-->>Agent: 送信完了
    Agent-->>LiA: 完了報告
    LiA-->>User: 「送信しました ✅」
```

### カレンダー確認フロー

```mermaid
sequenceDiagram
    actor User as 👤 ユーザー
    participant LiA as 🧠 LiA
    participant Agent as 📅 カレンダーAgent
    participant GCal as Google Calendar API

    User->>LiA: 「今週の予定を教えて」
    LiA->>Agent: 今週の予定取得
    Agent->>GCal: イベント取得（今週分）
    GCal-->>Agent: イベントリスト
    Agent-->>LiA: 整形されたデータ
    LiA-->>User: 今週の予定を自然文で説明
```

---

## 安全設計

```mermaid
flowchart LR
    Mail["メール操作"]
    Cal["カレンダー操作"]

    Mail --> R["📖 読み取り\n→ 自動OK"]
    Mail --> D["✍️ 下書き作成\n→ 自動OK"]
    Mail --> S["📤 送信\n→ 確認必須 ⚠️"]

    Cal --> V["👁️ 閲覧\n→ 自動OK"]
    Cal --> A["➕ 予定追加\n→ 確認必須 ⚠️"]
    Cal --> Del["🗑️ 予定削除\n→ 実行禁止 🚫"]
```

---

## 追加が必要なファイル構成

```
backend/
├── agents/                  # (新規) Agent モジュール
│   ├── __init__.py
│   ├── mail_agent.py        # Gmail Agent
│   └── calendar_agent.py   # Calendar Agent
├── auth/                    # (新規) 認証モジュール
│   ├── __init__.py
│   └── google_oauth.py      # OAuth2 フロー
└── routers/                 # (新規) ルーター分割
    ├── __init__.py
    ├── chat.py              # /chat エンドポイント
    ├── mail.py              # /mail エンドポイント
    └── calendar.py          # /calendar エンドポイント
```

---

## 必要な設定・準備

### Google Cloud Console での設定
1. Google Cloud プロジェクト作成
2. Gmail API & Google Calendar API を有効化
3. OAuth 2.0 クライアントID を作成
4. 認証情報をダウンロード（`credentials.json`）

### 追加する環境変数（.env）

```env
GOOGLE_CREDENTIALS_PATH=credentials.json
GOOGLE_TOKEN_PATH=token.json
```

### 追加パッケージ

```
google-auth
google-auth-oauthlib
google-auth-httplib2
google-api-python-client
```

---

## 動作確認チェックリスト

### 事前準備

```bash
# Google Cloud Console で以下を確認
# - Gmail API が有効化されている
# - Google Calendar API が有効化されている
# - credentials.json がプロジェクトルートに配置されている

# 初回起動時に OAuth2 認証フローが走る（ブラウザが開く）
uvicorn backend.main:app --reload
streamlit run frontend/app.py
```

---

### ✅ 確認1：OAuth2 認証フロー

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | バックエンドを初回起動する | ブラウザが開き、Google アカウントへのログイン画面が表示される |
| 2 | Google アカウントでログインし、権限を許可する | `token.json` がプロジェクトルートに生成される |
| 3 | バックエンドを再起動する | 今度はブラウザが開かず、token.json を使って自動ログインされる |

---

### ✅ 確認2：メール読み取り

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | チャットで「最新のメールを5件教えて」と送信 | 受信トレイの最新5件の件名・差出人・概要が返る |
| 2 | 「○○さん（実在する差出人名）からのメールを探して」と送信 | 該当するメールが一覧で返る |
| 3 | 「昨日届いたメールは？」と送信 | 昨日の受信メールが返る |

---

### ✅ 確認3：メール下書き作成（自動実行）

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「○○さんに明日の打ち合わせ確認メールを書いて」と送信 | 下書きの文面が画面に表示される（まだ送信していない） |
| 2 | 表示された下書きを確認する | 宛先・件名・本文が含まれている |
| 3 | Gmail の下書きフォルダを開く | 下書きが保存されていることを確認 |

---

### ✅ 確認4：メール送信（確認必須）

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「○○さんに送信して」と送信 | **確認ダイアログが表示される**（「送信しますか？」） |
| 2 | 確認せずに別の操作をする | メールは送信されない |
| 3 | 「OK、送信して」と返答する | Gmail から実際にメールが送信される |
| 4 | Gmail の送信済みフォルダを確認 | 送信されたメールが存在する |

> ⚠️ **重要：** 確認なしに送信されてしまう場合は安全設計のバグです。必ず確認ダイアログを経由することを検証してください。

---

### ✅ 確認5：カレンダー確認

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「今日の予定を教えて」と送信 | Google Calendar の本日のイベントが返る |
| 2 | 「今週の予定をまとめて」と送信 | 週単位のイベント一覧が返る |
| 3 | 「来週月曜は空いてる？」と送信 | 空き状況が返る |

---

### ✅ 確認6：カレンダー追加（確認必須）

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「明日の14時に田中さんとのミーティングを追加して」と送信 | **確認ダイアログが表示される** |
| 2 | 「OK」と返答する | Google Calendar にイベントが追加される |
| 3 | Google Calendar を直接開いて確認 | 明日14時に該当イベントが存在する |

---

### ✅ 確認7：エラーハンドリング

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | `token.json` を削除してバックエンドを再起動 | 再認証フローが起動する（クラッシュしない） |
| 2 | インターネット接続を切った状態でメール取得を試みる | エラーメッセージが表示される（アプリがクラッシュしない） |

---

## Phase3 への引き継ぎ事項

- Agent の基本クラス設計は Phase3 以降の各 Agent でも流用する
- OAuth2 認証フローは Google 系 API（YouTube 等）でも再利用可能
