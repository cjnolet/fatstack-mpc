// Independent public fastapprox + elementary compressor/soft-clip equations.
#pragma once
#include "FastApproxMath.h"
#include <algorithm>
#include <cmath>
#include <limits>
namespace fatstackDynamics {
// Keep ordinary Float results unchanged. A finite input can overflow a gain
// multiplication; contain that overflow before it reaches the detector state.
inline float finiteSample(float input) {
    if(std::isfinite(input))return input;
    if(std::isnan(input))return 0.f;
    return std::copysign(std::numeric_limits<float>::max(),input);
}
inline float multiply(float input,float gain) {
    return finiteSample(input*gain);
}
inline float threshold(float fatness) {
    volatile float attenuation=34.f*fatness;
    volatile float decibels=-1.f-attenuation;
    return fatstackMath::pow(10.f,decibels/20.f);
}
inline double decay(bool rising) {
    const float seconds=rising?.00269f:.0329f;
    return static_cast<float>(std::exp(-1.0/double(44100.f*seconds)));
}
inline double envelope(double previous,float input) {
    if(!std::isfinite(previous))previous=0.;
    const double level=finiteSample(input);
    return std::fma(previous-level,decay(level>previous),level);
}
inline float reduction(float level,float threshold) {
    if(std::isnan(level)||!(threshold>0.f)||!std::isfinite(threshold))return 1.f;
    level=finiteSample(level);
    if(threshold>level)return 1.f;
    const float ratio=finiteSample(level/threshold);
    if(!(ratio>0.f))return 0.f;
    const float logarithm=fatstackMath::log2(ratio);
    return fatstackMath::exp2(std::fma(.1f,logarithm,-logarithm));
}
inline float softClip(float input,float knee) {
    input=finiteSample(input);
    knee=std::isfinite(knee)?std::clamp(knee,0.f,1.f):1.f;
    if(std::abs(input)<knee)return input;
    const float span=1.f-knee;
    if(!(span>0.f))return std::clamp(input,-1.f,1.f);
    const float above=(std::abs(input)-knee)/span;
    const float magnitude=std::fma(std::tanh(above),span,knee);
    return std::copysign(magnitude,input);
}
}
