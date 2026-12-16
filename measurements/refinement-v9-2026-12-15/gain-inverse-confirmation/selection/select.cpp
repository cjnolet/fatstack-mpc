#include "FastApproxMath.h"
#include <cmath>
#include <cstdint>
#include <cstring>

static uint32_t bits(float value) {
    uint32_t result;
    std::memcpy(&result, &value, sizeof result);
    return result;
}

// Public parameter/math nodes only. No processor, audio, reference code or state.
extern "C" __attribute__((visibility("default"))) void parameter_nodes(
    uint32_t normalizedBits, uint32_t* output) {
    const float n = fatstackMath::fromBits(normalizedBits);
    const float direct = std::fma(72.f, n, -36.f);
    const float inverse = (direct + 36.f) / 72.f;
    const float old = std::fma(72.f, inverse, -36.f);
    const float centered = 72.f * (n - .5f);
    const float unfused = 72.f * n - 36.f;
    const float values[] = {n, direct, inverse, old, fatstackMath::decibels(direct),
                            fatstackMath::decibels(old), centered, unfused};
    for (int i = 0; i < 8; ++i) output[i] = bits(values[i]);
}
