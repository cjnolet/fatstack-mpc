#pragma once
#include <cstdint>
namespace fatstackControls {
// A sleeping control advances once with the elapsed-time Float decay.
// Repeated per-frame smoothing has different rounding and is not equivalent.
inline float elapsedDecay(float decay,uint64_t frames) {
    float factor=1.f,base=decay;
    while(frames) {
        if(frames&1u)factor*=base;
        frames>>=1u;
        if(frames)base*=base;
    }
    return factor;
}
}
