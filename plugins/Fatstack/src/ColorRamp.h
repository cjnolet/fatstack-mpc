// Independently implemented coefficient interpolation and control smoothing.
// Fixed-precision control arithmetic, validated against public reference output.
#pragma once
#include <array>
#include <cmath>

namespace fatstackColor {

using Coefficients = std::array<float, 5>;

class CoefficientRamp {
public:
    // The caller supplies the initial coefficients. An identity filter is a
    // convenient local reset; the enclosing plugin's reset choice is separate.
    explicit CoefficientRamp(Coefficients initial = {1.f, 0.f, 0.f, 0.f, 0.f})
        : current_(initial) {}

    void reset(Coefficients initial) noexcept {
        resume(initial);
        bias_ = 1e-18f;
    }

    // Resuming a bypassed filter clears its histories in the caller and
    // starts the coefficient clock again; its tiny bias retains its sign.
    void resume(Coefficients newlyRequested) noexcept {
        current_ = newlyRequested;
        delta_.fill(0.f);
        remaining_ = 0;
        stopped_ = true;
    }

    // Invoke once before processing a stereo frame. If true, calculate the
    // new requested coefficients and call refresh before reading current().
    bool beginFrame() noexcept {
        const int before = remaining_;
        remaining_ = before - 1;
        return before < 2;
    }

    // period=32 is the observed explicit setting. Zero selects the fallback
    // rate: truncate(1 + sampleRate / updateFrequency), evaluated in Float.
    static int period(int explicitPeriod, float sampleRate, float updateFrequency) {
        if (explicitPeriod != 0) return explicitPeriod;
        const float frames = sampleRate / updateFrequency;
        return static_cast<int>(frames + 1.f);
    }

    void refresh(const Coefficients& target, int frames = 32) {
        if (frames <= 0) return;
        const float count = static_cast<float>(frames);
        const float reciprocal = 1.f / count;
        Coefficients difference{};
        for (unsigned j = 0; j != 5; ++j) {
            difference[j] = target[j] - current_[j];
            delta_[j] = j == 4 ? difference[j] / count
                               : difference[j] * reciprocal;
        }
        // A tiny step is discarded relative to the REQUESTED coefficient;
        // this does not snap the current coefficient to the request.
        if (std::fma(difference[0], reciprocal, target[0]) == target[0])
            delta_[0] = 0.f;
        for (unsigned j = 1; j != 5; ++j)
            if (target[j] + delta_[j] == target[j]) delta_[j] = 0.f;
        stopped_ = true;
        for (float value : delta_) stopped_ = stopped_ && value == 0.f;
        remaining_ = frames;
        bias_ = -bias_;
    }

    // Audio uses current(), with bias() added only to the current input.
    // Call endFrame after processing both channels. Histories remain clean.
    void endFrame() noexcept {
        if (!stopped_)
            for (unsigned j = 0; j != 5; ++j) current_[j] += delta_[j];
    }

    const Coefficients& current() const noexcept { return current_; }
    const Coefficients& delta() const noexcept { return delta_; }
    float bias() const noexcept { return bias_; }
    int remaining() const noexcept { return remaining_; }
    bool stopped() const noexcept { return stopped_; }

private:
    Coefficients current_{};
    Coefficients delta_{};
    int remaining_ = 0;
    bool stopped_ = true;
    float bias_ = 1e-18f;
};

// Standard integer exponentiation for an elapsed positive frame count. The
// rounding of each Float product remains part of this mathematical model.
inline float decayAcross(float perFrame, uint64_t elapsed) noexcept {
    float product = 1.f;
    while (elapsed != 0) {
        if (elapsed & 1u) product *= perFrame;
        elapsed >>= 1u;
        if (elapsed != 0) perFrame *= perFrame;
    }
    return product;
}

// Parameters of a fully sleeping filter are not stepped. On waking, elapsed
// includes the skipped frames and the current frame. Ordinary active updates
// have elapsed=1. The enclosing graph owns the predicate for full sleep.
inline float advanceControl(float previous, float requested, float perFrame,
                            uint64_t elapsed = 1) noexcept {
    if (previous == requested) return previous;
    const float decay = decayAcross(perFrame, elapsed);
    const float next = std::fma(previous - requested, decay, requested);
    return next == previous && decay > 0.f ? requested : next;
}

} // namespace fatstackColor
