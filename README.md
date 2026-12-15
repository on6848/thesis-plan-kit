# thesis-plan-kit

研究計画を「見開きで読む本」にまとめ、引用した論文を「原論文と和訳を左右に並べたノート」で読むための、Claude Code 用のひな形である。研究の中身は入っておらず、外枠（ページの見た目と組版、取り込みの手順、Claude へのスキル）のみが入っている。

![見開きの本の画面。左に第1章の扉と「この章の節」、右に図・表・囲みと引用番号が組まれている](docs/book-chapter.png)

## できること

- **研究計画の本**（`site/index.html`）：章・節・図・表・引用を、電子書籍のような見開きで組む。目次、しおり、引用番号から参考文献の表示ができる。
- **論文ノート**（`site/reader.html`）：原論文のページ画像と全訳を左右に並べる。ペン・蛍光ペン・ふせんで書き込める。claude.ai の artifact として公開すると、以下の機能も使える。
  - ふせんに「@claude」と書くと、その段落の補足説明と図説を Claude が書く。
  - 要約ペンでなぞった文を、Claude が「背景・原因・問題点／手法／成果」の箇条書きにまとめる。
  - 参考文献の「論文を一覧に追加」で、手元の Claude Code に取り込みを依頼する。
- **スキル**：論文の取り込み（PDF の入手から和訳・図の切り出しまで）、本の執筆、公開の手順を、Claude Code が `.claude/skills/` から読んで実行する。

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
