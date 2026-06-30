# Phase 5 — YouTube 運営支援

**状態:** 📅 予定  
**前提:** Phase 4 完了

---

## 概要

YouTube チャンネルの運営業務を AI が補助する。  
ネタ出しから台本作成、サムネイル案の提示、コメント返信、投稿管理まで、クリエイターの負担を大幅に削減する。  
将来的には **動画制作まで自動化** することを目指す。

---

## 実装機能

| 機能 | 詳細 | 自動化レベル |
|---|---|---|
| ネタ生成 | トレンド分析 + アイデア提案 | ✅ 自動 |
| 台本作成 | 構成 + セリフの下書き | ✅ 自動 |
| サムネイル案 | テキスト案 + 構成イメージ | ✅ 自動（画像生成は将来） |
| コメント返信 | 下書き作成 | ⚠️ 確認後に投稿 |
| 投稿管理 | スケジュール確認 + 分析レポート | ✅ 自動 |

---

## システムアーキテクチャ

```mermaid
graph TB
    User["👤 ユーザー（クリエイター）"]
    LiA["🧠 LiA"]

    subgraph YouTubeAgent["🎥 YouTubeAgent"]
        IdeaGen["💡 ネタ生成\n(LLM + トレンド)"]
        ScriptGen["📝 台本作成\n(LLM)"]
        ThumbnailGen["🖼️ サムネ案\n(LLM)"]
        CommentMgr["💬 コメント管理"]
        Analytics["📊 分析レポート"]
    end

    subgraph YouTubeAPI["YouTube Data API v3"]
        Videos["動画管理"]
        Comments["コメント"]
        Analytics2["アナリティクス"]
        Search["検索・トレンド"]
    end

    subgraph Tools["外部ツール（将来）"]
        ImageGen["🎨 画像生成AI\n(DALL-E / Midjourney)"]
        VideoGen["🎬 動画生成AI\n(将来)"]
    end

    User -->|"「次の動画のネタ考えて」"| LiA
    LiA --> IdeaGen
    LiA --> ScriptGen
    LiA --> ThumbnailGen
    LiA --> CommentMgr
    LiA --> Analytics
    IdeaGen --> Search
    CommentMgr --> Comments
    Analytics --> Analytics2
    ScriptGen --> Videos
    ThumbnailGen -.->|"将来"| ImageGen
```

---

## 主要な会話フロー

### ネタ生成フロー

```mermaid
sequenceDiagram
    actor User as 👤 ユーザー
    participant LiA as 🧠 LiA
    participant Agent as 🎥 YouTubeAgent
    participant API as YouTube API

    User->>LiA: 「今週の動画ネタを5つ考えて」
    LiA->>Agent: ネタ生成依頼
    Agent->>API: トレンドキーワード取得
    API-->>Agent: トレンドデータ
    Agent->>Agent: LLMでネタ生成
    Agent-->>LiA: ネタ候補リスト
    LiA-->>User: 5つのネタ案を提示
    User->>LiA: 「3番のネタで台本を作って」
    LiA->>Agent: 台本作成依頼
    Agent->>Agent: LLMで台本生成
    Agent-->>LiA: 台本（構成 + セリフ）
    LiA-->>User: 台本を表示
```

### コメント返信フロー

```mermaid
sequenceDiagram
    actor User as 👤 ユーザー
    participant LiA as 🧠 LiA
    participant Agent as 🎥 YouTubeAgent
    participant API as YouTube API

    User->>LiA: 「最新動画のコメントに返信して」
    LiA->>Agent: コメント取得依頼
    Agent->>API: コメント一覧取得
    API-->>Agent: コメントリスト
    Agent->>Agent: LLMで返信下書き作成
    Agent-->>LiA: 返信案一覧
    LiA-->>User: 返信案を表示\n「投稿しますか？」
    User->>LiA: 「OK」
    LiA->>API: コメント投稿
    API-->>LiA: 完了
    LiA-->>User: 「返信しました ✅」
```

---

## 台本テンプレート構成

```mermaid
flowchart LR
    Script["📝 台本構成"]
    Script --> Hook["🎣 フック（最初の15秒）\n視聴者の興味を引く"]
    Script --> Intro["📋 イントロ（30秒）\n動画の概要説明"]
    Script --> Body["📖 本編（3〜8分）\n章立てで構成"]
    Script --> CTA["📣 CTA（最後30秒）\nチャンネル登録・いいね"]
```

---

## 追加が必要なファイル構成

```
backend/
├── agents/
│   └── youtube_agent.py     # (新規) YouTube Agent
├── routers/
│   └── youtube.py           # (新規) /youtube エンドポイント
```

---

## 追加パッケージ

```
google-api-python-client    # YouTube Data API（Phase2の認証を流用）
```

---

## 動作確認チェックリスト

### 事前準備

```bash
# YouTube Data API の OAuth2 認証が完了していること（Phase2 の Google 認証基盤を流用）
# テスト用 YouTube チャンネルが存在すること

uvicorn backend.main:app --reload
streamlit run frontend/app.py
```

---

### ✅ 確認1：ネタ生成

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「AI初心者向けのYouTube動画のネタを5つ考えて」と送信 | 5つのタイトル案と概要が返る |
| 2 | 「もっとトレンドを意識したネタで」と送信 | YouTube のトレンドを加味した別のネタ案が返る |
| 3 | 「短尺（Shorts）向けのネタで」と送信 | 60秒以内で完結するテーマのネタが返る |

---

### ✅ 確認2：台本作成

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「3番のネタで台本を作って」と送信 | フック・イントロ・本編・CTAの構成で台本が生成される |
| 2 | 台本の構成を確認する | 4セクション（フック/イントロ/本編/CTA）が含まれている |
| 3 | 「もう少し親しみやすいトーンで書き直して」と送信 | トーンを変えた台本が再生成される |

---

### ✅ 確認3：サムネイル案

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「この動画のサムネのテキスト案を3つ考えて」と送信 | インパクトのあるキャッチコピー案が3つ返る |
| 2 | 「背景色や構図のイメージも提案して」と送信 | テキスト＋ビジュアルイメージの説明が返る |

---

### ✅ 確認4：コメント返信（確認必須）

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「最新動画のコメントを5件取得して」と送信 | コメント一覧（本文・ユーザー名）が表示される |
| 2 | 「コメントに返信を書いて」と送信 | 返信の下書きが表示される（まだ投稿しない） |
| 3 | 「投稿して」と送信 | **確認ダイアログが表示される** |
| 4 | 「OK」と返答する | YouTube のコメント欄に返信が投稿される |
| 5 | YouTube Studio でコメントを確認 | 投稿された返信が存在する |

> ⚠️ **重要：** 確認なしに投稿されてしまう場合は安全設計のバグです。

---

### ✅ 確認5：動画管理・分析

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「最近投稿した動画の再生数を教えて」と送信 | 直近の動画タイトルと再生回数・高評価数が返る |
| 2 | 「一番人気の動画は？」と送信 | 再生数トップの動画情報が返る |
| 3 | 「今週投稿予定の動画はある？」と送信 | スケジュール済みの動画があれば表示される |

---

## Phase6 への引き継ぎ事項

- YouTube API の OAuth2 認証は Phase2 の Google 認証基盤を流用する
- コンテンツ生成（LLM）のプロンプトテンプレート管理の仕組みを整備する
