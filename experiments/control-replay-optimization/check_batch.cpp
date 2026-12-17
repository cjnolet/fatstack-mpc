#include "certificate-functions.h"
#include "BatchReplay.h"
#include <random>
#include <cstdio>
#include <cstdlib>
#include <chrono>
uint32_t word(float x){uint32_t u;std::memcpy(&u,&x,4);return u;}
int main(int argc,char** argv){
    const int cases=argc>1?std::atoi(argv[1]):20000;
    std::mt19937 gen(20261217);
    const double rates[]={8000,44100,48000,96000,192000,384000,3072000};
    for(int i=0;i<cases;++i){
        const double r=rates[i%7];float d=float(std::exp(-100./r));
        if(r==44100)d=.99773406982421875f;
        if(r==48000)d=.997920989990234375f;
        if(r==96000)d=.99896240234375f;
        float a=i%3?1:0,ta=float(double(gen())/gen.max()*80-40);
        float b=i%5?1:0,tb=float(double(gen())/gen.max()*80-40);
        uint64_t n=gen()%uint64_t(r);
        if(i%7==0)n=gen()%35;
        if(i%11==0)ta=-0.f;
        if(i%13==0)tb=0.f;
        if(i%17==0)ta=a;
        if(i%19==0)tb=b;
        const float la=batchReplay::literal(a,ta,d,n),lb=batchReplay::literal(b,tb,d,n);
        const float sa=batchReplay::steps(a,ta,d,n);
        const auto p=batchReplay::pair(a,ta,b,tb,d,n);
        if(word(la)!=word(sa)||word(la)!=word(p.a)||word(lb)!=word(p.b)){
            std::printf("FAIL i%d N%llu seed%a target%a d%a expected%a single%a pair%a\n",i,(unsigned long long)n,a,ta,d,la,sa,p.a);return 1;
        }
    }
    std::printf("PASS batch cases=%d, single and paired endpoints exact\n",cases);
    if(argc<3)return 0;
    volatile float sink=0;
    for(double r:{192000.,384000.,3072000.})for(double t:{.02,.08,.12,.18}){
        const float d=float(std::exp(-100./r));const uint64_t n=uint64_t(r*t);
        auto start=std::chrono::steady_clock::now();
        for(int k=0;k<30;++k){sink=batchReplay::literal(0,-36,d,n);sink=batchReplay::literal(1,40,d,n);sink=batchReplay::literal(1,.019952623f,d,n);}
        auto middle=std::chrono::steady_clock::now();
        for(int k=0;k<30;++k){sink=batchReplay::steps(0,-36,d,n);auto p=batchReplay::pair(1,40,1,.019952623f,d,n);sink=p.a;sink=p.b;}
        auto end=std::chrono::steady_clock::now();
        std::printf("r%.0f quiet%.2f old_us%.3f batch_us%.3f\n",r,t,std::chrono::duration<double,std::micro>(middle-start).count()/30,std::chrono::duration<double,std::micro>(end-middle).count()/30);
    }
    return sink==123456;
}
