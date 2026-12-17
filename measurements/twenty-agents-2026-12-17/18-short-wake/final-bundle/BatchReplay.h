#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>

namespace batchReplay {
inline float literal(float s,float t,float d,uint64_t n){
    for(uint64_t i=0;i<n;++i){s=smoothFloat(s,t,d);if(std::memcmp(&s,&t,4)==0)break;}
    return s;
}
// Raw FMA stalls remain stalled. Repairing a stall at a batch boundary gives
// exactly the state of the original per-step stagnation-to-target rule.
inline float steps(float s,float t,float d,uint64_t n){
    if(!std::isfinite(s)||!std::isfinite(t)||!std::isfinite(d))return literal(s,t,d,n);
    while(n){
        const uint64_t count=std::min(n,uint64_t(16));
        for(uint64_t i=1;i<count;++i)s=std::fma(d,s-t,t);
        const float previous=s;
        s=std::fma(d,s-t,t);
        if(s==previous)s=t;
        n-=count;
        if(std::memcmp(&s,&t,4)==0)break;
    }
    return s;
}
struct Pair {float a,b;};
inline Pair pair(float a,float ta,float b,float tb,float d,uint64_t n){
    if(!std::isfinite(a)||!std::isfinite(ta)||!std::isfinite(b)||!std::isfinite(tb)||!std::isfinite(d))
        return {literal(a,ta,d,n),literal(b,tb,d,n)};
#if defined(__clang__) && __has_builtin(__builtin_elementwise_fma)
    typedef float Float2 __attribute__((ext_vector_type(2)));
    Float2 state={a,b};const Float2 targets={ta,tb},decays={d,d};
    while(n){
        const uint64_t count=std::min(n,uint64_t(16));
        for(uint64_t i=1;i<count;++i){const Float2 difference=state-targets;state=__builtin_elementwise_fma(decays,difference,targets);}
        const Float2 previous=state,difference=state-targets;
        state=__builtin_elementwise_fma(decays,difference,targets);
        state=(state==previous)?targets:state;
        n-=count;
        a=state[0];b=state[1];
        if(std::memcmp(&a,&ta,4)==0&&std::memcmp(&b,&tb,4)==0)break;
    }
#else
    while(n){
        const uint64_t count=std::min(n,uint64_t(16));
        for(uint64_t i=1;i<count;++i){a=std::fma(d,a-ta,ta);b=std::fma(d,b-tb,tb);}
        const float pa=a,pb=b;
        a=std::fma(d,a-ta,ta);b=std::fma(d,b-tb,tb);
        if(a==pa)a=ta;
        if(b==pb)b=tb;
        n-=count;
        if(std::memcmp(&a,&ta,4)==0&&std::memcmp(&b,&tb,4)==0)break;
    }
#endif
    return {a,b};
}
}
