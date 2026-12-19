#pragma once
#include <algorithm>
#include <array>
#include <cmath>

// Standard normalized RBJ high-pass response, with a fixed Q of 0.67.
// Calculations use double precision; the stored coefficients are Float.
namespace fatstackHighpass {
using Coefficients = std::array<float, 5>;
inline Coefficients target(double sampleRate, float requestedFrequency) {
    constexpr double tau = 6.283185307179586476925286766559;
    const double frequency = std::max(20.0,
        std::min(double(requestedFrequency), 0.5 * sampleRate - 100.0));
    const double w = frequency * tau / sampleRate;
    const double cosine = std::cos(w);
    const double alpha = std::sin(w) * (1.0 / 1.34);
    const double normalization = 1.0 / (1.0 + alpha);
    const double halfNumerator = std::fma(cosine, 0.5, 0.5);
    return {float(halfNumerator * normalization),
        float(-(cosine + 1.0) * normalization),
        float(halfNumerator * normalization),
        float((-2.0 * cosine) * normalization),
        float((1.0 - alpha) * normalization)};
}
}
