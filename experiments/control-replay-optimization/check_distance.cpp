#include "certificate-functions.h"
#include "DistanceReplay.h"
#include <random>
#include <cstdio>
#include <cstdlib>
float literal(float s,float t,float d,uint64_t n){for(uint64_t i=0;i<n;++i){s=smoothFloat(s,t,d);if(distanceReplay::bits(s)==distanceReplay::bits(t))break;}return s;}
int main(int argc,char** argv){
    const int cases=argc>1?std::atoi(argv[1]):20000;
    std::mt19937 random(0x1217ee);
    uint64_t checks=0;
    for(int i=0;i<cases;++i){
        const uint32_t exponent=(24+random()%231)<<23;
        const uint32_t si=random()&0x7fffffu,ti=random()&0x7fffffu;
        const uint32_t m=(i%4)?0xff0000u+(random()%65536):0x800000u+(random()%0x800000u);
        const float s=distanceReplay::value(exponent|si),t=distanceReplay::value(exponent|ti),d=distanceReplay::value(0x3f000000u|(m&0x7fffffu));
        const uint64_t n=i%3?random()%50000:random()%35;
        const float a=literal(s,t,d,n),b=distanceReplay::steps(s,t,d,n);
        if(distanceReplay::bits(a)!=distanceReplay::bits(b)){std::printf("FAIL random %d s%a t%a d%a n%llu a%a b%a\n",i,s,t,d,(unsigned long long)n,a,b);return 1;}++checks;
    }
    for(float d:{.99773406982421875f,.997920989990234375f,.99896240234375f}){
        const uint32_t m=(distanceReplay::bits(d)&0x7fffffu)|0x800000u;
        const uint32_t lowbit=m&(~m+1);
        const uint32_t tie=0x800000u/lowbit;
        for(uint32_t parity:{0u,1u})for(int direction:{-1,1})for(int offset:{-1,0,1}){
            const uint32_t ti=0x400000u+parity,delta=tie+offset;
            const float target=distanceReplay::value(0x3f800000u|ti),seed=distanceReplay::value(0x3f800000u|uint32_t(int(ti)+direction*int(delta)));
            for(uint64_t n:{uint64_t(0),uint64_t(1),uint64_t(2),uint64_t(3),uint64_t(15),uint64_t(16),uint64_t(17),uint64_t(1000),uint64_t(1000000)}){
                const float a=literal(seed,target,d,n),b=distanceReplay::steps(seed,target,d,n);
                if(distanceReplay::bits(a)!=distanceReplay::bits(b)){std::printf("FAIL tie d%a parity%u direction%d offset%d n%llu\n",d,parity,direction,offset,(unsigned long long)n);return 1;}++checks;
            }
        }
    }
    std::printf("PASS distance replay checks=%llu random=%d tie-boundaries=324\n",(unsigned long long)checks,cases);
}
