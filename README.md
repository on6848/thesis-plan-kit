# thesis-plan-kit

研究計画を見開きの本に、引用論文を原文と和訳の対訳ノートにまとめる Claude Code 用のひな形である。

![見開きの本の画面。左に第1章の扉と「この章の節」、右に図・表・囲みと引用番号が組まれている](docs/book-chapter.png)

## 概要

- **課題**：研究計画の文書と、引用した論文の読解メモは、別々のファイルに分かれやすい。英語の論文は原文と訳を行き来して読む必要があり、計画の本文から引用元の記述を確かめるまでに手間がかかる。
- **作ったもの**：研究計画を章・節・図・表・引用番号つきの見開きの本（`site/index.html`）で読み、引用した論文を原論文のページ画像と全訳を左右に並べた論文ノート（`site/reader.html`）で読む。論文ノートには、ペン・蛍光ペン・ふせんで書き込める。claude.ai の artifact として公開すると、ふせんに「@claude」と書いた段落の補足説明や、要約ペンでなぞった文の箇条書きの要約を Claude が書く。
- **工夫した点**：論文の取り込みを、Claude の判断が必要な工程（和訳、参考文献の一覧、図の範囲の指定）と、スクリプトで決まる工程（ページ画像と本文の抽出、図の切り出し、和訳の結合）に分けた。和訳は 10 ページ以下の区間ごとにサブエージェントへ依頼し、区間 2 以降は前の区間の訳語に合わせる。本文中の引用ラベルは PDF の単語の位置から座標を求め、ページ画像の上で参考文献に結び付ける。研究の中身は含めず、外枠（組版、取り込みの手順、Claude のスキル）のみを公開している。
- **規模・成果**：Claude Code のスキル3種（取り込み・執筆・公開）と、取り込みと組み立てのスクリプト7本から構成されている。同梱の見本の論文（CC BY 4.0、4 ページ）では、和訳 60 ブロック、切り出した図 2 枚、参考文献 11 件、訳語 12 語を論文ノートに載せている。

## 使った技術

```mermaid
flowchart TB
  pdf["論文の PDF"]
  subgraph pc["手元の PC"]
    pop["poppler-utils<br>ページ画像・本文<br>単語の位置"]
    sub["Claude のサブエージェント<br>和訳"]
    py["Python 3・Pillow<br>図の切り出し・和訳の結合"]
    cc["Claude Code のスキル<br>本の執筆"]
    book["build_book.py<br>Python 3"]
    pop --> sub --> py
    pop --> py
    cc -- "Markdown" --> book
  end
  subgraph br["ブラウザ（HTML・CSS・JavaScript）"]
    reader["論文ノート<br>KaTeX"]
    page["見開きの本"]
    ls[("localStorage<br>書き込み")]
    reader <--> ls
  end
  art["claude.ai の artifact<br>window.claude<br>データベース"]
  pdf --> pop
  py --> reader
  book --> page
  reader & page -- "公開" --> art
```

| 技術 | 用途 |
| --- | --- |
| Claude Code のスキル（`.claude/skills/`） | 論文の取り込み、本の執筆、公開の手順を Claude に実行させる |
| Claude のサブエージェント | 区間ごとの論文の和訳 |
| Python 3・Pillow | PDF からのページ画像と本文の抽出、図の切り出し、和訳の結合、本の組み立て |
| poppler-utils（`pdftoppm`・`pdftotext`・`pdftohtml`） | PDF のページ画像、ページごとの本文、単語の位置の取得 |
| HTML・CSS・JavaScript | 見開きの本と論文ノートの画面、書き込み（localStorage に保存） |
| KaTeX | 論文ノートの数式の表示 |
| claude.ai の artifact（`window.claude`） | 公開したページでの Claude の補足説明・要約、データベース |

## 15 秒で見る全機能

本の見開き・目次・引用から、論文ノートの対訳・図の切り出し・書き込み・一覧のタブまで、11 の機能を字幕つきで順に見せる。

![全機能の 15 秒の紹介。字幕で 1/11〜11/11 の機能名を出す](docs/features-15s.gif)

高画質の動画：[docs/features-15s.mp4](docs/features-15s.mp4)

## 論文ノートの画面

![論文ノートの画面。左に文献の一覧、中央に原論文のページ画像、右に和訳と、原論文から切り出した図と説明文の和訳が並ぶ](docs/reader.png)

