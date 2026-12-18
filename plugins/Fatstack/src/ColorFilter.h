// Independently expressed arithmetic model for a public RBJ peaking filter.
// No measured coefficient tables; targets are calculated from the controls.
// Uses the repository's BSD-licensed public fastapprox implementation.
#pragma once
#include "FastApproxMath.h"
#include <algorithm>
#include <array>
#include <cmath>

namespace fatstackColor {

inline double octaveBandwidth(float qValue) {
    if(qValue==0.f)return 0.;
    const double q=qValue;
    const double square=q*q;
    const double denominator=std::fma(q,q,square);
    const double u=std::fma(square,2.,1.)/denominator;
    const float twice=static_cast<float>(u+u);
    double root=0.;
    if(twice>0.f){
        const float squared=fatstackMath::pow(twice,2.f);
        const float discriminant=static_cast<float>(std::fma(double(squared),.25,-1.));
        if(discriminant>0.f)root=fatstackMath::pow(discriminant,.5f);
    }
    return fatstackMath::log2(static_cast<float>(u+root));
}

inline float amplitude(float gainDb) {
    const float exponent=static_cast<float>(double(gainDb)*.025);
    return fatstackMath::exp2(exponent*3.32192809488736234787f);
}

inline std::array<float,5> peaking(double sampleRate,float frequency,
                                   float gainDb,float qValue) {
    constexpr double pi=3.14159265358979323846;
    constexpr double halfLn2=.346573590279972654708616060729;
    const double bounded=std::max(20.,std::min(std::fma(sampleRate,.5,-100.),double(frequency)));
    const double omega=(bounded*(2.*pi))/sampleRate;
    const double sine=std::sin(omega),cosine=std::cos(omega);
    const double a=amplitude(gainDb);
    const double bandwidth=octaveBandwidth(qValue);
    const double argument=((omega*halfLn2)*bandwidth)/sine;
    const double alpha=std::sinh(argument)*sine;
    const double reciprocal=1./(alpha/a+1.);
    const double middle=cosine*-2.;
    const double b0=std::fma(alpha,a,1.);
    const double b2=std::fma(-alpha,a,1.);
    const double a2=1.-alpha/a;
    return {static_cast<float>(b0*reciprocal),static_cast<float>(middle*reciprocal),
            static_cast<float>(b2*reciprocal),static_cast<float>(middle*reciprocal),
            static_cast<float>(a2*reciprocal)};
}

} // namespace fatstackColor
