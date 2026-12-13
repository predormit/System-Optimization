"""Plot median and range of five round means at N=1M, twice. Optional Pillow."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,sys
a,b=map(Path,sys.argv[1:3])
im=Image.new('RGB',(1680,500),'white')
d=ImageDraw.Draw(im)
def label(x,y,t,sz=34,anchor='mm',col='#243848'):
    f=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',sz)
    d.text((x,y),t,font=f,fill=col,anchor=anchor)
def get(p):
    return {r['method']:[float(r[v])/1000 for v in ('min_us','median_us','max_us')] for r in csv.DictReader((p/'scale_summary.csv').open()) if r['n']=='1000000'}
sets=[get(p) for p in (a,b)]
keys=['D','F','Faiss']
lo=int(min(z[k][0] for z in sets for k in keys)*2-.2)/2
hi=int(max(z[k][2] for z in sets for k in keys)*2+1.2)/2
def pos(t):return 330+(t-lo)/(hi-lo)*1090
for j in range(round((hi-lo)*2)+1):
    t=lo+.5*j
    x=pos(t)
    d.line((x,70,x,422),fill='#D7E1E9',width=3)
    label(x,456,f'{t:.1f}',29)
label(1562,456,'毫秒',28)
for i,(z,c) in enumerate(zip(sets,['#254D72','#008777'])):
    x=478+430*i
    d.ellipse((x-13,20,x+13,46),fill=c)
    label(x+34,32,['首次测量','独立复跑'][i],33,'lm',c)
    for j,k in enumerate(keys):
        y=105+j*124+45*i
        if not i:label(291,y+22,['D   部分排序','F   流式选择','Faiss'][j],34,'rm')
        low,med,high=z[k]
        d.line((pos(low),y,pos(high),y),fill=c,width=7)
        for t in [low,high]:d.line((pos(t),y-11,pos(t),y+11),fill=c,width=4)
        d.ellipse((pos(med)-14,y-14,pos(med)+14,y+14),fill=c)
        label(1562,y,f'{med:.3f}',32,'mm',c)
im.save(a/'scale.png')