## 操作の様子

本の見開きをめくり、「論文」ボタンから論文ノートを開いて、和訳を読み、引用番号から参考文献を出し、蛍光ペン・要約ペン・ふせんで書き込み、訳語と参考文献のタブを見るまでの操作を録画した（1.5 倍速）。

![操作の録画。本から論文ノートを開き、和訳を読み、蛍光ペン・要約ペン・ふせんで書き込む](docs/demo.gif)

高画質の動画：[docs/demo.mp4](docs/demo.mp4)

画面と動画に映っている論文は、このひな形の取り込み手順（ingest-papers スキル）で取り込んだ見本である。和訳は Claude のサブエージェントが行った。見本の論文の出典は以下のとおりであり、CC BY 4.0 で公開されている。

F. J. Postigo-Capellán, J. M. Alcalde-Llergo, A. Sánchez-Raya, C. Pérez-Dueñas, and E. Yeguas-Bolívar, "Integrating Agentic AI and Spatial Computing for Adaptive Neurodevelopmental VR Therapy," arXiv:2612.21143, 2026.（[arXiv](https://arxiv.org/abs/2612.21143)、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）

## 使い方

```mermaid
flowchart LR
  A["research.md<br>題目・分野・問い"] --> C
  B["papers.md<br>取り込む論文"] --> C["Claude Code<br>ingest-papers"]
  C --> D["論文ノート<br>site/reader.html"]
  A --> E["Claude Code<br>write-book"]
  D --> E
  E --> F["本<br>site/index.html"]
  D --> G["Claude Code<br>publish-book"]
  F --> G
  G --> H["claude.ai の artifact"]
```

1. このリポジトリを複製する（GitHub の「Use this template」か `git clone`）。
2. `research.md` に題目・分野・読み手・研究の問いを書く。
3. `papers.md` に取り込む論文を書く。公開の PDF がない論文は、PDF を `papers/inbox/<論文 id>.pdf` に置く。
4. リポジトリのフォルダで Claude Code を起動し、順に頼む。
   - 「papers.md の論文を取り込んで」→ 論文ノートに載る。
   - 「research.md と論文から本を作って」→ 章立ての案が出るので、決めると本ができる。
   - 「公開して」→ claude.ai の artifact になる（Claude Desktop の claude-artifacts の MCP が要る）。
5. 手元で確かめるときは `cd site && python3 -m http.server 8000` を実行し、`http://localhost:8000/` を開く。

## 必要なもの

- Claude Code
- Python 3 と Pillow（`pip install pillow`）
- poppler-utils（`pdfinfo`・`pdftoppm`・`pdftotext`・`pdftohtml`）
- 公開する場合：Claude Desktop（claude-artifacts の MCP）

## 構成

| 場所 | 中身 | 書く人 |
|---|---|---|
| `research.md` `papers.md` `glossary.md` | 研究の設定、取り込む論文、訳語 | 利用者 |
| `book/` | 本の原稿（Markdown）。書き方は `tools/build_book.py` の先頭にある | Claude（利用者が直してもよい） |
| `.claude/skills/` | 取り込み・執筆・公開の手順と、本の規則（`write-book/rules.md`） | 利用者が規則を足す |
| `tools/` | 取り込みと組み立てのスクリプト | — |
| `template/book.html` | 本の外枠（見た目と見開きの組版） | — |
| `site/` | 公開するページ | スクリプトが書く |
| `work/` | 取り込みの途中のファイル | スクリプトが書く |

## 著作物の扱い

論文の PDF・ページ画像・和訳は、利用者個人の学習のためのものである。`.gitignore` で `papers/inbox/`・`work/`・`site/papers/<論文 id>/` を除外しているため、自分の研究を公開のリポジトリに push しても、論文のデータは含まれない。公開した artifact を他人と共有する場合は、各論文の利用条件を確かめる必要がある。

## 制限

- 本の数式は表示されない（論文ノートの数式は KaTeX で表示される）。
- 論文ノートの Claude の機能とデータベースは、claude.ai の artifact で開いたときのみ動く。手元のサーバーで開くと、書き込みは端末のブラウザ（localStorage）にのみ保存される。
- 引用のネットワーク（論文の関係の図）と参考文献の要約は、ひな形の取り込み手順に含まれていない。
