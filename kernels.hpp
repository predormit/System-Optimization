#pragma once
#include <Accelerate/Accelerate.h>
#include <arm_neon.h>
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <vector>
using namespace std;
using Clock = chrono::steady_clock;
using Row = array<float,64>;
using Hit = pair<float,int>;  // squared distance, zero-based database row
constexpr int K=10;
using Result = array<Hit,K>;
vector<Row> read_data(const char* file, int expected) {
    ifstream in(file);
    vector<Row> rows;
    string line;
    while(getline(in,line)){
        replace(line.begin(),line.end(),',',' ');
        istringstream s(line);
        Row x;
        for(auto& v:x){
            int n;
            if(!(s>>n) || n<0 || n>16) throw runtime_error("invalid feature");
            v=float(n);
        }
        int label;
        if(!(s>>label)||label<0||label>9) throw runtime_error("invalid label");
        rows.push_back(x);
    }
    if(int(rows.size())!=expected) throw runtime_error(file);
    return rows;
}

__attribute__((noinline)) float plain(const Row& a,const Row& b){
    float sum=0;
    for(int i=0;i<64;++i){
        float d=a[i]-b[i];
        sum+=d*d;
    }
    return sum;
}
__attribute__((noinline)) float neon64(const Row& a,const Row& b){
    float32x4_t sums[4]={};
    for(int i=0;i<64;i+=16)
        for(int j=0;j<4;++j){
            auto d=vsubq_f32(vld1q_f32(a.data()+i+4*j),vld1q_f32(b.data()+i+4*j));
            sums[j]=vfmaq_f32(sums[j],d,d);
        }
    return vaddvq_f32(vaddq_f32(vaddq_f32(sums[0],sums[1]),vaddq_f32(sums[2],sums[3])));
}
__attribute__((noinline)) float apple(const Row& a,const Row& b){
    float out;
    vDSP_distancesq(a.data(),1,b.data(),1,&out,64);
    return out;
}
long long ns(Clock::time_point a,Clock::time_point b){
    return chrono::duration_cast<chrono::nanoseconds>(b-a).count();
}
