# このリポジトリ

研究計画の本（`site/index.html`）と、原論文と和訳を並べて読む論文ノート（`site/reader.html`）を作るためのひな形である。

## 利用者が書くファイル

- `research.md`：研究の題目・分野・読み手・問い・決定事項・章立ての希望。
- `papers.md`：取り込む論文の一覧。
- `glossary.md`：訳語の資料。

## 作業とスキル

| 頼まれること | スキル |
|---|---|
| 論文を取り込む、論文ノートに追加する、追加の依頼を処理する | `.claude/skills/ingest-papers/SKILL.md` |
| 本の章を書く、直す、章立てを組み直す | `.claude/skills/write-book/SKILL.md`（規則は同じフォルダの `rules.md`） |
| 公開する | `.claude/skills/publish-book/SKILL.md` |

## 構成

- `tools/`：取り込み（prep → refs → prompts → merge → crop → pack）と本の組み立て（build_book）のスクリプト。
- `template/book.html`：本の外枠（見た目と見開きの組版のスクリプト）。本文は `book/` から差し込む。
- `book/`：本の原稿（cover.md、chapters/、references.md）。
- `work/<論文 id>/`：取り込みの途中のファイル。公開しない。
- `site/`：公開するページ。`site/papers/<論文 id>/` は論文のデータで、公開のリポジトリには push しない。

## 守ること

- 研究の事実（数値・文献の内容）は、research.md・論文の和訳・利用者の発言にあるものだけを使う。新しい数値を作らない。
- 有料の論文の PDF・ページ画像・和訳を、公開のリポジトリに push しない。
