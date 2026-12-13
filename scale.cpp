#include "kernels.hpp"
#include <limits>
static_assert(sizeof(Hit)==8);
static vector<Row> db;
static vector<Hit> scratch;
extern "C" void prepare(const float* x,int n){
    db.resize(n);
    for(int i=0;i<n;i++) copy_n(x+64*i,64,db[i].begin());
    scratch.resize(n);
}
// 0=A, 1=B, 2=D. 3=F retains only the sorted best K as it scans.
extern "C" void search_one(int mode,const float* x,float* d,int64_t* ids){
    Row q;
    copy_n(x,64,q.begin());
    Result best;
    if(mode==3){
        best.fill({numeric_limits<float>::infinity(),-1});
        for(int i=0;i<int(db.size());++i){
            Hit h{neon64(q,db[i]),i};
            if(h<best.back()){
                int t=K-1;
                while(t>0 && h<best[t-1]){best[t]=best[t-1]; --t;}
                best[t]=h;
            }
        }
    }else{
        auto dist=mode==2?neon64:plain;
        for(int i=0;i<int(db.size());++i) scratch[i]={dist(q,db[i]),i};
        if(mode==0) sort(scratch.begin(),scratch.end());
        else partial_sort(scratch.begin(),scratch.begin()+K,scratch.end());
        copy_n(scratch.begin(),K,best.begin());
    }
    for(int j=0;j<K;j++){d[j]=best[j].first; ids[j]=best[j].second;}
}
