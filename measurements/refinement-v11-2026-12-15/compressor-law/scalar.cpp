#include "FastApproxMath.h"
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <limits>

static uint32_t word(float x) { uint32_t u; std::memcpy(&u,&x,4); return u; }
// No plugin, audio buffer, state update, fitted constant or reference loading.
// Every hypothesis uses the SAME double source-ratio unity branch.
extern "C" void evaluate(size_t n,const double* envelope,const float* threshold,
                         uint32_t* out) {
    constexpr double L=1.011566162109375, C=.9885520935058594;
    constexpr double P=L*C, N=P*P;
    for(size_t i=0;i<n;++i) {
        const double E=envelope[i], T=double(threshold[i]);
        const double effectiveT=T*N;
        const double ratio=E/effectiveT;
        const float ratio32=static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max())));
        const float E32=static_cast<float>(E);
        const float effectiveT32=static_cast<float>(effectiveT);
        const float normalizedE32=static_cast<float>(E/N);
        const float N32=static_cast<float>(N);
        const float logE=fatstackMath::log2(E32);
        const float logEffectiveT=fatstackMath::log2(effectiveT32);
        const float logT=fatstackMath::log2(threshold[i]);
        const float logNormalizedE=fatstackMath::log2(normalizedE32);
        const float logN=fatstackMath::log2(N32);
        const float d1=logEffectiveT-logE;
        const float d2=logT-logNormalizedE;
        const float sum3=logT+logN;
        const float d3=sum3-logE;
        const float p1=.9f*d1, p2=.9f*d2, p3=.9f*d3;
        const float values[4]={fatstackMath::pow(ratio32,-.9f),
            fatstackMath::exp2(p1),fatstackMath::exp2(p2),fatstackMath::exp2(p3)};
        for(int h=0;h<4;++h)out[4*i+h]=word(ratio>1 ? values[h] : 1.f);
    }
}
