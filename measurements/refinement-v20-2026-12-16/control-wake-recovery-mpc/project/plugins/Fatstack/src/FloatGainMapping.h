// Copyright (c) 2026 Corey Nolet. MIT licensed; see project LICENSE.
#pragma once
#include <algorithm>
#include <cmath>

namespace fatstackParameters {
// This is the existing explicit float Gain decoding operation.
inline float gainPlain(float normalized) {
    if (!std::isfinite(normalized)) return 0.f;
    return std::fma(72.f, std::clamp(normalized, 0.f, 1.f), -36.f);
}
// Keep a representable plain target through a normalized parameter interface.
// The ordinary inverse can miss its float preimage by one normalized ULP.
// No table, target offset or audio correction is used. For older plain values
// outside the generated image, select the nearest representable dB target.
inline float gainNormalised(float plain) {
    if (!std::isfinite(plain)) return .5f;
    if (plain <= -36.f) return 0.f;
    if (plain >= 36.f) return 1.f;
    const float initial = std::clamp((plain + 36.f) / 72.f, 0.f, 1.f);
    const float candidates[] = {initial, std::nextafter(initial, 0.f),
                               std::nextafter(initial, 1.f)};
    float best = initial;
    double error = std::abs(double(gainPlain(best)) - double(plain));
    for (float candidate : candidates) {
        const double other = std::abs(double(gainPlain(candidate)) - double(plain));
        const double distance = std::abs(double(candidate) - double(initial));
        const double bestDistance = std::abs(double(best) - double(initial));
        if (other < error || (other == error && (distance < bestDistance
            || (distance == bestDistance && candidate < best)))) {
            best = candidate; error = other;
        }
    }
    return best;
}
}
