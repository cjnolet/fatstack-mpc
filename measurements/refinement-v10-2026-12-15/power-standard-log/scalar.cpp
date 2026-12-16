// Standard-log/public-exp hybrids, fixed existing ratio words only.
// Public approximate functions and BSD notices are in copied FastApproxMath.h.
#include "FastApproxMath.h"
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstring>
static uint32_t bits(float x) { uint32_t u;std::memcpy(&u,&x,4);return u; }
extern "C" __attribute__((visibility("default"))) void evaluate(
    size_t count,const uint32_t* inputs,uint32_t* outputs) {
    for(size_t n=0;n<count;++n) {
        const float x=fatstackMath::fromBits(inputs[n]);
        const float p1=-.9f*static_cast<float>(std::log2(x));
        const float p2=static_cast<float>(-.9*std::log2(static_cast<double>(x)));
        const float d3=-18.f*static_cast<float>(std::log10(x));
        const float d4=static_cast<float>(-18.*std::log10(static_cast<double>(x)));
        outputs[n*5+0]=bits(fatstackMath::pow(x,-.9f));
        outputs[n*5+1]=bits(fatstackMath::exp2(p1));
        outputs[n*5+2]=bits(fatstackMath::exp2(p2));
        outputs[n*5+3]=bits(fatstackMath::decibels(d3));
        outputs[n*5+4]=bits(fatstackMath::decibels(d4));
    }
}
