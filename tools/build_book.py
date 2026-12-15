#!/usr/bin/env python3
"""book/ の Markdown から、見開きの本のページ site/index.html を組み立てる。

usage: python3 tools/build_book.py

入力
  book/cover.md        表紙（先頭の front matter に title・subtitle・kick・date・summary）
  book/chapters/*.md   章。ファイル名の順に並ぶ。front matter の label で「第N章」以外の名前（付録など）にできる
  book/references.md   参考文献。1 行 1 件「- key: 書誌（IEEE 形式） | URL」
出力
  site/index.html      template/book.html の差し込み位置に、表紙・目次・章・参考文献を入れたもの

章の Markdown で使える書き方（それ以外の行は段落）
  # 章の題             1 ファイルに 1 つ
  > 章の要旨           章の扉の下に 1 段落で出す
  ## 節の題            N.M の番号が付く。章の扉の「この章の節」に並ぶ
  ### 小見出し         節の中のまとまり（番号付きの囲み）
  #### 見出し          小さい見出し
  - 項目 / 1. 項目     箇条書き（2 字下げで入れ子）
  | 表 |               Markdown の表。直前の行が「表: 説明」なら表題になる
  ![説明](figures/a.png)  図。site/figures/ に置いた画像を参照する
  :::box 題            囲み（::: で閉じる）
  <svg …> や <div …>    行頭が < の行は HTML としてそのまま入れる（空行まで）
  [@key] [@key, p. 3]  参考文献の引用。初めて引用された順に番号を振る
  **太字** `コード`
"""
import re, os, html, glob

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
esc = lambda s: html.escape(s, quote=False)


def front(text):
    """先頭の --- で囲んだ key: value を読む。戻り値は (辞書, 本文)"""
    m = re.match(r'---\n(.*?)\n---\n', text, re.S)
    if not m:
        return {}, text
    meta = dict(l.split(':', 1) for l in m.group(1).splitlines() if ':' in l)
    return {k.strip(): v.strip() for k, v in meta.items()}, text[m.end():]


# ---- 参考文献
REFS = {}      # key -> (書誌, URL)
for l in open(R + '/book/references.md', encoding='utf-8'):
    m = re.match(r'-\s*([\w.:-]+)\s*:\s*(.+?)(?:\s*\|\s*(\S+))?\s*$', l)
    if m:
        REFS[m.group(1)] = (m.group(2), m.group(3))
ORDER = []     # 引用された順の key


def cite(m):
    key, loc = m.group(1), (m.group(2) or '').strip()
    if key not in REFS:
        raise SystemExit(f'references.md にない引用：[@{key}]')
    first = key not in ORDER
    if first:
        ORDER.append(key)
    n = ORDER.index(key) + 1
    idattr = f' id="cite-{n}"' if first else ''
    return f'<a{idattr} class="ref" href="#ref-{n}" data-n="{n}">[{n}{", " + esc(loc) if loc else ""}]</a>'


def inline(s):
    out = []
    for part in re.split(r'(`[^`]+`)', s):
        if part.startswith('`') and part.endswith('`') and len(part) > 1:
            out.append('<code>' + esc(part[1:-1]) + '</code>'); continue
        t = esc(part)
        t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
        t = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
        t = re.sub(r'\[@([\w.:-]+)(?:,([^\]]*))?\]', cite, t)
        out.append(t)
    return ''.join(out)


FIG = [0]; TAB = [0]


def lists(lines):
    """2 字下げの入れ子に対応した箇条書き"""
    html_, stack = [], []
    for l in lines:
        ind = (len(l) - len(l.lstrip())) // 2
        m = re.match(r'\s*(?:([-*])|(\d+)\.)\s+(.*)', l)
        tag = 'ul' if m.group(1) else 'ol'
        while len(stack) > ind + 1:
            html_.append(f'</li></{stack.pop()}>')
        if len(stack) == ind + 1 and stack[-1] != tag:
            html_.append(f'</li></{stack.pop()}>')
        if len(stack) < ind + 1:
            html_.append(f'<{tag} class="bl">'); stack.append(tag)
        else:
            html_.append('</li>')
        html_.append('<li>' + inline(m.group(3)))
    while stack:
        html_.append(f'</li></{stack.pop()}>')
    return ''.join(html_).replace('<ul class="bl"></li>', '<ul class="bl">').replace('<ol class="bl"></li>', '<ol class="bl">')


