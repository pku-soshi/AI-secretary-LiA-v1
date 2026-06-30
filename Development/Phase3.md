# Phase 3 — AIニュース収集

**状態:** 📅 予定  
**前提:** Phase 2 完了

---

## 概要

毎日決まった時間に主要AI企業の最新情報を自動収集し、**「今日のAIニュース」** として要約・配信する。  
将来的には、収集した情報をもとに **ユーザー自身のAI情報サイトの記事を自動生成** することも視野に入れる。

---

## 実装機能

- 主要AI企業のニュースを毎日自動収集
- LLM による日本語要約
- 朝の決まった時間に配信（チャット or メール）
- 過去ニュースの検索
- 将来: 記事の自動生成・投稿

---

## 収集対象ソース

| 企業・媒体 | 収集方法 |
|---|---|
| OpenAI | 公式ブログ RSS / Web スクレイピング |
| Anthropic | 公式ブログ RSS |
| Google DeepMind | 公式ブログ RSS |
| AWS AI | 公式ブログ RSS |
| Microsoft AI | 公式ブログ RSS |
| The Verge AI | RSS |
| TechCrunch AI | RSS |

---

## システムアーキテクチャ

```mermaid
graph TB
    subgraph Scheduler["スケジューラー（毎朝6時）"]
        Cron["⏰ Scheduler\n(APScheduler / n8n)"]
    end

    subgraph NewsAgent["📰 ニュースAgent"]
        Crawler["🕷️ Crawler\n(RSS / スクレイピング)"]
        Summarizer["✍️ Summarizer\n(LLM要約)"]
        Storage["💾 ニュースDB"]
    end

    subgraph Sources["ニュースソース"]
        OpenAI["OpenAI Blog"]
        Anthropic["Anthropic Blog"]
        Google["Google DeepMind"]
        AWS["AWS AI Blog"]
        MS["Microsoft AI Blog"]
    end

    subgraph Delivery["配信先"]
        Chat["💬 チャット画面"]
        Mail["📧 メール（朝の要約）"]
    end

    Cron -->|"毎朝6時"| Crawler
    Crawler --> OpenAI
    Crawler --> Anthropic
    Crawler --> Google
    Crawler --> AWS
    Crawler --> MS
    Crawler -->|"記事データ"| Summarizer
    Summarizer -->|"要約テキスト"| Storage
    Storage --> Chat
    Storage --> Mail
```

---

## データフロー

```mermaid
sequenceDiagram
    participant Sched as ⏰ スケジューラー
    participant Crawler as 🕷️ Crawler
    participant LLM as 🧠 LLM
    participant DB as 💾 DB
    participant User as 👤 ユーザー

    Sched->>Crawler: 毎朝6時に実行
    Crawler->>Crawler: 各ソースから記事取得
    Crawler->>LLM: 記事リストを送信
    LLM-->>Crawler: 日本語要約（3〜5行/記事）
    Crawler->>DB: 要約記事を保存
    Note over DB: 重複チェック（URL）
    User->>DB: 「今日のAIニュースは？」
    DB-->>User: 本日の要約ニュース一覧
```

---

## ニュース要約の出力形式例

```
📰 今日のAIニュース（2026/07/01）

1. 【OpenAI】GPT-5 が発表されました
   → 推論能力が大幅に向上。コーディングとマルチモーダル対応が強化。
   🔗 https://openai.com/blog/...

2. 【Anthropic】Claude 4 の API が公開されました
   → 拡張されたコンテキスト長と改善されたツール使用能力を持つ。
   🔗 https://anthropic.com/...

3. 【Google】Gemini Ultra 2.0 がリリース
   → Google Workspace との統合が深化。企業向け機能を強化。
   🔗 https://deepmind.google/...
```

---

## データベーススキーマ追加

```mermaid
erDiagram
    NEWS_ARTICLES {
        INTEGER id PK
        TEXT url UK
        TEXT source
        TEXT title
        TEXT summary
        TEXT original_content
        DATE published_date
        TIMESTAMP collected_at
    }

    DAILY_DIGEST {
        INTEGER id PK
        DATE digest_date UK
        TEXT content
        TIMESTAMP created_at
    }
```

---

## 追加が必要なファイル構成

```
backend/
├── agents/
│   ├── news_agent.py        # (新規) ニュース収集Agent
│   └── scheduler.py         # (新規) スケジューラー管理
├── routers/
│   └── news.py              # (新規) /news エンドポイント
```

---

## 追加パッケージ

```
feedparser       # RSSパース
beautifulsoup4   # Webスクレイピング
apscheduler      # スケジューラー
httpx            # 非同期HTTP
```

---

## 動作確認チェックリスト

### 事前準備

```bash
# バックエンド・フロントエンドを起動
uvicorn backend.main:app --reload
streamlit run frontend/app.py

# 手動でニュース収集を一度実行しておく（スケジューラーを待たずに確認するため）
# 例: POST /news/collect を curl やブラウザで叩く
```

---

### ✅ 確認1：手動ニュース収集

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | `POST /news/collect` を Swagger UI (`localhost:8000/docs`) から実行 | 「収集完了：○件の記事を保存しました」のレスポンスが返る |
| 2 | 収集後すぐに同じエンドポイントを再実行 | 同じ記事が重複して保存されない（URL による重複チェック） |
| 3 | DBファイル (`data/lia.db`) を SQLite ビューアで開く | `news_articles` テーブルに記事データが存在する |

---

### ✅ 確認2：チャットからニュース取得

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「今日のAIニュースを教えて」と送信 | 本日収集したニュースの要約が3〜5件以上返る |
| 2 | 「OpenAIの最新ニュースは？」と送信 | OpenAI ソースの記事のみが絞り込まれて返る |
| 3 | 「Anthropicについて今週何かあった？」と送信 | 今週のAnthropicニュースが返る（または「今週はなし」と答える） |

---

### ✅ 確認3：要約の品質確認

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 収集された記事の要約を1件選んで確認 | 3〜5行程度の日本語要約になっている |
| 2 | 元記事のURLを開いて内容と比較 | 要約が記事の主要な内容を正しく反映している |
| 3 | 「○○について詳しく教えて」と送信 | より詳細な説明が返る |

---

### ✅ 確認4：スケジューラー動作確認

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | スケジューラーを「テスト用に5分後に実行」と設定して起動 | 5分後に自動でニュース収集が走る（ログに記録される） |
| 2 | バックエンドのログを確認 | 「ニュース収集開始」「○件収集完了」のログが出力されている |
| 3 | バックエンドを再起動してスケジューラーが再設定されるか確認 | 再起動後もスケジューラーが自動で有効になる |

---

### ✅ 確認5：エラーハンドリング

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | インターネット接続を切った状態でニュース収集を実行 | エラーログが出力され、アプリがクラッシュしない |
| 2 | ニュースが1件も収集できなかった状態で「今日のニュースは？」と聞く | 「本日はニュースが収集できませんでした」と適切に返答する |

---

## Phase4 への引き継ぎ事項

- スケジューラー（APScheduler）の仕組みは Phase4 のドキュメント整理にも応用可能
- ニュース記事のデータ管理パターンはコンテンツ系機能の参考になる
