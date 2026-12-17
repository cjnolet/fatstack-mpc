#pragma once
#include <algorithm>
#include <cstdint>
#include <cstring>

struct ReplayPair {float first,second;};
inline ReplayPair replayPair(float seedA,float targetA,float seedB,float targetB,float decay,uint64_t steps) {
    float a=seedA,b=seedB;
    if(!steps)return {a,b};
    const bool doneA=replayDefinitelyAbsorbed(seedA,targetA,decay,steps);
    const bool doneB=replayDefinitelyAbsorbed(seedB,targetB,decay,steps);
    if(doneA&&doneB)return {targetA,targetB};
    if(doneA)a=targetA;
    if(doneB)b=targetB;
    for(uint64_t n=0;n<steps;) {
        const uint64_t count=std::min(uint64_t(8),steps-n);
        for(uint64_t i=0;i<count;++i) {
            a=smoothFloat(a,targetA,decay);
            b=smoothFloat(b,targetB,decay);
        }
        n+=count;
        // Extra iterations after absorption are exact target-word operations.
        if(std::memcmp(&a,&targetA,4)==0&&std::memcmp(&b,&targetB,4)==0)break;
    }
    return {a,b};
}
