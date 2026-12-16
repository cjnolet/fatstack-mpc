// Research scalar constraints only. No audio/plugin renderer or proprietary code.
// Public BSD-3-Clause math is included with its full notice in FastApproxMath.h.
#include "FastApproxMath.h"
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstring>

static uint32_t bits(float x) { uint32_t u; std::memcpy(&u,&x,4); return u; }
static float from(uint32_t u) { float x; std::memcpy(&x,&u,4); return x; }

extern "C" void negative_power_grid(uint32_t first,size_t count,uint32_t* output) {
    for(size_t n=0;n<count;++n) output[n]=bits(fatstackMath::pow(from(first+uint32_t(n)),-.9f));
}

extern "C" void public_nodes(double* output) {
    const float B=fatstackMath::decibels(1.f),L=1.011566162109375f,C=.9885520935058594f;
    const double P=double(L)*double(C),normal=P*P;
    const double values[]={fatstackMath::decibels(0.f),B,L,C,P,normal,
        double(float(P)),double(float(normal)),double(B)*P,
        fatstackMath::decibels(.1f),fatstackMath::decibels(-.1f),
        fatstackMath::decibels(-100.f),std::pow(10.,-34.*0./20.),
        .00839442,1.-double(float(std::exp(-1./(.0329*44100.))))};
    std::copy(values,values+15,output);
}

// All float states/levels in conservative word intervals are enumerated. This
// avoids assuming monotonicity of a rounded difference/FMA update. These scalar
// intervals are not selected latent states and never synthesize a waveform.
static bool step(float stateLow,float stateHigh,float levelLow,float levelHigh,
                 double attack,double release,int arithmetic,
                 float& nextLow,float& nextHigh,uint64_t* stats) {
    const uint32_t sl=bits(stateLow),sh=bits(stateHigh),ll=bits(levelLow),lh=bits(levelHigh);
    const uint64_t sc=uint64_t(sh)-sl+1,lc=uint64_t(lh)-ll+1;
    stats[0]=std::max(stats[0],sc);stats[1]=std::max(stats[1],lc);stats[2]+=sc*lc;
    if(sc>100000 || lc>1000 || sc*lc>1000000) return false;
    uint32_t minimum=0x7f800000,maximum=0;
    for(uint64_t s=sl;s<=sh;++s)for(uint64_t l=ll;l<=lh;++l) {
        const float state=from(uint32_t(s)),level=from(uint32_t(l));
        const double coefficient=level>state?attack:release;
        float next;
        if(arithmetic==0) next=std::fma(float(coefficient),level-state,state);
        else next=std::fma(float(1.-coefficient),state-level,level);
        minimum=std::min(minimum,bits(next));maximum=std::max(maximum,bits(next));
    }
    nextLow=from(minimum);nextHigh=from(maximum);return true;
}

extern "C" int float_envelope_bounds(size_t count,const double* levelLow,const double* levelHigh,
        double attack,double release,int arithmetic,double* output,uint64_t* stats) {
    stats[0]=stats[1]=stats[2]=0;
    float low=0,high=0;
    for(size_t n=0;n<count;++n) {
        float nextLow,nextHigh;
        if(!step(low,high,float(levelLow[n]),float(levelHigh[n]),attack,release,arithmetic,nextLow,nextHigh,stats))
            return int(n)+1;
        low=nextLow;high=nextHigh;output[2*n]=low;output[2*n+1]=high;
    }
    return 0;
}