def table(lines, title):
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in lines]
    rows = [r for r in rows if not all(re.fullmatch(r':?-{2,}:?', c) for c in r)]
    TAB[0] += 1
    th = ''.join(f'<th>{inline(c)}</th>' for c in rows[0])
    tb = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in rows[1:])
    cap = f'<p class="cap top"><b>表{TAB[0]}</b>{inline(title)}</p>' if title else ''
    return f'<figure class="tb">{cap}<div class="scroll"><table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div></figure>'


def blocks(lines):
    """節の本文（## より下）を HTML にする"""
    out, i, ob = [], 0, 0
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1; continue
        if l.startswith('### '):
            if ob: out.append('</section>')
            ob += 1
            out.append(f'<section class="ob"><h4><span class="on">{ob}</span>{inline(l[4:])}</h4>'); i += 1; continue
        if l.startswith('#### '):
            out.append(f'<p class="sh3">{inline(l[5:])}</p>'); i += 1; continue
        if l.startswith(':::box'):
            j = i + 1
            while j < len(lines) and lines[j].strip() != ':::':
                j += 1
            out.append(f'<aside class="pt2"><p class="bh">{inline(l[6:].strip())}</p>{blocks(lines[i+1:j])}</aside>')
            i = j + 1; continue
        if l.startswith('<'):
            j = i
            while j < len(lines) and lines[j].strip():
                j += 1
            out.append('\n'.join(lines[i:j])); i = j; continue
        m = re.match(r'!\[(.*?)\]\((.+?)\)\s*$', l)
        if m:
            FIG[0] += 1
            out.append(f'<figure class="il"><img src="{html.escape(m.group(2))}" alt="{html.escape(m.group(1))}" loading="lazy">'
                       f'<p class="cap"><b>図{FIG[0]}</b>{inline(m.group(1))}</p></figure>'); i += 1; continue
        if re.match(r'\s*(?:[-*]|\d+\.)\s', l):
            j = i
            while j < len(lines) and re.match(r'\s*(?:[-*]|\d+\.)\s', lines[j]):
                j += 1
            out.append(lists(lines[i:j])); i = j; continue
        if l.startswith('表:') or l.startswith('表：'):
            if i + 1 < len(lines) and lines[i + 1].lstrip().startswith('|'):
                j = i + 1
                while j < len(lines) and lines[j].lstrip().startswith('|'):
                    j += 1
                out.append(table(lines[i+1:j], l[2:].strip())); i = j; continue
        if l.lstrip().startswith('|'):
            j = i
            while j < len(lines) and lines[j].lstrip().startswith('|'):
                j += 1
            out.append(table(lines[i:j], '')); i = j; continue
        j = i       # 段落：空行・見出し・別の種類の行まで
        while j < len(lines) and lines[j].strip() and not re.match(r'(#{3,4} |:::|<|!\[|\s*(?:[-*]|\d+\.)\s|\s*\|)', lines[j]):
            j += 1
        out.append('<p>' + inline(' '.join(x.strip() for x in lines[i:max(j, i + 1)])) + '</p>'); i = max(j, i + 1)
    if ob:
        out.append('</section>')
    return '\n'.join(out)


