"""Optional plotting. Run from project root: python3 figures.py results/main"""
from pathlib import Path
import csv, sys
from PIL import Image, ImageDraw, ImageFont
p=Path(sys.argv[1])
def read(f): return list(csv.DictReader((p/f).open()))
def data(f): return [list(map(int,r)) for r in csv.reader(open('data/optdigits.'+f))]
def init(h):
    global im,d
    im=Image.new('RGB',(1680,h),'white')
    d=ImageDraw.Draw(im)
def label(x,y,t,size=32,color='#243848',anchor='mm',bold=False):
    f=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',size,index=int(bold))
    d.text((x,y),t,font=f,fill=color,anchor=anchor)
navy='#254d72'
teal='#008777'
grey='#4B6275'
init(310)
db,qs=data('tra'),data('tes')
hits=read('top10.csv')[:6]
for i,row in enumerate([qs[0]]+[db[int(r['id'])] for r in hits]):
    x=24+i*234+(38 if i else 0)
    label(x+96,26,'查询 0' if not i else '第 '+str(i)+' 名',32,teal if not i else grey)
    for n,v in enumerate(row[:64]):
        a=x+n%8*24
        b=56+n//8*24
        c=(0,130,113) if not i else (32,67,101)
        d.rectangle((a,b,a+23,b+23),fill=tuple(round(243+(z-243)*v/16) for z in c))
    label(x+96,277,'距离平方' if not i else hits[i-1]['distance_squared'],30,grey)
im.save(p/'digits.png')
init(510)
for x,c,t in [(302,navy,'计算距离并写入候选'),(856,teal,'选择并复制前 10 名')]:
    d.rectangle((x,10,x+38,42),fill=c)
    label(x+55,26,t,32,grey,'lm')
for i,row in enumerate(read('summary.csv')):
    y=108+i*84
    label(278,y,['A   全排序','B   部分排序','C   NEON','D   联合优化','E   vDSP'][i],36,navy,'rm',i==3)
    u=305+float(row['distance_us'])*3.09
    v=u+float(row['selection_us'])*3.09
    d.rectangle((305,y-22,u,y+22),fill=navy)
    d.rectangle((u,y-22,v,y+22),fill=teal)
    label(v+19,y,f"{float(row['query_us']):.2f}",35,navy,'lm',True)
im.save(p/'stages.png')
init(480)
batch=[row for row in read('extended_summary.csv') if row['test']=='batch']
for i in range(5):
    y=395-80*i
    d.line((118,y,1660,y),fill='#d5e1e7',width=2)
    label(91,y,str(5*i),30,grey,'rm')
for i,row in enumerate(batch):
    x=252+251*i
    v=float(row['qps'])/10000
    y=395-16*v
    d.rectangle((x-69,y,x+69,395),fill=teal if i>=4 else navy)
    label(x,y-29,f'{v:.2f}',33,navy,'mm',True)
    label(x,436,row['threads']+' 线程',32,grey)
im.save(p/'threads.png')
