#pragma once
#include "HighpassTarget.h"
#include "FastApproxMath.h"
#include <cmath>

namespace fatstackHighpass {
// A nominal ten-millisecond smoothing coefficient is specified at 44.1 kHz.
// Convert its logarithm to the running rate using the public fastapprox math.
inline float controlDecay(double sampleRate) {
    const float nominal = static_cast<float>(std::exp(-1.0 / (44100.0 * .010)));
    const float exponent = (fatstackMath::log2(nominal) * 44100.f)
        / static_cast<float>(sampleRate);
    return fatstackMath::exp2(exponent);
}

// The initial 44.1 kHz construction requests 22 kHz, which is clamped to
// Nyquist minus 100 Hz. A changed preparation rate seeds the final response.
// The original Float ramp accumulates 32 additions and retains that endpoint.
struct Stage {
    Coefficients coefficients{};
    Coefficients increment{};
    unsigned remaining = 0;
    void reset(double sampleRate, float frequency) {
        const auto final = target(sampleRate, frequency);
        const bool constructorRate = sampleRate == 44100.0;
        coefficients = constructorRate ? target(44100.0, 22000.f) : final;
        increment = {};
        remaining = constructorRate ? 32 : 0;
        if (remaining)
            for (unsigned j = 0; j < coefficients.size(); ++j)
                increment[j] = (final[j] - coefficients[j]) / 32.f;
    }
    void endActiveFrame() {
        if (!remaining) return;
        for (unsigned j = 0; j < coefficients.size(); ++j)
            coefficients[j] += increment[j];
        --remaining;
    }
};
}
