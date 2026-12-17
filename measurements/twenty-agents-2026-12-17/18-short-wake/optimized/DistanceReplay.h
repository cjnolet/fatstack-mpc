#pragma once
#include <algorithm>
#include <cstdint>
#include <cstring>

namespace distanceReplay {
inline uint32_t bits(float x){uint32_t b;std::memcpy(&b,&x,4);return b;}
inline float value(uint32_t b){float x;std::memcpy(&x,&b,4);return x;}
inline uint32_t rounded(uint32_t distance,uint32_t mantissa,uint32_t parity){
    const uint64_t p=uint64_t(distance)*mantissa;
    uint32_t q=uint32_t((p+0x800000u)>>24);
    if((p&0xffffffu)==0x800000u&&((q^parity)&1))--q;
    return q;
}
inline uint32_t lower(uint32_t distance,uint32_t stride,uint32_t a,uint32_t parity){
    const uint64_t n=(uint64_t(stride)<<24)-0x800000u;
    const bool include=((distance-stride)&1)==parity;
    return uint32_t(include?(n+a-1)/a:n/a+1);
}
inline uint32_t run(uint32_t distance,uint32_t mantissa,uint32_t targetParity,uint64_t steps){
    const uint32_t a=0x1000000u-mantissa;
    while(steps&&distance){
        const uint32_t q=rounded(distance,mantissa,targetParity);
        if(q==distance||q==0)return 0; // Original stagnation snap / exact target.
        if(steps==1)return q;
        const uint32_t stride=distance-q;
        if(uint64_t(stride)*a>(uint64_t(1)<<20)){
            distance=q;--steps;continue;
        }
        if(!(stride&1)){
            const uint32_t bound=lower(distance,stride,a,targetParity);
            const uint64_t n=std::min(steps,uint64_t((distance-bound)/stride)+1);
            distance-=uint32_t(n*stride);steps-=n;
        }else{
            const uint32_t q1=rounded(q,mantissa,targetParity);
            if(q1==q||q1==0)return 0; // At least two steps remain.
            const uint32_t stride1=q-q1;
            if(!(stride1&1)){distance=q;--steps;continue;}
            const uint32_t cycle=stride+stride1;
            const uint32_t b0=lower(distance,stride,a,targetParity),b1=lower(q,stride1,a,targetParity);
            const uint64_t pairs=std::min({steps/2,uint64_t((distance-b0)/cycle)+1,uint64_t((q-b1)/cycle)+1});
            distance-=uint32_t(pairs*cycle);steps-=2*pairs;
        }
    }
    return distance;
}
inline float steps(float state,float target,float decay,uint64_t count){
    const uint32_t s=bits(state)&0x7fffffu,t=bits(target)&0x7fffffu;
    const uint32_t delta=s>t?s-t:t-s;
    const uint32_t result=run(delta,(bits(decay)&0x7fffffu)|0x800000u,t&1,count);
    return value((bits(target)&0x7f800000u)|(s>t?t+result:t-result));
}
}
