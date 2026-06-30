# LiA Phase1 - Personal AI Secretary

LiAは、OpenRouter APIを使った個人向けAI秘書チャットアプリです。
Phase1では、外部サービス連携は行わず、まずは「会話できるAI秘書」の最小構成を作成します。

## できること

- Streamlitでチャット画面を表示
- FastAPIでバックエンドAPIを提供
- OpenRouterのOpenAI互換APIでAI応答を生成
- SQLiteに会話履歴を保存
- `.env`でAPIキーやモデル名を管理
- 会話リセット

## 使用技術

- Python
- Streamlit
- FastAPI
- SQLite
- OpenRouter API
- OpenAI Python SDK
- python-dotenv

## ディレクトリ構成

```text
lia_phase1_openrouter/
├── frontend/
│   └── app.py              # Streamlitのチャット画面
├── backend/
│   ├── __init__.py
│   ├── main.py             # FastAPIのエントリーポイント
│   ├── llm.py              # OpenRouter APIとの接続処理
│   ├── database.py         # SQLiteの保存・取得処理
│   ├── schemas.py          # APIのRequest/Response定義
│   └── config.py           # 環境変数の読み込み
├── data/
│   └── .gitkeep            # DB保存用フォルダ
├── .env.example            # 環境変数のサンプル
├── requirements.txt        # 必要ライブラリ
├── README.md               # この説明ファイル
└── .gitignore
```

## セットアップ手順

### 1. プロジェクトフォルダへ移動

```bash
cd lia_phase1_openrouter
```

### 2. 仮想環境を作成

Windows PowerShellの場合：

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS / Linuxの場合：

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. ライブラリをインストール

```bash
pip install -r requirements.txt
```

### 4. `.env` を作成

```bash
cp .env.example .env
```

Windows PowerShellで `cp` が使えない場合：

```bash
copy .env.example .env
```

### 5. OpenRouter APIキーを設定

`.env` を開き、以下を書き換えてください。

```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

例：

```env
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxx
```

## 起動方法

ターミナルを2つ開いてください。

### ターミナル1：FastAPIバックエンドを起動

```bash
uvicorn backend.main:app --reload
```

起動確認：

ブラウザで以下を開きます。

```text
http://localhost:8000
```

以下のように表示されれば成功です。

```json
{"status":"ok","message":"LiA backend is running."}
```

### ターミナル2：Streamlitフロントエンドを起動

```bash
streamlit run frontend/app.py
```

ブラウザで以下が開きます。

```text
http://localhost:8501
```

## OpenRouterのモデル変更

無料モデルは変更されることがあります。
エラーが出た場合は、OpenRouterで利用可能な無料モデルを確認し、`.env` の以下を書き換えてください。

```env
OPENAI_MODEL=openai/gpt-oss-20b:free
```

例：

```env
OPENAI_MODEL=meta-llama/llama-3.3-70b-instruct:free
```

## API仕様

### POST `/chat`

ユーザーのメッセージを受け取り、AIの返答を返します。

Request:

```json
{
  "message": "今日のタスクを整理して",
  "session_id": "abc123"
}
```

Response:

```json
{
  "reply": "今日のタスクを優先度順に整理します。",
  "session_id": "abc123"
}
```

### DELETE `/chat/{session_id}`

指定したセッションの会話履歴を削除します。

## SQLiteテーブル

```sql
CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Phase1の範囲

実装するもの：

- チャットUI
- LLM応答生成
- 会話履歴保存
- セッション管理
- エラー表示
- OpenRouter API対応

実装しないもの：

- Gmail送信
- Google Calendar操作
- YouTube操作
- レストラン予約
- 商品購入
- PCファイル自動整理
- 音声会話

## Phase2以降の候補

- Gmail下書き作成
- Google Calendar予定確認
- AIニュース自動要約
- PCファイル整理
- YouTube運営補助
- マルチエージェント化
- 音声対話

## 初心者向けメモ

### FastAPIとは

PythonでAPIサーバーを作るためのフレームワークです。
このアプリでは、Streamlitから送られたメッセージを受け取り、OpenRouter APIに渡して返答を作ります。

### Streamlitとは

Pythonだけで簡単にWeb画面を作れるライブラリです。
このアプリでは、チャット画面を担当します。

### SQLiteとは

ファイル1つで使える軽量データベースです。
このアプリでは、会話履歴を `data/lia.db` に保存します。

### OpenRouterとは

複数のAIモデルを1つのAPI形式で利用できるサービスです。
OpenAI互換APIに対応しているため、OpenAI SDKから利用できます。

## よくあるエラー

### `OPENROUTER_API_KEY is not set`

`.env` にAPIキーが設定されていません。
`.env.example` をコピーして `.env` を作成し、APIキーを入れてください。

### `Connection refused`

FastAPIバックエンドが起動していない可能性があります。
先に以下を実行してください。

```bash
uvicorn backend.main:app --reload
```

### モデルが使えないエラー

OpenRouterの無料モデル名が変更された可能性があります。
`.env` の `OPENAI_MODEL` を別の無料モデルに変更してください。
