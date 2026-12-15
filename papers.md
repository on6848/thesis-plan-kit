# 取り込む論文

Claude に「papers.md の論文を取り込んで」と頼むと、`- [ ]` の行を 1 本ずつ論文ノートに載せ、済んだ行を `- [x]` に変える。

## 書き方

- 1 行 1 本。題か DOI か arXiv の番号のどれかがあれば、Claude が PDF を探す。
- `フォルダ:` は論文ノートの一覧のフォルダになる。同じフォルダ名の論文がまとまる。
- `本:` は site/papers/config.json の books の番号。省略すると 1。
- 公開の PDF がない論文は、PDF を `papers/inbox/<論文 id>.pdf` に置いてから頼む。

## 一覧

- [ ] 題 または doi:10.xxxx/xxxxx または arXiv:2401.00000 — フォルダ: サーベイ
- [ ] 題 または doi:10.xxxx/xxxxx — フォルダ: 手法
