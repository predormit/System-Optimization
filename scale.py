"""Single-query API benchmark, with exact integer reference. No timing of validation."""
import csv,ctypes as ct,hashlib,platform,sys,time
from pathlib import Path
import numpy as np
import faiss

here=Path(__file__).resolve().parent
faiss.omp_set_num_threads(1)
if faiss.omp_get_max_threads()!=1: raise RuntimeError('Faiss must use one thread')
lib=ct.CDLL(str(Path('scale.dylib').resolve()))
lib.prepare.argtypes=[ct.c_void_p,ct.c_int]
lib.prepare.restype=None
lib.search_one.argtypes=[ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_void_p]
lib.search_one.restype=None
def reference(db,q):
    # Compute squared differences in int32. At 16,384 maximum there is no overflow.
    scores=np.empty(len(db),np.int32)
    for lo in range(0,len(db),16384):
        a=db[lo:lo+16384].astype(np.int32)-q.astype(np.int32)
        scores[lo:lo+len(a)]=np.einsum('ij,ij->i',a,a)
    bound=np.partition(scores,9)[9]
    pool=np.flatnonzero(scores<=bound)
    ids=pool[np.argsort(scores[pool],kind='stable')[:10]]
    return ids,scores[ids]

def inputs(n,count):
    if n==3823:
        def read(ext):
            a=np.loadtxt(here/'data'/('optdigits.'+ext),delimiter=',',dtype=np.float32)
            return a[:,:64].copy()
        return read('tra'),read('tes')
    def synth(rows,seed):
        return np.random.Generator(np.random.PCG64(seed)).integers(0,17,(rows,64),dtype=np.uint8).astype(np.float32)
    return synth(n,20261213),synth(count,314159)
def digest(x): return hashlib.sha256(memoryview(x)).hexdigest()
def bench(n,count):
    db,qs=inputs(n,count)
    print(n,count,digest(db),digest(qs),flush=True)
    lib.prepare(db.ctypes.data,n)
    ix=faiss.IndexFlatL2(64)
    ix.add(db)
    gold=[reference(db,q) for q in qs]
    for j,(ixs,ds) in enumerate(gold):
        truth.writerow([n,j,*ixs,*ds])
    ds=np.empty((1,10),np.float32)
    ids=np.empty((1,10),np.int64)
    pd,pi=ds.ctypes.data,ids.ctypes.data
    names=['A','B','D','F','Faiss']
    prepared=[(q[None,:],q.ctypes.data) for q in qs]
    for r in range(6):
        for pos in range(5):
            m=(pos+r)%5
            for j,(q,pq) in enumerate(prepared):
                if m==4:
                    start=time.perf_counter_ns()
                    ix.search(q,10,D=ds,I=ids)
                    t=time.perf_counter_ns()-start
                else:
                    start=time.perf_counter_ns()
                    lib.search_one(m,pq,pd,pi)
                    t=time.perf_counter_ns()-start
                iref,dref=gold[j]
                same_ids=np.array_equal(ids[0],iref)
                if not np.array_equal(ds[0],dref) or not same_ids:
                    raise RuntimeError((n,r,names[m],j,ids,ds,iref,dref))
                if r: raw.writerow([n,r,names[m],j,t,1])
    print('PASS',n,flush=True)

print(platform.platform(),sys.version, np.__version__,faiss.__version__,faiss.get_compile_options(),faiss.omp_get_max_threads())
with open('scale_raw.csv','w',newline='') as f,open('scale_truth.csv','w',newline='') as g:
    raw,truth=csv.writer(f),csv.writer(g)
    raw.writerow(['n','round','method','query','ns','exact'])
    truth.writerow(['n','query']+['id'+str(j) for j in range(10)]+['d2_'+str(j) for j in range(10)])
    for n,count in [(3823,1797),(10000,128),(100000,32),(1000000,12)]:
        bench(n,count)
