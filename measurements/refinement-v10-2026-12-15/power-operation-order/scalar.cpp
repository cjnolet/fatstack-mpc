// Bounded operation-order probe of owned/public fastapprox expressions.
// Constants and decoding come from copied FastApproxMath.h (BSD-3-Clause).
// No plugin or audio code is linked. Explicit float intermediates; contraction off.
#include "FastApproxMath.h"
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstring>

static uint32_t bits(float x) { uint32_t u; std::memcpy(&u,&x,4);return u; }

static float logarithm(float x,int order) {
    const uint32_t u=bits(x);
    const float m=fatstackMath::fromBits((u&0x007fffffu)|0x3f000000u);
    const float y=static_cast<float>(u)*1.1920928955078125e-7f;
    const float shifted=y-124.22551499f;
    const float denominator=m+.3520887068f;
    const float rational=1.72587999f/denominator;
    if(order==0) return std::fma(m,-1.498030302f,shifted)-rational;
    if(order==1) {
        const float product=1.498030302f*m;
        const float linear=shifted-product;
        return linear-rational;
    }
    if(order==2) {
        const float first=shifted-rational;
        return std::fma(m,-1.498030302f,first);
    }
    const float product=1.498030302f*m;
    const float sum=product+rational;
    return shifted-sum;
}

static float exponential(float p,int order) {
    const float offset=p<0.f?1.f:0.f;
    const float clipped=p< -126.f? -126.f:p;
    const float z=(clipped-static_cast<float>(static_cast<int>(clipped)))+offset;
    const float base=clipped+121.2740575f;
    const float denominator=4.84252568f-z;
    const float rational=27.7280233f/denominator;
    float value;
    if(order==0) {
        const float curved=std::fma(z,-1.49012907f,base);
        value=curved+rational;
    } else if(order==1) {
        const float first=base+rational;
        value=std::fma(z,-1.49012907f,first);
    } else {
        const float first=base+rational;
        const float product=1.49012907f*z;
        value=first-product;
    }
    const float encoded=value*8388608.f;
    return fatstackMath::fromBits(static_cast<uint32_t>(encoded));
}

extern "C" __attribute__((visibility("default"))) void evaluate(
    size_t count,const uint32_t* input,uint32_t* output,uint32_t* positive) {
    for(size_t n=0;n<count;++n) {
        const float x=fatstackMath::fromBits(input[n]);
        positive[n]=bits(fatstackMath::pow(x,-.9f));
        for(int l=0;l<4;++l) {
            const float logarithm_value=logarithm(x,l);
            const float p=-.9f*logarithm_value;
            for(int e=0;e<3;++e)
                output[n*12+l*3+e]=bits(exponential(p,e));
        }
    }
}
