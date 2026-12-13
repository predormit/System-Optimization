import csv, statistics as st
from collections import defaultdict
data=defaultdict(list)
sizes={3823:1797,10000:128,100000:32,1000000:12}
names=['A','B','D','F','Faiss']
with open('scale_raw.csv') as f:
    for row in csv.DictReader(f):
        n,r,j,t,ok=[int(row[x]) for x in ('n','round','query','ns','exact')]
        m=row['method']
        a=data[n,m,r]
        if not (ok==1 and m in names and 1<=r<=5 and n in sizes and t>0 and len(a)==j):
            raise ValueError(row)
        a.append(t/1000)
with open('scale_rounds.csv','w',newline='') as f, open('scale_summary.csv','w',newline='') as g:
    w,v=csv.writer(f),csv.writer(g)
    w.writerow(['n','method','round','queries','mean_us'])
    v.writerow(['n','method','median_us','min_us','max_us','relative_to_A'])
    for n,q in sizes.items():
        for m in names:
            means=[]
            for r in range(1,6):
                a=data[n,m,r]
                if len(a)!=q: raise ValueError((n,m,r,len(a)))
                means.append(st.mean(a))
                w.writerow([n,m,r,q,means[-1]])
            t=st.median(means)
            if m=='A': base=t
            v.writerow([n,m,*[round(x,5) for x in (t,min(means),max(means),base/t)]])
