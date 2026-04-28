# Navitime Revision App + Pop Runner

このリポジトリには、既存の Streamlit 改定情報抽出アプリと、`pygame` で実装したミニゲームが含まれます。

## 必要環境

- Python 3.10 以上を推奨

## セットアップ

```bash
pip install -r requirements.txt
```

## 既存アプリの起動（現行機能）

```bash
streamlit run app.py
```

## ゲームの起動（別エントリポイント）

```bash
python -m game.main
```

## ゲーム操作

- `Space`: Jump
- `R`: Retry（Game Over 後）

## ゲーム仕様（概要）

- プレイヤーは重力の影響を受け、地面に着地判定を持ちます。
- 障害物は右から左に移動し、画面外に出ると削除されます。
- 障害物を避けて通過するたびにスコアが加算されます（右上表示）。
- `Game Over` 表示後に `R` キーでリスタートできます。
- 経過時間に応じてレベルが上がり、障害物速度アップ + 出現間隔短縮で難易度が段階的に上がります。
