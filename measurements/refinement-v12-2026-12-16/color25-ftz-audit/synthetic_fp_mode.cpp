// Own arithmetic only: no DSP/plugin/reference loading or audio rendering.
#include "../color25-direct/source-snapshot/framework/mpc_plugin.h"
#include <cstdint>
#include <cstdio>
#include <cstring>

static uint64_t fpcr() {
    uint64_t v;
    __asm__ __volatile__("mrs %0, fpcr" : "=r"(v));
    return v;
}
static void setfpcr(uint64_t v) {
    __asm__ __volatile__("msr fpcr, %0" : : "r"(v));
    __asm__ __volatile__("isb");
}
__attribute__((noinline)) static uint32_t product(uint32_t aw, uint32_t bw) {
    float a, b;
    std::memcpy(&a, &aw, sizeof(a));
    std::memcpy(&b, &bw, sizeof(b));
    volatile float x = a, y = b;
    volatile float z = x * y;
    const float result = z;
    uint32_t w;
    std::memcpy(&w, &result, sizeof(w));
    return w;
}
__attribute__((noinline)) static uint32_t productDoubleToFloat(uint64_t aw, uint64_t bw) {
    double a, b;
    std::memcpy(&a, &aw, sizeof(a));
    std::memcpy(&b, &bw, sizeof(b));
    volatile double x = a, y = b;
    volatile double p = x * y;
    volatile float z = static_cast<float>(p);
    const float result = z;
    uint32_t w;
    std::memcpy(&w, &result, sizeof(w));
    return w;
}
int main() {
    const uint32_t operands[][2] = {
        {0x00800000, 0x3f800000}, // min normal times one
        {0x00800000, 0x3f7fffff}, // exact midpoint just below min normal
        {0x00800000, 0x3f7ffffe}, // below midpoint
        {0x80800000, 0x3f7fffff}, // negative midpoint
        {0x80800000, 0x3f7ffffe}, // negative below midpoint
        {0x00800000, 0x3f000000}, // exact subnormal result
        {0x00000001, 0x4b800000}, // subnormal input times 2^24
        {0x007fffff, 0x40000000}, // largest subnormal input times two
        {0x017fffff, 0x3e800000}, // quarter-scale midpoint boundary
        {0x017ffffe, 0x3e800000}, // quarter-scale below midpoint
        {0x01800000, 0x3e800000}, // quarter-scale min normal
        {0x01ffffff, 0x3e000000}  // eighth-scale midpoint boundary
    };
    const uint64_t doubleOperands[][2] = {
        {0x3810000000000000ULL, 0x3ff0000000000000ULL}, // min normal
        {0x380fffffffffffffULL, 0x3ff0000000000000ULL}, // just below min normal
        {0x3810000000000001ULL, 0x3ff0000000000000ULL}, // just above min normal
        {0x380fffffe0000000ULL, 0x3ff0000000000000ULL}, // midpoint
        {0x380fffffdfffffffULL, 0x3ff0000000000000ULL}, // just below midpoint
        {0x380fffffe0000001ULL, 0x3ff0000000000000ULL}, // just above midpoint
        {0xb80fffffe0000000ULL, 0x3ff0000000000000ULL}, // negative midpoint
        {0xb80fffffdfffffffULL, 0x3ff0000000000000ULL}, // negative below midpoint
        {0xb80fffffe0000001ULL, 0x3ff0000000000000ULL}, // negative above midpoint
        {0x382fffffe0000000ULL, 0x3fd0000000000000ULL}, // quarter at midpoint
        {0x383fffffe0000000ULL, 0x3fc0000000000000ULL}  // eighth at midpoint
    };
    const uint64_t original = fpcr();
    const uint64_t clearFz = original & ~(uint64_t(1) << 24);
    std::printf("{\"original_fpcr\":\"%016llx\",\"rows\":[", (unsigned long long) original);
    bool first = true;
    for (const auto& ab : operands) {
        setfpcr(clearFz);
        const uint32_t gradual = product(ab[0], ab[1]);
        uint32_t sdk;
        uint64_t active;
        {
            mpc::ScopedDenormalsOff scope;
            active = fpcr();
            sdk = product(ab[0], ab[1]);
        }
        const uint64_t restored = fpcr();
        std::printf("%s{\"a\":\"%08x\",\"b\":\"%08x\",\"gradual\":\"%08x\",\"SDK_FZ\":\"%08x\",\"active_fpcr\":\"%016llx\",\"restored_fpcr\":\"%016llx\"}", first ? "" : ",", ab[0], ab[1], gradual, sdk, (unsigned long long) active, (unsigned long long) restored);
        first = false;
    }
    std::printf("],\"double_product_to_float_rows\":[");
    first = true;
    for (const auto& ab : doubleOperands) {
        setfpcr(clearFz);
        const uint32_t gradual = productDoubleToFloat(ab[0], ab[1]);
        uint32_t sdk;
        uint64_t active;
        {
            mpc::ScopedDenormalsOff scope;
            active = fpcr();
            sdk = productDoubleToFloat(ab[0], ab[1]);
        }
        const uint64_t restored = fpcr();
        std::printf("%s{\"a\":\"%016llx\",\"b\":\"%016llx\",\"gradual\":\"%08x\",\"SDK_FZ\":\"%08x\",\"active_fpcr\":\"%016llx\",\"restored_fpcr\":\"%016llx\"}", first ? "" : ",", (unsigned long long) ab[0], (unsigned long long) ab[1], gradual, sdk, (unsigned long long) active, (unsigned long long) restored);
        first = false;
    }
    setfpcr(original);
    std::printf("],\"final_fpcr\":\"%016llx\"}\n", (unsigned long long) fpcr());
}
