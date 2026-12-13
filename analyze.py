import csv,statistics as st
from collections import defaultdict
cells=defaultdict(dict)
with open('extended.csv') as f:
    for r in csv.DictReader(f):
        test=r['test']
        n,k,p,i,q,t,c=[int(r[x]) for x in ('n','k','threads','round','queries','elapsed_ns','verified')]
        key=(test,n,k,r['method'],p)
        if i in cells[key] or q!=c or t<=0 or q!=(256 if test=='scan' else 1797):
            raise ValueError(r)
        cells[key][i]=t/q/1000
expected={('scan',n,k,m,1) for n in (512,1024,2048,3823)
          for k in ([1,10,100,500,1000,2000,3823] if n==3823 else [10])
          for m in ('full','partial','nth')}
expected.update(('batch',3823,10,'partial',p) for p in [1,2,4,6,8,10])
if set(cells)!=expected: raise ValueError('configuration mismatch')
with open('extended_summary.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['test','n','k','method','threads','us_per_query','qps','min_us','max_us','speedup'])
    for key in sorted(cells):
        test,n,k,m,p=key
        if set(cells[key])!=set(range(1,7 if test=='scan' else 13)): raise ValueError(key)
        a=list(cells[key].values())
        med=st.median(a)
        base=st.median(cells[test,n,k,('full' if test=='scan' else 'partial'),1].values())
        w.writerow([*key,*[round(x,5) for x in (med,1e6/med,min(a),max(a),base/med)]])
