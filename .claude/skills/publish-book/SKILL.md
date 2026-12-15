---
name: publish-book
description: 研究計画の本（site/index.html）と論文ノート（site/reader.html）を公開する。「公開して」「artifact にして」「更新を反映して」と言われたときに使う。
---

# 本と論文ノートの公開

`site/` のフォルダ全体が 1 つのウェブページになる。公開の方法は 2 つある。

| 方法 | Claude の機能（ふせん・要約ペン・追加の依頼） | 向いている場面 |
|---|---|---|
| claude.ai の artifact | 使える | 普段使い。スマートフォンでも読める |
| 手元のサーバー | 使えない（読む・書き込む機能のみ） | 公開前の確認 |

## claude.ai の artifact で公開する（Claude Desktop の claude-artifacts の MCP が要る）

1. 初回は、`site/` のファイルを `publish_files` で新しい artifact として公開する。入口は `index.html` とする。返ってきた slug を `site/papers/config.json` の `artifact` に書いておく。
2. `declare_capabilities` で、artifact に以下の 2 つの機能を宣言する。
   - `sample`：ページから Claude を呼ぶ機能。論文ノートのふせん・要約ペン・「とは？」が使う。
   - `db`：artifact のデータベース。書き込みの端末間の同期と、論文の追加の依頼（`requests`・`inbox`）が使う。
   ```json
   {"slug": "<slug>", "base_version": "<最新の版>", "capabilities": {"sample": {}, "db": {}}}
   ```
3. 2 回目以降は、変えたファイルだけを `publish_files` で公開する（`base_version` に最新の版を渡す）。公開の前に `list_files` で公開中のファイルを確かめ、手元にない変更が公開版にあれば、上書きする前に利用者に確認する。
4. 上限：1 つの版に 512 ファイル、合計 256 MiB まで。`python3 tools/pack.py` の最後の行で確かめる。

## 手元で開く

```bash
cd site && python3 -m http.server 8000
```

ブラウザで `http://localhost:8000/` を開く。ファイルを直接開く（file://）と、論文のデータを読み込めない。
