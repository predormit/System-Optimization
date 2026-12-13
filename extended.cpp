#include "kernels.hpp"
#include <thread>
#include <iomanip>
using Hits=vector<Hit>;

// Strict total order on (distance, row number), including ties.
void query(const vector<Row>& db,const Row& q,Hits& work,Hit* out,int k,int method){
    for(size_t i=0;i<work.size();++i) work[i]={neon64(q,db[i]),int(i)};
    auto mid=work.begin()+k;
    if(method==0) sort(work.begin(),work.end());
    if(method==1) partial_sort(work.begin(),mid,work.end());
    if(method==2){
        if(mid!=work.end()) nth_element(work.begin(),mid,work.end());
        sort(work.begin(),mid);
    }
    copy_n(work.begin(),k,out);
}
Hits gold(const vector<Row>& db,const Row& q,int n){
    Hits g(n);
    for(int i=0;i<n;++i){
        int s=0;
        for(int j=0;j<64;++j){
            int d=int(q[j])-int(db[i][j]); s+=d*d;
        }
        g[i]={float(s),i};
    }
    sort(g.begin(),g.end());
    return g;
}
int main(){
    auto db=read_data("data/optdigits.tra",3823);
    auto qs=read_data("data/optdigits.tes",1797);
    constexpr int Q=256;
    cout<<"test,n,k,method,threads,round,queries,elapsed_ns,verified\n";
    for(int n:{512,1024,2048,3823}){
        vector<Hits> ref;
        for(int i=0;i<Q;++i) ref.push_back(gold(db,qs[i*qs.size()/Q],n));
        vector<int> ks={10};
        if(n==3823) ks={1,10,100,500,1000,2000,3823};
        for(int k:ks){
            vector<Hit> answers(Q*k);
            Hits work(n);
            for(int r=0;r<=6;++r) for(int t=0;t<3;++t){
                int m=(r+t)%3;
                auto a=Clock::now();
                for(int i=0;i<Q;++i)
                    query(db,qs[i*qs.size()/Q],work,answers.data()+i*k,k,m);
                auto b=Clock::now();
                for(int i=0;i<Q;++i)
                    if(!equal(ref[i].begin(),ref[i].begin()+k,answers.begin()+i*k))
                        throw runtime_error("selection mismatch");
                if(r) cout<<"scan,"<<n<<','<<k<<','<<array<const char*,3>{"full","partial","nth"}[m]
                    <<",1,"<<r<<','<<Q<<','<<ns(a,b)<<','<<Q<<'\n';
            }
        }
    }
    vector<Result> refs(qs.size()),out(qs.size());
    for(size_t i=0;i<qs.size();++i){
        auto g=gold(db,qs[i],db.size());
        copy_n(g.begin(),K,refs[i].begin());
    }
    // Time a full batch, including creation/join but excluding scratch allocation.
    int counts[]={1,2,4,6,8,10};
    vector<Hits> scratch(10,Hits(db.size()));
    for(int r=0;r<=12;++r) for(int t=0;t<6;++t){
        int p=counts[(r+t)%6];
        vector<thread> workers;
        workers.reserve(p);
        auto a=Clock::now();
        for(int j=0;j<p;++j) workers.emplace_back([&,j]{
            for(size_t i=qs.size()*j/p;i<qs.size()*(j+1)/p;++i)
                query(db,qs[i],scratch[j],out[i].data(),K,1);
        });
        for(auto& w:workers) w.join();
        auto b=Clock::now();
        if(out!=refs) throw runtime_error("parallel mismatch");
        if(r) cout<<"batch,3823,10,partial,"<<p<<','<<r<<','<<qs.size()<<','<<ns(a,b)<<','<<qs.size()<<'\n';
    }
}
