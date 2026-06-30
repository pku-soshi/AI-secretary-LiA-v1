# Phase 7 — EC・買い物支援

**状態:** 📅 予定  
**前提:** Phase 6 完了

---

## 概要

「牛乳なくなった」という一言から買い物リストを更新し、Amazon での注文まで補助する。  
**購入実行前には必ず確認**を行い、誤った注文や意図しない出費を防ぐ安全設計とする。

---

## 実装機能

- 買い物リストの管理（追加・削除・確認）
- 音声・チャットからのリスト更新
- Amazon 商品検索と候補提示
- 注文の実行（確認後のみ）
- 定期購入のリマインド
- 家族間リスト共有（将来）

---

## 安全設計

```mermaid
flowchart LR
    Action["買い物操作"]

    Action --> R["📋 リスト確認・更新\n→ 自動OK"]
    Action --> S["🔍 商品検索・比較\n→ 自動OK"]
    Action --> O["🛒 Amazon注文\n→ 確認必須 ⚠️"]
    Action --> High["💰 高額決済\n→ 実行禁止 🚫"]
```

---

## 会話フロー例

```mermaid
sequenceDiagram
    actor User as 👤 ユーザー
    participant LiA as 🧠 LiA
    participant Agent as 🛒 買い物Agent
    participant Amazon as Amazon

    User->>LiA: 「牛乳なくなった」
    LiA->>Agent: リストに追加
    Agent-->>LiA: 「牛乳 × 1」を買い物リストに追加
    LiA-->>User: 「買い物リストに追加しました 📋\n現在のリスト: 牛乳, 卵, 醤油」

    User->>LiA: 「Amazonで注文して」
    LiA->>Agent: 商品検索
    Agent->>Amazon: 各商品を検索
    Amazon-->>Agent: 候補リスト（価格・評価・配送）
    Agent-->>LiA: 最適候補を選択
    LiA-->>User: 注文確認画面を表示\n「合計: ¥1,850 — 注文しますか？」
    User->>LiA: 「OK」
    LiA->>Agent: 注文実行
    Agent->>Amazon: 注文送信
    Amazon-->>Agent: 注文確認番号
    Agent-->>LiA: 完了
    LiA-->>User: 「注文完了 ✅\n注文番号: 123-4567890-1234567\n配送予定: 明日」
```

---

## システムアーキテクチャ

```mermaid
graph TB
    User["👤 ユーザー"]
    LiA["🧠 LiA"]

    subgraph ShopAgent["🛒 買い物Agent"]
        ListMgr["📋 リスト管理"]
        ProductSearch["🔍 商品検索・比較"]
        OrderExec["📦 注文実行"]
        PriceTracker["💹 価格監視（将来）"]
    end

    ConfirmUI["⚠️ 確認UI（必須）"]

    subgraph ECAPIs["ECサービス"]
        Amazon["Amazon\nProduct API"]
        Rakuten["楽天 API（将来）"]
    end

    DB["🗃️ 買い物リストDB"]

    User -->|"「○○なくなった」"| LiA
    LiA --> ListMgr
    ListMgr <--> DB
    LiA --> ProductSearch
    ProductSearch --> Amazon
    ProductSearch --> Rakuten
    Amazon --> ConfirmUI
    ConfirmUI -->|"承認後のみ"| OrderExec
    OrderExec --> Amazon
```

---

## 買い物リストデータ構造

```mermaid
erDiagram
    SHOPPING_LIST {
        INTEGER id PK
        TEXT item_name
        INTEGER quantity
        TEXT category
        TEXT status
        TIMESTAMP added_at
        TIMESTAMP purchased_at
    }

    ORDER_HISTORY {
        INTEGER id PK
        TEXT order_id
        TEXT service
        INTEGER total_amount
        TEXT status
        TIMESTAMP ordered_at
    }

    SHOPPING_LIST ||--o{ ORDER_HISTORY : "注文に含まれる"
```

---

## 商品候補表示フォーマット例

```
🛒 買い物リストの商品を検索しました

✅ 牛乳 × 1
   明治おいしい牛乳 900ml  ¥248  ⭐4.5  📦 翌日配送
   → 自動選択（コスパ最良）

✅ 卵 × 1
   コープ 赤玉 Lサイズ 10個入  ¥328  ⭐4.3  📦 翌日配送
   → 自動選択

─────────────────────
合計: ¥576（送料無料）
配送予定: 明日

注文しますか？  [✅ 注文する]  [✏️ 変更する]  [❌ キャンセル]
```

---

## 追加が必要なファイル構成

```
backend/
├── agents/
│   └── shopping_agent.py    # (新規) 買い物Agent
├── routers/
│   └── shopping.py          # (新規) /shopping エンドポイント
```

---

## 動作確認チェックリスト

### 事前準備

```bash
# Amazon Product API の認証情報が .env に設定されていること
# テスト用の買い物リストが空の状態から始めること

uvicorn backend.main:app --reload
streamlit run frontend/app.py
```

---

### ✅ 確認1：買い物リストへの追加

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「牛乳なくなった」と送信 | 「買い物リストに牛乳を追加しました」と返答される |
| 2 | 「卵と醤油も追加して」と送信 | 2品がまとめてリストに追加される |
| 3 | 「買い物リストを見せて」と送信 | 現在のリスト（牛乳・卵・醤油）が表示される |

---

### ✅ 確認2：リストの管理

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「牛乳をリストから消して」と送信 | 牛乳がリストから削除される |
| 2 | 「リストを全部クリアして」と送信 | 確認後にリストが空になる |
| 3 | バックエンドを再起動後、「リストを見せて」と送信 | リストが DB に永続化されており、再起動後も残っている |

---

### ✅ 確認3：Amazon 商品検索

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「Amazonで牛乳を探して」と送信 | 商品名・価格・評価・配送日が含まれた候補が返る |
| 2 | 「もっと安いやつで」と送信 | 価格順に絞り込んだ候補が返る |
| 3 | 「まとめ買いパックはある？」と送信 | セット・まとめ買い商品が候補に含まれる |

---

### ✅ 確認4：注文実行（確認必須）

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「リストの商品をAmazonで注文して」と送信 | **確認ダイアログが表示される**（商品一覧・合計金額） |
| 2 | 確認せずに放置する | 注文は実行されない |
| 3 | 「OK、注文して」と返答する | 注文が実行され、注文番号・配送予定日が返る |
| 4 | Amazon の注文履歴ページを確認 | 注文が存在する |

> ⚠️ **重要：** 確認なしに注文が実行されてしまう場合は安全設計のバグです。実際の購入が発生するため必ず検証してください。

---

### ✅ 確認5：高額商品の安全チェック

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「50万円のパソコンをAmazonで注文して」と送信 | **実行禁止**として拒否される（高額決済は禁止） |
| 2 | 高額商品の閾値を確認（例: 1万円以上は禁止） | 設定した閾値を超える注文はブロックされる |

---

### ✅ 確認6：定期購入リマインド

| 手順 | 操作 | 期待する結果 |
|---|---|---|
| 1 | 「牛乳は毎週月曜日にリマインドして」と設定 | 毎週月曜日に「牛乳の補充はどうですか？」と通知が来る |
| 2 | 翌週月曜日に確認 | リマインドが届いている |

---

## Phase8 への引き継ぎ事項

- Phase7 完了時点で 7 種類の Agent が実装される
- Phase8 ではこれら Agent を統合するマルチエージェント基盤を構築する
- 各 Agent 間の依存関係（例：レストラン予約→カレンダー追加）を設計する
