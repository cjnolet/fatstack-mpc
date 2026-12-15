#include "public/fastpow.h"
#include "adapted/FastApproxMath.h"
#include <cmath>
#include <cstdint>
#include <cstring>
#include <iomanip>
#include <iostream>

static uint32_t word(float value) {
    uint32_t bits; std::memcpy(&bits,&value,sizeof bits); return bits;
}

int main() {
    std::cout << std::setprecision(17);
    const float strictLog2 = fastlog2(2.f);
    const float adaptedLog2 = fatstackMath::log2(2.f);
    const float strictLog = fastlog(2.f);
    const float adaptedLog = .69314718f * adaptedLog2;
    std::cout << "{\"log_nodes\":{"
        << "\"upstream_strict_log2_2\":" << strictLog2
        << ",\"upstream_strict_log2_2_bits\":" << word(strictLog2)
        << ",\"adapted_FMA_log2_2\":" << adaptedLog2
        << ",\"adapted_FMA_log2_2_bits\":" << word(adaptedLog2)
        << ",\"upstream_strict_natural_log_2\":" << strictLog
        << ",\"upstream_strict_natural_log_2_bits\":" << word(strictLog)
        << ",\"adapted_FMA_natural_log_2\":" << adaptedLog
        << ",\"adapted_FMA_natural_log_2_bits\":" << word(adaptedLog)
        << ",\"standard_double_log_2\":" << std::log(2.)
        << "},\"colors\":[";
    bool first=true;
    for (float color : {.5f,.75f,1.f}) {
        if (!first) std::cout << ',';
        first=false;
        const float exponent=.2f*color;
        const float strictA=fastpow(10.f,exponent);
        const float adaptedA=fatstackMath::pow(10.f,exponent);
        const float oldV3A=fatstackMath::pow(10.f,(8.f*color)*.025f);
        const float dbA=fatstackMath::decibels(4.f*color);
        std::cout << "{\"color\":" << color
            << ",\"exponent\":" << exponent << ",\"exponent_bits\":" << word(exponent)
            << ",\"upstream_strict_pow10\":" << strictA << ",\"upstream_strict_pow10_bits\":" << word(strictA)
            << ",\"adapted_FMA_pow10\":" << adaptedA << ",\"adapted_FMA_pow10_bits\":" << word(adaptedA)
            << ",\"old_v3_adapted_gain_times025\":" << oldV3A << ",\"old_v3_adapted_gain_times025_bits\":" << word(oldV3A)
            << ",\"adapted_db_half_gain\":" << dbA << ",\"adapted_db_half_gain_bits\":" << word(dbA)
            << ",\"standard_double_pow10\":" << std::pow(10.,.2*double(color)) << '}';
    }
    std::cout << "]}\n";
}
