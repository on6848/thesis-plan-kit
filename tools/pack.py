#!/usr/bin/env python3
"""usage: python3 tools/pack.py
work/<id>/ の和訳済みの論文（tr.json がある論文）を、論文ノート（site/reader.html）が読む形で site/papers/ に書く。

- 論文の一覧 site/papers/index.json は、各論文の work/<id>/meta.json（{"by": "Smith ほか（2020）", "folder": "手法", "book": 1}）から作る。
- ページ画像は 10 ページずつ 1 つのファイル（pp-K.json：{ページ番号: data URI}）に、図は論文ごとに fig/pack.json にまとめる。
  claude.ai の artifact は 1 つの版に 512 ファイル・合計 256 MiB までしか持てないため。ページ画像は画質 60 で圧縮し直す。
- site/papers/config.json（分野・読み手・本の名前）は research.md から Claude が書く。このスクリプトは触らない。"""
import os, json, shutil, glob, base64, io
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, S = R + '/work', R + '/site/papers'


def jpg60(f):
    o = io.BytesIO(); Image.open(f).convert('RGB').save(o, 'JPEG', quality=60, optimize=True, progressive=True); return o.getvalue()


idx = []
for src in sorted(glob.glob(W + '/*/tr.json')):
    pid = os.path.basename(os.path.dirname(src)); d = os.path.dirname(src); o = f'{S}/{pid}'
    t = json.load(open(src, encoding='utf-8'))
    meta = json.load(open(d + '/meta.json', encoding='utf-8')) if os.path.exists(d + '/meta.json') else {}
    shutil.rmtree(o, ignore_errors=True); os.makedirs(o + '/fig')
    pp = {}
    for n in range(1, t['pages'] + 1):
        pp.setdefault((n - 1) // 10, {})[n] = 'data:image/jpeg;base64,' + base64.b64encode(jpg60(f'{d}/p-{n:02}.jpg')).decode()
    for k, v in pp.items():
        json.dump(v, open(f'{o}/pp-{k}.json', 'w'))
    for n in ('tr.json', 'refs.json', 'words.json', 'ex.json'):
        if os.path.exists(f'{d}/{n}'): shutil.copy(f'{d}/{n}', f'{o}/{n}')
    for n in ('figs.json', 'inline.json'):
        if os.path.exists(f'{d}/fig/{n}'): shutil.copy(f'{d}/fig/{n}', f'{o}/fig/{n}')
    json.dump({os.path.basename(f): 'data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
               for f in sorted(glob.glob(d + '/fig/*.png'))}, open(o + '/fig/pack.json', 'w'))
    idx.append({'id': pid, 'label': t['title'], 'by': meta.get('by', ''), 'title': t['title'], 'venue': t.get('venue'),
                'book': meta.get('book', 1), 'folder': meta.get('folder', '未分類')})
    print(pid, 'pages', t['pages'], 'figs', len(glob.glob(d + '/fig/*.png')))
os.makedirs(S, exist_ok=True)
json.dump(idx, open(S + '/index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
n = sum(len(fs) for _, _, fs in os.walk(R + '/site'))
mb = sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(R + '/site') for f in fs) / 2**20
print(f'論文 {len(idx)} 件。site/ のファイル数 {n}（上限 512）、合計 {mb:.1f} MiB（上限 256）')
