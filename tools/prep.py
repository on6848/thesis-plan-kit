# usage: python3 tools/prep.py <論文 id> <PDF>
# 対訳ページ用の素材を work/<id>/ に作る：ページ画像 p-NN.jpg（120 dpi）、ページごとの本文 pN.txt、
# 斜体の文字列の一覧 italics.json（段落頭の項目見出しを見分ける手がかり）。IEEE Xplore などの入手者の表示はページ画像から消す
import sys,os,re,subprocess,json,html,glob,shutil
from PIL import Image,ImageDraw
pid,pdf=sys.argv[1],sys.argv[2]; D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'work')+'/'+pid; os.makedirs(D,exist_ok=True)
shutil.copy(pdf,D+'/paper.pdf')
n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout).group(1))
subprocess.run(['pdftoppm','-r','120','-jpeg','-jpegopt','quality=82',pdf,D+'/p'],check=True)
for f in glob.glob(D+'/p-*.jpg'):                       # pdftoppm は桁数をページ数で変えるので、2 桁にそろえる
    k=int(re.search(r'p-(\d+)\.jpg$',f).group(1)); os.rename(f,f'{D}/p-{k:02}.jpg')
for i in range(1,n+1): subprocess.run(['pdftotext','-f',str(i),'-l',str(i),pdf,f'{D}/p{i}.txt'],check=True)
x=subprocess.run(['pdftotext','-bbox',pdf,'-'],capture_output=True,text=True).stdout; masked=0
for p,pg in enumerate(re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>',x,flags=re.S),1):
    m=re.search(r'yMin="([\d.]+)"[^>]*>Authorized<',pg[2])
    if m:
        f=f'{D}/p-{p:02}.jpg'; im=Image.open(f); y=int(float(m.group(1))/float(pg[1])*im.height)-3
        ImageDraw.Draw(im).rectangle([0,y,im.width,im.height],fill='white'); im.save(f,quality=84); masked+=1
        t=open(f'{D}/p{p}.txt',encoding='utf-8').read(); open(f'{D}/p{p}.txt','w',encoding='utf-8').write(re.sub(r'Authorized licensed use limited to.*','',t))
xm=subprocess.run(['pdftohtml','-xml','-i','-stdout',pdf],capture_output=True,text=True).stdout
ital={m.group(1) for m in re.finditer(r'<fontspec id="(\d+)"[^>]*family="[^"]*(?:Ital|Oblique|-It\b|TI\d)[^"]*"',xm)}
out=[]
for p,pg in enumerate(re.split(r'<page ',xm)[1:],1):
    for m in re.finditer(r'<text top="\d+" left="(\d+)"[^>]*font="(\d+)">(.*?)</text>',pg):
        t=html.unescape(re.sub('<[^>]+>','',m.group(3))).strip()
        if (m.group(2) in ital or '<i>' in m.group(3)) and len(t)>3 and re.search('[A-Za-z]{3}',t): out.append({'page':p,'left':int(m.group(1)),'text':t})
json.dump(out,open(D+'/italics.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
w,h=Image.open(D+'/p-01.jpg').size
print(pid,'pages',n,'img',w,h,'masked',masked,'italic strings',len(out))
