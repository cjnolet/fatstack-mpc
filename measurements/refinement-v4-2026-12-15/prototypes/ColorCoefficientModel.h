#pragma once

// Experimental float coefficient model for the identified 44.1–96 kHz band.
// Higher/lower rates retain the double coefficient path. The caller checks
// coefficient stability before every audio sample and retains a safe fallback.
#include "FastApproxMath.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>

namespace fatstackDsp {
class ColorCoefficientState {
public:
    using Coefficients = std::array<float, 5>; // b0,b1,b2,a1,a2; a0=1

    void reset() {
        current_ = target_ = {1.f, 0.f, 0.f, 0.f, 0.f};
        delta_.fill(0.f);
        previousRequestedColor_ = 0.f;
        firstFrame_ = true;
    }

    static float frequency(float color) {
#if defined(__clang__)
#pragma clang fp contract(off)
#endif
        if (color <= 0.f) return 40.f;
        return 40.f + 6680.f * fatstackMath::pow(color, 3.219f);
    }

    static Coefficients calculate(double rate, float frequencyState, float gainDbState) {
#if defined(__clang__)
#pragma clang fp contract(off)
#endif
        if (gainDbState == 0.f) return {1.f, 0.f, 0.f, 0.f, 0.f};
        // The existing .45*rate clamp is preserved outside the measured rates.
        const double omega = 6.283185307179586476925286766559
            * std::min(double(frequencyState), rate * .45) / rate;
        const float w = static_cast<float>(omega);
        const float sine = std::sin(w), cosine = std::cos(w);
        const float amplitude = std::sqrt(fatstackMath::decibels(gainDbState));
        const float alpha = sine * std::sinh(static_cast<float>(std::log(2.0))
            * .5f * 1.893f * w / sine);
        const float divisor = 1.f + alpha / amplitude;
        const float scale = 1.f / divisor;
        return {(1.f + alpha * amplitude) * scale, -2.f * cosine * scale,
                (1.f - alpha * amplitude) * scale, -2.f * cosine * scale,
                (1.f - alpha / amplitude) * scale};
    }

    // Call after smoothing frequency/gain for this sample and detecting the
    // legacy first-audio activation. absoluteFrame never resets at host calls.
    void beginSample(double rate, float frequencyState, float gainDbState,
                     float requestedColor, uint64_t absoluteFrame,
                     bool firstAudioActivation) {
#if defined(__clang__)
#pragma clang fp contract(off)
#endif
        if ((absoluteFrame & 31u) == 0) {
            target_ = calculate(rate, frequencyState, gainDbState);
            for (size_t k = 0; k < current_.size(); ++k)
                delta_[k] = (target_[k] - current_[k]) * (1.f / 32.f);
        }
        const bool colorActivation = previousRequestedColor_ == 0.f && requestedColor != 0.f;
        if (firstFrame_ || firstAudioActivation || colorActivation) {
            current_ = target_ = calculate(rate, frequencyState, gainDbState);
            delta_.fill(0.f);
        }
        previousRequestedColor_ = requestedColor;
        firstFrame_ = false;
    }

    const Coefficients& coefficients() const { return current_; }
    bool isStable() const {
        for (float value : current_) if (!std::isfinite(value)) return false;
        const double a1 = current_[3], a2 = current_[4];
        return 1 + a1 + a2 > 0 && 1 - a1 + a2 > 0 && std::abs(a2) < 1;
    }

    // Call once after processing BOTH channels for this sample, even when
    // audio is inactive. Do not snap to target at the end of the32-sample ramp.
    void endSample() {
        for (size_t k = 0; k < current_.size(); ++k) current_[k] += delta_[k];
    }

private:
    Coefficients current_{1.f, 0.f, 0.f, 0.f, 0.f};
    Coefficients target_{1.f, 0.f, 0.f, 0.f, 0.f};
    Coefficients delta_{};
    float previousRequestedColor_ = 0.f;
    bool firstFrame_ = true;
};
}
