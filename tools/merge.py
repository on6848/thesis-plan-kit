# usage: python3 tools/merge.py [--body] <論文 id>…
# --body：原論文のページを、和訳のある最後のページ（本文の終わり）までにする。付録を訳さない論文で使う
# Claude が区間ごとに書いた和訳（<id>/tr-c1.json, tr-c2.json, …）を 1 つの <id>/tr.json にまとめ、
# ブロックに連番の id を振り、切り出した図（fig/figs.json の label）を説明文のブロックに対応させる
import sys,re,json,os,glob,subprocess
from PIL import Image
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'work'); KINDS={'title','meta','h1','h2','p','li','eq','cap','ack'}
def lab(s):
    m=re.match(r'\s*(Fig(?:ure)?|Table|Algorithm|Alg|Listing)\.?\s*(\d+|[IVX]+\b)',s or '',re.I)   # TABLE IV のようなローマ数字の番号も読む
    if not m: return None
    g=m.group(2).upper(); R={'I':1,'V':5,'X':10}
    v=int(g) if g.isdigit() else sum(-R[c] if R[c]<R.get(g[k+1:k+2],0) else R[c] for k,c in enumerate(g))
    return (m.group(1)[:3].lower(),v)
BODY='--body' in sys.argv
for pid in [a for a in sys.argv[1:] if a!='--body']:
    fs=sorted(glob.glob(f'{D}/{pid}/tr-c*.json'),key=lambda f:int(re.search(r'c(\d+)\.json',f).group(1)))
    if not fs: print(pid,'no parts'); continue
    parts=[json.load(open(f,encoding='utf-8')) for f in fs]; h=parts[0]; blocks=[]; terms=[]; unread=[]; seen=set()
    for k,p in enumerate(parts):
        for b in p['blocks']:
            if k>0 and b.get('kind')=='title': continue
            key=(b.get('page'),b.get('kind'),(b.get('en') or '')[:40])
            if key in seen and b.get('kind') in ('h1','h2','cap'): continue   # 区間の境目で重なった見出し・説明文
            seen.add(key); blocks.append(b)
        for t in p.get('terms',[]):
            if t.get('en') not in {x['en'] for x in terms}: terms.append(t)
        unread+=p.get('unreadable',[])
    bad=[]
    for i,b in enumerate(blocks,1):
        b['id']=f'b{i:03}'
        if b.get('kind') not in KINDS: bad.append((b['id'],'kind',b.get('kind')))
        if not (b.get('ja') or '').strip(): bad.append((b['id'],'empty'))
        if len(re.findall(r'(?<!\\)\$',b.get('ja') or ''))%2: bad.append((b['id'],'odd $'))
    n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',f'{D}/{pid}/paper.pdf'],capture_output=True,text=True).stdout).group(1))
    if BODY: n=max(b['page'] for b in blocks)
    out={'id':pid,'title':h['title'],'title_ja':h.get('title_ja'),'authors':h['authors'],'venue':h.get('venue'),'pages':n,'img':list(Image.open(f'{D}/{pid}/p-01.jpg').size),
         'translator':'Claude','blocks':blocks,'terms':terms,'unreadable':unread}
    json.dump(out,open(f'{D}/{pid}/tr.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    msg=''
    ff=f'{D}/{pid}/fig/figs.json'
    if os.path.exists(ff):
        F=json.load(open(ff,encoding='utf-8')); caps={}
        for b in blocks:
            if b['kind']=='cap' and lab(b.get('en')): caps.setdefault(lab(b['en']),b['id'])
        miss=[]
        for f in F:
            f['block']=caps.get(lab(f['label']))
            if not f['block']: miss.append(f['label'])
        json.dump(F,open(ff,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
        nofig=[b['en'][:14] for b in blocks if b['kind']=='cap' and b['id'] not in {f['block'] for f in F}]
        msg=f"figs {len(F)} unmatched {miss} caps without fig {nofig}"
    from collections import Counter
    print(pid,'parts',len(parts),'blocks',len(blocks),dict(Counter(b['kind'] for b in blocks)),'heads',sum(1 for b in blocks if b.get('head')),'pages with blocks',len({b['page'] for b in blocks}),'/',n,'bad',bad[:8],msg)
