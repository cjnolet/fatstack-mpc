#include "certificate-functions.h"
#include "BundleReplay.h"
#include <random>
#include <cstdio>
#include <cstdlib>
#include <chrono>
uint32_t word(float x){uint32_t u;std::memcpy(&u,&x,4);return u;}
int main(int argc,char** argv){
    const int cases=argc>1?std::atoi(argv[1]):15000;
    std::mt19937 gen(20261218);
    const double rates[]={8000,44100,48000,96000,176400,192000,352800,384000,768000,1536000,3072000};
    for(int i=0;i<cases;++i){
        double rate=rates[i%11];float d=float(std::exp(-100./rate));
        if(rate==44100)d=.99773406982421875f;
        if(rate==48000)d=.997920989990234375f;
        if(rate==96000)d=.99896240234375f;
        float g=float(72.*double(gen())/gen.max()-36),m=float(1.+39.*double(gen())/gen.max()),t=float(std::pow(10.,-34.*double(gen())/gen.max()/20.));
        if(i%17==0)g=-0.f;
        if(i%19==0)m=1.f;
        if(i%23==0)t=1.f;
        const uint64_t n=i%13==0?gen()%35:gen()%uint64_t(rate);
        const auto got=bundleReplay::finish(g,m,t,d,n);
        const float a=batchReplay::literal(0,g,d,n),b=batchReplay::literal(1,m,d,n),c=batchReplay::literal(1,t,d,n);
        if(word(got.gain)!=word(a)||word(got.makeup)!=word(b)||word(got.threshold)!=word(c)){
            std::printf("FAIL case%d r%.0f n%llu targets%a,%a,%a out%a,%a,%a expected%a,%a,%a\n",i,rate,(unsigned long long)n,g,m,t,got.gain,got.makeup,got.threshold,a,b,c);return 1;
        }
    }
    std::printf("PASS bundle cases=%d, three endpoints exact\n",cases);
    if(argc<3)return 0;
    volatile float sink=0;
    for(double r:{192000.,384000.,3072000.})for(double t:{.02,.08,.12,.18}){
        const float d=float(std::exp(-100./r));const uint64_t n=uint64_t(r*t);
        auto a=std::chrono::steady_clock::now();
        for(int k=0;k<30;++k){sink=batchReplay::literal(0,-36,d,n);sink=batchReplay::literal(1,40,d,n);sink=batchReplay::literal(1,.019952623f,d,n);}
        auto b=std::chrono::steady_clock::now();
        for(int k=0;k<30;++k){auto p=bundleReplay::finish(-36,40,.019952623f,d,n);sink=p.gain;sink=p.makeup;sink=p.threshold;}
        auto c=std::chrono::steady_clock::now();
        std::printf("r%.0f quiet%.2f old_us%.3f bundle_us%.3f\n",r,t,std::chrono::duration<double,std::micro>(b-a).count()/30,std::chrono::duration<double,std::micro>(c-b).count()/30);
    }
    return sink==123456;
}
