#include "kernels.hpp"
#include <set>
int main(){
    auto db=read_data("data/optdigits.tra",3823);
    auto qs=read_data("data/optdigits.tes",1797);
    ifstream input("top10.csv");
    string line; getline(input,line);
    int ties=0;
    for(int q=0;q<int(qs.size());++q){
        set<int> ids;
        pair<int,int> last{-1,-1};
        auto exact=[&](int i){
            int score=0;
            for(int z=0;z<64;z++){
                int diff=int(db.at(i)[z])-int(qs[q][z]);
                score+=diff*diff;
            }
            return make_pair(score,i);
        };
        for(int rank=1;rank<=K;rank++){
            if(!getline(input,line)) return 1;
            replace(line.begin(),line.end(),',',' ');
            istringstream row(line);
            int a,b,i,d;
            if(!(row>>a>>b>>i>>d) || a!=q || b!=rank || !ids.insert(i).second) return 1;
            auto item=exact(i);
            if(item.first!=d || !(last<item)) return 1;
            last=item;
        }
        bool tied=false;
        for(int i=0;i<int(db.size());++i) if(!ids.count(i)){
            auto x=exact(i);
            if(!(last<x)) return 1;
            tied |= last.first==x.first;
        }
        ties+=tied;
    }
    if(getline(input,line)) return 1;
    cout<<"PASS: 1797 Top-10 certificates (strict order, exact scores, boundary dominates all excluded rows). Boundary ties: "<<ties<<"\n";
}
