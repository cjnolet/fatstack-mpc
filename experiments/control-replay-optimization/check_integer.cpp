#include "IntegerReplay.h"
#include <chrono>
#include <cstdio>
#include <random>
#include <vector>
#include <cstdlib>

float slow(float s,float t,float d,uint64_t n) {
    for(uint64_t i=0;i<n;++i) {
        s=integerReplay::scalar(s,t,d);
        if(integerReplay::bits(s)==integerReplay::bits(t)) break;
    }
    return s;
}
int main(int argc,char** argv) {
    const int cases=argc>1?std::atoi(argv[1]):2000;
    std::mt19937 random(20261216);
    const double rates[]={8000,44100,48000,96000,176400,192000,352800,384000,768000,1536000,3072000};
    uint64_t samples=0;
    for(int i=0;i<cases;++i) {
        double rate=rates[i%11];
        float d=float(std::exp(-100.0/rate));
        if(rate==44100)d=.99773406982421875f;
        if(rate==48000)d=.997920989990234375f;
        if(rate==96000)d=.99896240234375f;
        const int kind=(i/11)%3;
        float s=kind?1.f:0.f;
        float t=kind==0 ? (double(random())/random.max()*72-36)
              :kind==1 ? (1+double(random())/random.max()*39)
              :std::pow(10.,-34.*double(random())/random.max()/20.);
        uint64_t n=random()%uint64_t(rate);
        if(i%17==0)n=0;
        if(i%19==0)n=1;
        if(i%23==0)n=uint64_t(rate)-1;
        if(i%29==0)t=s;
        if(i%31==0)t=-0.f;
        const float a=slow(s,t,d,n),b=integerReplay::steps(s,t,d,n);
        samples+=n;
        if(integerReplay::bits(a)!=integerReplay::bits(b)) {
            std::printf("FAIL i=%d rate=%.0f s=%a t=%a d=%a n=%llu old=%a/%08x new=%a/%08x\n",i,rate,s,t,d,
                (unsigned long long)n,a,integerReplay::bits(a),b,integerReplay::bits(b));return 1;
        }
    }
    std::printf("PASS cases=%d requested_steps=%llu\n",cases,(unsigned long long)samples);
    volatile float sink=0;
    for(double rate:rates) {
        float d=float(std::exp(-100.0/rate));
        if(rate==44100)d=.99773406982421875f;
        if(rate==48000)d=.997920989990234375f;
        if(rate==96000)d=.99896240234375f;
        auto now=[](){return std::chrono::steady_clock::now();};
        auto before=now();
        for(int i=0;i<20;++i) {sink=slow(0,-36,d,uint64_t(.75*rate));sink=slow(1,40,d,uint64_t(.75*rate));sink=slow(1,.019952623f,d,uint64_t(.75*rate));}
        auto mid=now();
        for(int i=0;i<20;++i) {sink=integerReplay::steps(0,-36,d,uint64_t(.75*rate));sink=integerReplay::steps(1,40,d,uint64_t(.75*rate));sink=integerReplay::steps(1,.019952623f,d,uint64_t(.75*rate));}
        auto after=now();
        const auto us=[](auto a,auto b){return std::chrono::duration<double,std::micro>(b-a).count()/20;};
        std::printf("rate %.0f slow_us %.3f fast_us %.3f\n",rate,us(before,mid),us(mid,after));
    }
    return sink==123456;
}
