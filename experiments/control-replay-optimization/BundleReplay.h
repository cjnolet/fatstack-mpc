#pragma once
#include "BatchReplay.h"
#include "IntegerReplay.h"

namespace bundleReplay {
#ifdef BUNDLE_DIAGNOSTICS
inline uint64_t diagnostics[3]={};
#endif
struct Partial {float gain,makeup,threshold;uint64_t consumed;};
inline Partial partial(float gainTarget,float makeupTarget,float thresholdTarget,float decay,uint64_t steps){
#if defined(__clang__) && __has_builtin(__builtin_elementwise_fma)
    typedef float Float4 __attribute__((ext_vector_type(4)));
    const Float4 targets={gainTarget,makeupTarget,thresholdTarget,0.f};
    const Float4 d={decay,decay,decay,decay};
    Float4 state={0.f,1.f,1.f,0.f};uint64_t consumed=0;
    const uint64_t coefficient=(uint64_t(1)<<24)-((integerReplay::bits(decay)&0x7fffffu)|0x800000u);
    while(consumed<steps){
        const uint64_t count=std::min(steps-consumed,uint64_t(16));
        for(uint64_t i=1;i<count;++i){const Float4 difference=state-targets;state=__builtin_elementwise_fma(d,difference,targets);}
        const Float4 previous=state;
        const Float4 difference=state-targets;
        state=__builtin_elementwise_fma(d,difference,targets);
        state=(state==previous)?targets:state;
        consumed+=count;
        const float gain=state[0];
        if(std::memcmp(&gain,&gainTarget,4)==0)break;
        if(consumed<steps&&integerReplay::positive(std::abs(gain))&&integerReplay::expBits(gain)==integerReplay::expBits(gainTarget)){
            const float s=std::abs(gain),t=std::abs(gainTarget),next=std::fma(decay,s-t,t);
            const uint64_t stride=uint64_t(std::abs(integerReplay::index(s)-integerReplay::index(next)));
            if(stride*coefficient<=(uint64_t(1)<<20))break;
        }
        if(consumed<steps&&coefficient>0&&coefficient<=2048){
            const float s=std::abs(gain),t=std::abs(gainTarget),q=s-t;
            const float next=std::fma(decay,q,t);
            if(integerReplay::positive(s)&&integerReplay::positive(t)
               && integerReplay::expBits(q)<=integerReplay::expBits(s)
               && integerReplay::expBits(next)==integerReplay::expBits(s)){
                const uint64_t delta=uint64_t(std::abs(integerReplay::index(s)-integerReplay::index(next)));
                if(delta*coefficient<=(uint64_t(1)<<18))break;
            }
        }
    }
    return {state[0],state[1],state[2],consumed};
#else
    return {batchReplay::steps(0,gainTarget,decay,steps),batchReplay::steps(1,makeupTarget,decay,steps),batchReplay::steps(1,thresholdTarget,decay,steps),steps};
#endif
}
struct Result{float gain,makeup,threshold;};
inline Result finish(float gt,float mt,float tt,float decay,uint64_t steps){
    const auto p=partial(gt,mt,tt,decay,steps);
    const uint64_t left=steps-p.consumed;
    return {integerReplay::steps(p.gain,gt,decay,left),integerReplay::steps(p.makeup,mt,decay,left),integerReplay::steps(p.threshold,tt,decay,left)};
}
}
