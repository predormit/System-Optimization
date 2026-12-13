#include "kernels.hpp"
int main(){
    auto start=Clock::now();
    auto db=read_data("data/optdigits.tra",3823);
    auto qs=read_data("data/optdigits.tes",1797);
    cerr<<"load_and_parse_ms="<<ns(start,Clock::now())/1e6<<'\n';
    vector<Hit> hits(db.size());
    vector<Result> ref(qs.size());
    ofstream truth("top10.csv");
    truth<<"query,rank,id,distance_squared\n";
    // Independent integer arithmetic for the reference, outside timing.
    for(int q=0;q<int(qs.size());++q){
        for(int r=0;r<int(db.size());++r){
            int sum=0;
            for(int j=0;j<64;++j){
                int d=int(qs[q][j])-int(db[r][j]);
                sum+=d*d;
            }
            hits[r]={float(sum),r};
        }
        sort(hits.begin(),hits.end());
        copy_n(hits.begin(),K,ref[q].begin());
        for(int i=0;i<K;++i)
            truth<<q<<','<<i+1<<','<<hits[i].second<<','<<hits[i].first<<'\n';
    }
    truth.close();
    using Dist=float(*)(const Row&,const Row&);
    Dist funcs[]={plain,plain,neon64,neon64,apple};
    cout<<"round,variant,query,distance_ns,selection_ns,total_ns,match\n";
    struct Measurement {long long a,b,total; Result result;};
    vector<Measurement> rows(qs.size());
    for(int round=0;round<=10;++round){
        for(int pos=0;pos<5;++pos){
            int v=(pos+round)%5;
            auto dist=funcs[v];
            bool partial=(v!=0 && v!=2);
            for(int q=0;q<int(qs.size());++q){
                auto t0=Clock::now();
                for(int r=0;r<int(db.size());++r) hits[r]={dist(qs[q],db[r]),r};
                auto t1=Clock::now();
                if(partial) partial_sort(hits.begin(),hits.begin()+K,hits.end());
                else sort(hits.begin(),hits.end());
                copy_n(hits.begin(),K,rows[q].result.begin());
                auto t2=Clock::now();
                rows[q].a=ns(t0,t1);
                rows[q].b=ns(t1,t2);
                rows[q].total=ns(t0,t2);
            }
            for(int q=0;q<int(qs.size());++q){
                const auto& m=rows[q];
                if(m.result!=ref[q]) throw runtime_error("Top-10 mismatch at query "+to_string(q)+" variant "+to_string(v));
                if(round) cout<<round<<','<<char('A'+v)<<','<<q<<','<<m.a<<','<<m.b<<','<<m.total<<",1\n";
            }
        }
    }
    cerr<<"All checks passed.\n";
}
