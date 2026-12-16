// One generic five-Float TDF2 graph. No target formula, forcing or coefficient table.
#include <cmath>
#include <cstdint>
#include <cstring>
#include <cfenv>
#include <limits>
#pragma STDC FENV_ACCESS ON

static float as_float(uint32_t u) { float x; std::memcpy(&x,&u,4); return x; }
static uint32_t as_word(float x) { uint32_t u; std::memcpy(&u,&x,4); return u; }
static bool finite_word(uint32_t u) { return (u&0x7f800000u)!=0x7f800000u; }
static uint64_t control_word() {
#if defined(__aarch64__)
    uint64_t v;__asm__ __volatile__("mrs %0, fpcr":"=r"(v)::"memory");return v;
#elif defined(__x86_64__)
    uint32_t v;__asm__ __volatile__("stmxcsr %0":"=m"(v)::"memory");return v;
#else
    return 0;
#endif
}
static void set_control_word(uint64_t v) {
#if defined(__aarch64__)
    __asm__ __volatile__("msr fpcr, %0\n\tisb"::"r"(v):"memory");
#elif defined(__x86_64__)
    uint32_t w=uint32_t(v);__asm__ __volatile__("ldmxcsr %0"::"m"(w):"memory");
#else
    (void)v;
#endif
}

struct GradualScope {
    uint64_t before=0,active=0; int error=0;
    GradualScope() {
        if(std::fegetround()!=FE_TONEAREST) {error=1;return;}
#if defined(__aarch64__)
        before=control_word();
        // Unsupported alternate-input/AH modes must be disclosed, never guessed.
        if(before&((3ull<<22)|3ull)) {error=2;return;}
        active=before&~(1ull<<24);
        set_control_word(active);
#elif defined(__x86_64__)
        uint32_t v=uint32_t(control_word());before=v;
        if(before&(3u<<13)) {error=2;return;}
        v&=~0x8040u;active=v;set_control_word(active);
#else
        error=3;
#endif
    }
    ~GradualScope() {
        if(error)return;
        set_control_word(before);
    }
};

extern "C" int render_words(uint64_t count,const uint32_t* input,uint32_t* output,
 const uint32_t* coefficients,const uint32_t* initial,uint64_t* environment) {
    static_assert(sizeof(float)==4 && std::numeric_limits<float>::is_iec559,"binary32 required");
    GradualScope scope;environment[0]=scope.before;environment[1]=scope.active;environment[2]=scope.error;
    if(scope.error)return scope.error;
    for(int k=0;k<5;++k)if(!finite_word(coefficients[k]))return 4;
    for(int k=0;k<2;++k)if(!finite_word(initial[k]))return 4;
    const float b0=as_float(coefficients[0]),b1=as_float(coefficients[1]),b2=as_float(coefficients[2]);
    const float a1=as_float(coefficients[3]),a2=as_float(coefficients[4]);
    float s1=as_float(initial[0]),s2=as_float(initial[1]);
    for(uint64_t n=0;n<count;++n) {
        if(!finite_word(input[n]))return 5;
        const float x=as_float(input[n]);
        const float y=std::fma(b0,x,s1);if(!std::isfinite(y))return 6;
        const float inner=std::fma(b1,x,s2);if(!std::isfinite(inner))return 6;
        const float next1=std::fma(-a1,y,inner);if(!std::isfinite(next1))return 6;
        const float product=b2*x;if(!std::isfinite(product))return 6;
        const float next2=std::fma(-a2,y,product);if(!std::isfinite(next2))return 6;
        output[n]=as_word(y);s1=next1;s2=next2;
    }
    return 0;
}

extern "C" int scalar_words(uint64_t count,const uint32_t* input,uint32_t* output,
 uint32_t shift,uint32_t model,uint64_t* environment) {
    GradualScope scope;environment[0]=scope.before;environment[1]=scope.active;environment[2]=scope.error;
    if(scope.error)return scope.error;
    if(shift>126||model>2)return 7;
    const float gain=std::ldexp(1.0f,-int(shift));
    for(uint64_t n=0;n<count;++n) {
        const uint32_t u=input[n];if(!finite_word(u))return 5;
        const float x=as_float(u);
        // Double evaluates this Float * power2 product exactly, including below binary32 range.
        const double exact=std::ldexp(double(x),-int(shift));
        if(model==2 && std::fabs(exact)<std::ldexp(1.0,-126)) {output[n]=u&0x80000000u;continue;}
        const float y=x*gain;uint32_t v=as_word(y);if(!finite_word(v))return 6;
        if(model==1 && (v&0x7f800000u)==0)v&=0x80000000u;
        output[n]=v;
    }
    return 0;
}

extern "C" int fp_control_probe(uint64_t* report) {
    // This synthetic-only control proves the compiled scope handles a caller
    // with flush enabled, including a denormal input, and restores it exactly.
    const uint64_t original=control_word();uint64_t forced=original;
#if defined(__aarch64__)
    if(original&((3ull<<22)|3ull))return 8;
    forced|=1ull<<24;
#elif defined(__x86_64__)
    if(original&(3u<<13))return 8;
    forced|=0x8040u;
#else
    return 3;
#endif
    set_control_word(forced);
    const uint32_t input[2]={0x00800000u,0x00000002u};uint32_t output[2]={0,0};uint64_t env[3]={0,0,0};
    const int error=scalar_words(2,input,output,1,0,env);
    const uint64_t after=control_word();set_control_word(original);const uint64_t restored=control_word();
    report[0]=original;report[1]=forced;report[2]=env[0];report[3]=env[1];
    report[4]=after;report[5]=restored;report[6]=output[0];report[7]=output[1];
    if(error)return error;
    if(env[0]!=forced || after!=forced || restored!=original)return 9;
#if defined(__aarch64__)
    if(env[1]!=(forced&~(1ull<<24)))return 9;
#elif defined(__x86_64__)
    if(env[1]!=(forced&~0x8040ull))return 9;
#endif
    if(output[0]!=0x00400000u || output[1]!=0x00000001u)return 10;
    return 0;
}
