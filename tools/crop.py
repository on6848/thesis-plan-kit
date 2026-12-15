#!/usr/bin/env python3
"""usage: python3 tools/crop.py <論文 id>
work/<id>/fig/regions.json に書いた範囲で、paper.pdf から図・表・アルゴリズムを切り出し、
work/<id>/fig/figNN.png と figs.json を書く。

regions.json：[{"file": "fig01.png", "label": "Fig. 1", "page": 1, "x0": 12, "x1": 553, "y0": 96, "y1": 394, "span": 2}, …]
  座標は pt（PDF の左上が原点）。span は 1 段か 2 段抜きか。
  1 つの図を複数の矩形で指定したとき（file と label が同じ行を並べる）は、縦に連結する。
各範囲の中で、白以外の画素の外接矩形まで自動で詰め、PAD px の余白を付ける。"""
import io, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageChops

D = Path(__file__).resolve().parent.parent / 'work' / sys.argv[1]
PDF, HERE = D / 'paper.pdf', D / 'fig'
DPI, PAD, MAXW = 200, 8, 1600
_pages = {}


def page(n):
    if n not in _pages:
        out = subprocess.run(['pdftoppm', '-r', str(DPI), '-f', str(n), '-l', str(n), str(PDF)], check=True, capture_output=True).stdout
        _pages[n] = Image.open(io.BytesIO(out)).convert('RGB')
    return _pages[n]


def cut(p, x0, x1, y0, y1):
    s = DPI / 72
    box = [round(v * s) for v in (x0, y0, x1, y1)]
    im = page(p).crop(box)
    bb = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).convert('L').point(lambda v: 255 if v > 6 else 0).getbbox()
    assert bb, f'範囲が白紙：page {p} {x0},{x1},{y0},{y1}'
    l, t, r, b = bb
    return page(p).crop((max(box[0] + l - PAD, box[0]), max(box[1] + t - PAD, box[1]), min(box[0] + r + PAD, box[2]), min(box[1] + b + PAD, box[3])))


out, parts = [], {}
for g in json.loads((HERE / 'regions.json').read_text(encoding='utf-8')):
    parts.setdefault((g['file'], g['label'], g['page'], g.get('span', 1)), []).append(cut(g['page'], g['x0'], g['x1'], g['y0'], g['y1']))
for (f, label, p, span), ims in parts.items():
    im = ims[0]
    if len(ims) > 1:
        im = Image.new('RGB', (max(i.width for i in ims), sum(i.height for i in ims)), 'white'); y = 0
        for i in ims:
            im.paste(i, (0, y)); y += i.height
    if im.width > MAXW:
        im = im.resize((MAXW, round(im.height * MAXW / im.width)), Image.LANCZOS)
    im.save(HERE / f, optimize=True)
    out.append({'label': label, 'file': f, 'page': p, 'w': im.width, 'h': im.height, 'span': span})
    print(f, p, im.size)
assert len({d['file'] for d in out}) == len(out) == len({d['label'] for d in out}), 'file か label が重複している'
(HERE / 'figs.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