# ---- 章
files = sorted(glob.glob(R + '/book/chapters/*.md'))
chapters, toc, cn = [], [], 0
for k, f in enumerate(files):
    meta, body = front(open(f, encoding='utf-8').read())
    lines = body.splitlines()
    title = next((l[2:].strip() for l in lines if l.startswith('# ')), os.path.basename(f))
    lead = ' '.join(l[1:].strip() for l in lines if l.startswith('>'))
    label = meta.get('label')
    if not label:
        cn += 1
    no = meta.get('no', str(cn) if not label else label[:1])
    lbl = label or f'第{cn}章'
    cid = f'ch-{k + 1}'
    # 節に分ける
    secs, cur = [], None
    for l in lines:
        if l.startswith('# ') or l.startswith('>'):
            continue
        if l.startswith('## '):
            cur = [l[3:].strip(), []]; secs.append(cur)
        elif cur:
            cur[1].append(l)
    syl, arts, tsec = [], [], []
    for m, (st, sl) in enumerate(secs, 1):
        sid = f'{k + 1}-{m}'
        num = f'{no}.{m}'
        subs = [inline(x[4:]) for x in sl if x.startswith('### ')]
        syl.append(f'<div class="sy"><h5><span class="num">{num}</span><a href="#s-{sid}" data-go="{sid}" style="text-decoration:none">{inline(st)}</a></h5>'
                   + (f'<ul>{"".join(f"<li>{s}</li>" for s in subs)}</ul>' if subs else '') + '</div>')
        arts.append(f'<article class="node" id="s-{sid}" data-s="{sid}" tabindex="-1">\n<h3><span class="num">{num}</span>{inline(st)}</h3>\n<div class="tx">\n{blocks(sl)}\n</div>\n</article>')
        tsec.append(f'<span class="tsec" data-go="{sid}" tabindex="0" role="link">{num} {inline(st)}</span>')
    nxt = ''
    if k + 1 < len(files):
        nm, nb = front(open(files[k + 1], encoding='utf-8').read())
        nt = next((l[2:].strip() for l in nb.splitlines() if l.startswith('# ')), '')
        nxt = f'<small>次は{esc(nm.get("label") or f"第{cn + 1}章")}「{esc(nt)}」</small>'
    else:
        nxt = '<small>次は参考文献</small>'
    chapters.append(
        f'<section class="chapter" id="{cid}" data-cn="{esc(no)}" data-run="{esc(lbl)} {esc(title)}">\n'
        f'<header class="chap"><div class="no" aria-hidden="true"><span>{esc(no)}</span></div><p class="lbl">{esc(lbl)}</p><h2>{inline(title)}</h2></header>\n'
        + (f'<p class="lead2">{inline(lead)}</p>\n' if lead else '')
        + (f'<div class="syl"><p class="sh"><svg class="ic" aria-hidden="true"><use href="#i-book"/></svg>この章の節</p>{"".join(syl)}</div>\n' if syl else '')
        + '\n'.join(arts)
        + f'\n<p class="chend" aria-hidden="true"><span>{esc(lbl)} おわり</span>{nxt}</p>\n</section>')
    toc.append(f'<li><span class="cn">{esc(no)}</span><div><a href="#{cid}"><b>{inline(title)}</b></a><small>{"　".join(tsec)}</small></div></li>')

# ---- 表紙・目次・参考文献
cm, cbody = front(open(R + '/book/cover.md', encoding='utf-8').read())
T = cm.get('title', '研究計画')
hero = (f'<header class="band hero" id="top" data-run="表紙"><div class="wrap"><div class="hgrid"><div>\n'
        f'<p class="kick">{esc(cm.get("kick", "研究計画"))}</p>\n<h1>{esc(T)}</h1>\n'
        + (f'<p class="sub">{esc(cm["subtitle"])}</p>\n' if cm.get('subtitle') else '')
        + f'<p class="meta"><span><b>{esc(cm.get("date", ""))}</b></span></p>\n'
        + (f'<div class="lead2">{blocks(cbody.strip().splitlines())}</div>' if cbody.strip() else '')
        + '</div></div></div></header>\n')
toc.append('<li><span class="cn">文</span><div><a href="#refs"><b>参考文献</b></a></div></li>')
tochtml = f'<nav class="toc" id="toc" aria-label="目次" data-run="目次"><p>目次</p><ol id="toclist">{"".join(toc)}</ol></nav>\n'
refs = []
for n, key in enumerate(ORDER, 1):
    text, url = REFS[key]
    link = f' <a class="rl" href="{html.escape(url)}" target="_blank" rel="noopener">リンク</a>' if url else ''
    refs.append(f'<li id="ref-{n}">{esc(text)}{link} <a class="rb" href="#cite-{n}" aria-label="本文の最初の引用に戻る" title="本文に戻る">↩</a></li>')
unused = [k for k in REFS if k not in ORDER]
footer = (f'<footer class="band src" id="refs" data-run="参考文献"><div class="wrap">\n<h3>参考文献</h3>\n<ol id="reflist">\n'
          + '\n'.join(refs) + '\n</ol>\n</div></footer>\n')

content = hero + tochtml + '<div id="chapters">\n' + '\n\n'.join(chapters) + '\n</div>\n\n' + footer
shell = open(R + '/template/book.html', encoding='utf-8').read()
out = (shell.replace('<!--CONTENT-->', content).replace('<!--TITLE-->', esc(T))
       .replace('<!--TITLE_HTML-->', esc(T)).replace('<!--SUMMARY-->', html.escape(cm.get('summary', T))))
os.makedirs(R + '/site', exist_ok=True)
open(R + '/site/index.html', 'w', encoding='utf-8').write(out)
print(f'site/index.html：{len(files)} 章、図 {FIG[0]}、表 {TAB[0]}、引用した文献 {len(ORDER)} 件'
      + (f'（references.md にあって引用していない文献：{", ".join(unused)}）' if unused else ''))
