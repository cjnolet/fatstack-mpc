#pragma once
#include "BatchReplay.h"
#include "IntegerReplay.h"
struct ReplayPair {float first,second;};
inline ReplayPair replayPair(float seedA,float targetA,float seedB,float targetB,float decay,uint64_t steps) {
    if(!steps)return {seedA,seedB};
    const bool doneA=replayDefinitelyAbsorbed(seedA,targetA,decay,steps);
    const bool doneB=replayDefinitelyAbsorbed(seedB,targetB,decay,steps);
    if(doneA&&doneB)return {targetA,targetB};
    if(doneA)return {targetA,integerReplay::steps(seedB,targetB,decay,steps)};
    if(doneB)return {integerReplay::steps(seedA,targetA,decay,steps),targetB};
    float a=seedA,b=seedB;
    while(steps){
        if(integerReplay::ready(a,targetA,decay)&&integerReplay::ready(b,targetB,decay))
            return {integerReplay::steps(a,targetA,decay,steps),integerReplay::steps(b,targetB,decay,steps)};
        const uint64_t count=std::min(steps,uint64_t(64));
        const auto pair=batchReplay::pair(a,targetA,b,targetB,decay,count);
        a=pair.a;b=pair.b;steps-=count;
    }
    return {a,b};
}
