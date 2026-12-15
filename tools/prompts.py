#!/usr/bin/env python3
"""usage: python3 tools/prompts.py <論文 id> [本文の最後のページ]
和訳の依頼文 work/<id>/translate-cK.md を、10 ページ以下の区間ごとに作る。
本文の最後のページを渡すと、そのページまでを訳す（参考文献より後の付録を訳さない場合）。
読み手と分野は site/papers/config.json の reader と field から入れる。"""
import sys, os, re, json, subprocess, math

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pid = sys.argv[1]; D = f'{R}/work/{pid}'
T = open(R + '/.claude/skills/ingest-papers/translate-prompt.md', encoding='utf-8').read()
cfg = json.load(open(R + '/site/papers/config.json', encoding='utf-8'))
pages = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', D + '/paper.pdf'], capture_output=True, text=True).stdout).group(1))
n = int(sys.argv[2]) if len(sys.argv) > 2 else pages
k_all = math.ceil(n / 10); size = math.ceil(n / k_all)
ch = [(a, min(a + size - 1, n)) for a in range(1, n + 1, size)]
for k, (a, b) in enumerate(ch, 1):
    one = len(ch) == 1
    rng = (f'論文の全体（{a}〜{b} ページ）。' if one else
           f'論文は {n} ページあり、{len(ch)} つの区間に分けて訳す。今回は **{a}〜{b} ページ**（{k} 番目の区間）。\n'
           f'- 担当は、{a}〜{b} ページで**始まる**段落・見出し・説明文。{b} ページで始まり次のページへ続く段落は、最後まで訳す（次のページを読んでよい）。\n'
           + (f'- {a} ページの冒頭にある、前のページから続いている段落の後半は、前の区間の担当なので訳さない。\n' if k > 1 else '')
           + ('- 題・著者・所属・概要は今回の担当。\n' if k == 1 else '- 題・著者などの冒頭の部分は前の区間で訳してあるので、`title`・`title_ja`・`authors`・`venue` は前の区間の値を写し、`blocks` には入れない。\n'))
    if n < pages:
        rng += f'- {n} ページより後（参考文献の一覧と付録）は訳さない。\n'
    prev = '' if k == 1 else f'- `tr-c{k-1}.json`' + ('（と、それ以前の `tr-c*.json`）' if k > 2 else '') + '：前の区間の和訳。**同じ語には同じ訳語を使う**（`terms` と本文を読んで合わせる）。文体もそろえる。'
    t = (T.replace('{RANGE_NOTE}', '全体' if one else f'{a}〜{b} ページ').replace('{N}', str(pages)).replace('{PREV_NOTE}', prev)
         .replace('{RANGE}', rng).replace('{OUT}', f'tr-c{k}.json').replace('{ID}', pid)
         .replace('{READER}', cfg.get('reader', '大学院生')).replace('{FIELD}', cfg.get('field', '論文')))
    open(f'{D}/translate-c{k}.md', 'w', encoding='utf-8').write(t)
    print(f'{D}/translate-c{k}.md  {a}〜{b} ページ')
