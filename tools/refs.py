# usage: python3 tools/refs.py <論文 id>…
# 参考文献の一覧（work/<id>/reflist.json：[{key: 本文中の引用ラベル（"12" や "Smith et al., 2020"）, raw: 書誌の全文, title: 題}]。
# Claude が PDF の参考文献のページを読んで書く）と、本文中の引用ラベルの位置（PDF の単語の位置）から、<id>/refs.json を作る。
# refs は [{n: ラベル（"12" や "TM12"）, text: 書誌}]、hot は [{p: ページ, n: ラベル, x,y,w,h}]。位置の単位は、ページの幅を 1000 とした値
import sys,re,json,subprocess,html,os
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'work')
for pid in sys.argv[1:]:
    N={'refs':json.load(open(f'{D}/{pid}/reflist.json',encoding='utf-8'))}; keys={str(r['key']) for r in N['refs']}
    refs=[{'n':str(r['key']),'text':re.sub(r'\s*Authorized licensed use limited to.*$','',r['raw'])} for r in N['refs']]
    x=subprocess.run(['pdftotext','-bbox',f'{D}/{pid}/paper.pdf','-'],capture_output=True,text=True).stdout
    pages=re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>',x,flags=re.S)
    txt=[re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',pg[2]))) for pg in pages]
    # 参考文献の一覧があるページ（見出しのあるページから、最後の文献が載っているページまで）は、引用の位置を取らない
    _rh=[i for i,t in enumerate(txt) if re.search(r'\bR\s?EFERENCES\b|\bReferences\b',t)]
    st=next((i for i in _rh if i>=len(txt)//2),next((i for i in _rh if i>=len(txt)//4),len(txt)))   # 付録の長い論文では、見出しが前半にある
    last=re.sub(r'\s+',' ',N['refs'][-1]['title'])[:25]
    en=max([i for i,t in enumerate(txt) if i>=st and last.lower().replace('- ','') in t.lower().replace('- ','')] or [st])
    AY=any(re.search(r', \d{4}[a-z]?$',k) for k in keys)
    hot=[]; words={}   # words：原文の単語の位置（丸で囲んだ語の読み取りに使う）。ページ → [x, y, w, h, 文字列]
    for p,pg in enumerate(pages,1):
        W,H=float(pg[0]),float(pg[1]); PH=1000*H/W; inb=False
        ws=[(float(m.group(1)),float(m.group(2)),float(m.group(3)),float(m.group(4)),html.unescape(m.group(5))) for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',pg[2])]
        foot=min([w[1] for w in ws if w[4]=='Authorized'] or [1e9])   # 入手者の表示の行より下は入れない
        words[p]=[[round(a/W*1000),round(b/H*PH),round((c-a)/W*1000),round((d-b)/H*PH),t] for a,b,c,d,t in ws if b<foot-1]
        if st<=p-1<=en: continue
        for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',pg[2]):
            w=html.unescape(m.group(5))
            if '[' in w: inb=True
            if inb:
                seg=(w[w.rfind('[')+1:] if '[' in w else w).split(']')[0]
                for tok in re.split(r'[,;]',seg):
                    tok=tok.strip().rstrip('.')
                    if tok in keys:
                        a,b,c,d=[float(m.group(k)) for k in (1,2,3,4)]
                        hot.append({'p':p,'n':tok,'x':round(a/W*1000,1),'y':round(b/H*PH,1),'w':round((c-a)/W*1000,1),'h':round((d-b)/H*PH,1)}); break
            if ']' in w: inb=False
        # 著者と年の引用（「Min et al., 2020」「Min et al. (2020)」「Kumar & Black, 2020」）：年の語から前の語を見て、鍵と照合する
        if AY:
            wl=[(float(m.group(1)),float(m.group(2)),float(m.group(3)),float(m.group(4)),html.unescape(m.group(5))) for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',pg[2])]
            for i,(a,b,c,d,w) in enumerate(wl):
                y=re.fullmatch(r'\(?(\d{4}[a-z]?)[),;.\]]*',w)
                if not y or i<1: continue
                pv=[x[4].strip('(,;') for x in wl[max(0,i-3):i]]
                cand=[pv[-1]]+([pv[-3]+' et al.'] if len(pv)>=3 and pv[-1].startswith('al') and pv[-2]=='et' else [])+([f'{pv[-3]} {j} {pv[-1]}' for j in ('and','&')] if len(pv)>=3 and pv[-2] in ('and','&') else [])
                for k in cand:
                    key=k.rstrip('.') if not k.endswith('al.') else k
                    key=f'{key}, {y.group(1)}'
                    if key in keys:
                        j=i-(1 if key.count(' ')==1 else 3); a0,b0=wl[j][0],wl[j][1]
                        if abs(b0-b)>2: a0,b0=a,b   # 名前と年が別の行なら、年の語だけ
                        hot.append({'p':p,'n':key,'x':round(a0/W*1000,1),'y':round(b/H*PH,1),'w':round((c-a0)/W*1000,1),'h':round((d-b)/H*PH,1)}); break
    json.dump({'refs':refs,'hot':hot},open(f'{D}/{pid}/refs.json','w',encoding='utf-8'),ensure_ascii=False)
    json.dump({'pages':words},open(f'{D}/{pid}/words.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    print(pid,'refs',len(refs),'hot',len(hot),'cited keys',len({h['n'] for h in hot}),'ref pages',st+1,'-',en+1)
