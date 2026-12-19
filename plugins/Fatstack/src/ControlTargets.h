// Float rounding boundaries are part of the control target contract.
#pragma once
#include "FastApproxMath.h"
namespace fatstackControls {
inline float fraction(float percent) {
    return percent*.01f;
}
inline float makeup(float percent) {
    volatile float product=percent*39.f;
    volatile float scaled=product*.01f;
    return 1.f+scaled;
}
inline float colorFrequency(float fraction) {
    if(fraction<=0.f)return 40.f;
    volatile float scaled=6680.f*fatstackMath::pow(fraction,3.219f);
    return scaled+40.f;
}
}
