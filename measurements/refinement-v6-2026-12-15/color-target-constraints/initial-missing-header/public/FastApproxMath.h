/*
 * Adapted from fastapprox, revision 259f553d6f8463e4cb4ad5d0275bf2960ae98e41.
 * https://github.com/etheory/fastapprox (fastapprox/src/{fastexp,fastlog,fastpow}.h)
 * Explicit float operation order preserves measured behavior without enabling
 * fast-math globally, which would invalidate the plugin's finite-value guards.
 *
 * Copyright (c) 2011, Paul Mineiro
 * All rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 *
 *   * Redistributions of source code must retain the above copyright notice,
 *     this list of conditions and the following disclaimer.
 *   * Redistributions in binary form must reproduce the above copyright notice,
 *     this list of conditions and the following disclaimer in the documentation
 *     and/or other materials provided with the distribution.
 *   * Neither the name of Paul Mineiro nor the names of its contributors
 *     may be used to endorse or promote products derived from this software
 *     without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
 * AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
 * IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
 * ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
 * LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
 * CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
 * SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
 * INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
 * CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
 * ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF
 * THE POSSIBILITY OF SUCH DAMAGE.
 */
#pragma once
#include <cmath>
#include <cstdint>
#include <cstring>

namespace fatstackMath {
inline float fromBits(uint32_t bits) {
    float value;
    std::memcpy(&value, &bits, sizeof value);
    return value;
}
// Internal domain: finite p in [-126, 127].
inline float exp2(float p) {
    const float offset = p < 0.f ? 1.f : 0.f;
    const float clipped = p < -126.f ? -126.f : p;
    const float z = (clipped - static_cast<float>(static_cast<int>(clipped))) + offset;
    const float base = clipped + 121.2740575f;
    const float curved = std::fma(z, -1.49012907f, base);
    const float value = curved + 27.7280233f / (4.84252568f - z);
    return fromBits(static_cast<uint32_t>(value * 8388608.f));
}
// Internal domain: positive finite x.
inline float log2(float x) {
    uint32_t bits;
    std::memcpy(&bits, &x, sizeof bits);
    const float mantissa = fromBits((bits & 0x007fffffu) | 0x3f000000u);
    const float y = static_cast<float>(bits) * 1.1920928955078125e-7f;
    return std::fma(mantissa, -1.498030302f, y - 124.22551499f)
        + (-1.72587999f) / (mantissa + .3520887068f);
}
inline float pow(float x, float exponent) { return exp2(exponent * log2(x)); }
inline float decibels(float value) { return exp2(value * .16609640474436812f); }
}
