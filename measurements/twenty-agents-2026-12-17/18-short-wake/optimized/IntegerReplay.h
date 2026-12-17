// Exact finite-precision run skipping. Isolated optimization prototype.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <limits>
#include "DistanceReplay.h"

namespace integerReplay {
inline uint32_t bits(float x){uint32_t u;std::memcpy(&u,&x,4);return u;}
inline float value(uint32_t u){float x;std::memcpy(&x,&u,4);return x;}
inline uint32_t expBits(float x){return bits(x)&0x7f800000u;}
inline bool positive(float x){return bits(x)>=0x00800000u&&bits(x)<0x7f800000u;}
inline double pow2(int e){uint64_t b=uint64_t(e+1023)<<52;double v;std::memcpy(&v,&b,8);return v;}
inline float scalar(float s,float t,float d){float n=std::fma(d,s-t,t);return n==s?t:n;}
inline int64_t index(float s){return (bits(s)&0x7fffffu)|0x800000u;}
inline float at(uint32_t e,int64_t s){return value(e|uint32_t(s-0x800000));}
inline int64_t floorDiv(int64_t n,int64_t d){int64_t q=n/d;return n%d<0?q-1:q;}
inline int64_t ceilDiv(int64_t n,int64_t d){int64_t q=n/d;return n%d>0?q+1:q;}

struct Region {
    uint32_t exponent,qExponent;
    int64_t coefficient,constant,low,high;
    float target,decay;
    bool endpoint(int64_t s,int64_t delta) const {
        if(s<low||s>high)return false;
        const float x=at(exponent,s),q=x-target;
        if(expBits(q)!=qExponent)return false;
        const float y=std::fma(decay,q,target);
        return expBits(y)==exponent && index(y)==s-delta;
    }
    int64_t limit(int64_t s,int64_t delta) const {
        constexpr int64_t L=int64_t(1)<<25;
        const bool include=(uint64_t(s)&1)==(uint64_t(delta)&1);
        if(delta>0){
            const int64_t numerator=delta*L-L/2+constant;
            const int64_t bound=include?ceilDiv(numerator,coefficient):floorDiv(numerator,coefficient)+1;
            return std::min(s,std::max(low,bound));
        }
        const int64_t numerator=delta*L+L/2+constant;
        const int64_t bound=include?floorDiv(numerator,coefficient):ceilDiv(numerator,coefficient)-1;
        return std::max(s,std::min(high,bound));
    }
};

inline bool region(float s,float t,float d,Region& out){
    if(!positive(s)||!positive(t)||expBits(d)!=0x3f000000u)return false;
    const uint32_t e=expBits(s);
    const float q=s-t;
    const uint32_t qe=expBits(q);
    if(!qe||qe>e)return false;
    const float y=std::fma(d,q,t);
    if(expBits(y)!=e||y==s||y==t)return false;
    const uint32_t M=(bits(d)&0x7fffffu)|0x800000u;
    const int64_t A=(int64_t(1)<<24)-M;
    if(A<=0)return false;
    const double U=pow2(int(e>>23)-150);
    const double ts=double(t)/U;
    const double beta=(double(s)-double(q))/U;
    const double twiceBeta=2*beta;
    if(twiceBeta!=std::floor(twiceBeta)||std::abs(twiceBeta)>0x1p28)return false;
    const double left=ts*0x1p25,right=double(M)*twiceBeta;
    if(left!=std::floor(left)||right!=std::floor(right)||std::abs(left)+std::abs(right)>=0x1p53)return false;
    const double constant=left-right;
    const double qlo=pow2(int(qe>>23)-127)/U;
    const double qhi=(pow2(int(qe>>23)-126)-pow2(int(qe>>23)-150))/U;
    const double lo=q<0?ts-qhi:ts+qlo;
    const double hi=q<0?ts-qlo:ts+qhi;
    out={e,qe,2*A,int64_t(constant),
        std::max(int64_t(0x800001),int64_t(std::ceil(lo))),
        std::min(int64_t(0xfffffe),int64_t(std::floor(hi))),t,d};
    return out.low<=index(s)&&out.high>=index(s);
}

inline uint64_t skip(float& state,float target,float decay,uint64_t steps,float next){
    if(steps<4)return 0;
    const int64_t s=index(state),s1=index(next),delta=s-s1;
    if(!delta)return 0;
    // Search only when a constant-stride run can amortize integer division.
    const int64_t A=(int64_t(1)<<24)-int64_t((bits(decay)&0x7fffffu)|0x800000u);
    if(A<=0||uint64_t(std::abs(delta))*uint64_t(A)>(uint64_t(1)<<20))return 0;
    Region r{};if(!region(state,target,decay,r))return 0;
    if((delta&1)==0){
        const int64_t bound=r.limit(s,delta);
        const uint64_t n=std::min(steps,uint64_t(std::abs(s-bound)/std::abs(delta)));
        if(n<3)return 0;
        const int64_t last=s-int64_t(n)*delta;
        if(!r.endpoint(last,delta))return 0;
        state=at(r.exponent,last);return n;
    }
    Region r1{};if(!region(next,target,decay,r1)||r1.exponent!=r.exponent||r1.qExponent!=r.qExponent)return 0;
    const float n2=std::fma(decay,next-target,target);
    const int64_t delta1=s1-index(n2);
    if(!(delta1&1)||((delta>0)!=(delta1>0)))return 0;
    const int64_t stride=delta+delta1;
    const uint64_t pairs=std::min({steps/2,
        uint64_t(std::abs(s-r.limit(s,delta))/std::abs(stride)),
        uint64_t(std::abs(s1-r1.limit(s1,delta1))/std::abs(stride))});
    if(pairs<2)return 0;
    const int64_t last=s-int64_t(pairs)*stride,last1=s1-int64_t(pairs)*stride;
    if(!r.endpoint(last,delta)||!r1.endpoint(last1,delta1))return 0;
    state=at(r.exponent,last);return 2*pairs;
}

inline bool ready(float state,float target,float decay){
    if(bits(state)==bits(target))return true;
    if(state<0&&target<0){state=-state;target=-target;}
    return expBits(decay)==0x3f000000u&&positive(state)&&positive(target)
        &&expBits(state)==expBits(target)&&expBits(state)>=(24u<<23);
}
inline float steps(float seed,float target,float decay,uint64_t count){
    static_assert(sizeof(float)==4&&std::numeric_limits<float>::is_iec559,"IEEE binary32 required");
    if(!count)return seed;
    float state=scalar(seed,target,decay);--count;
    if(bits(state)==bits(target)||!count)return state;
    if(!std::isfinite(state)||!std::isfinite(target)||!std::isfinite(decay)){
        while(count--){state=scalar(state,target,decay);if(bits(state)==bits(target))break;}
        return state;
    }
    const bool mirror=state<0&&target<0;
    if(mirror){state=-state;target=-target;}
    const bool normalDecay=expBits(decay)==0x3f000000u;
    const uint32_t coefficient=0x1000000u-((bits(decay)&0x7fffffu)|0x800000u);
    const bool useRegions=normalDecay && coefficient<=2048u;
    while(count){
        if(normalDecay&&positive(state)&&positive(target)&&expBits(state)==expBits(target)&&expBits(state)>=(24u<<23)){
            state=distanceReplay::steps(state,target,decay,count);break;
        }
        const uint64_t burst=std::min(count,uint64_t(16));
        for(uint64_t i=1;i<burst;++i)state=std::fma(decay,state-target,target);
        const float previous=state;
        state=std::fma(decay,state-target,target);
        if(state==previous)state=target;
        count-=burst;
        if(bits(state)==bits(target)||!count)break;
        if(!useRegions)continue;
        const float q=state-target;
        const float raw=std::fma(decay,q,target);
        const float next=raw==state?target:raw;
        if(bits(next)==bits(target)){state=next;break;}
        uint64_t n=0;
        if(positive(state)&&positive(target)&&expBits(state)==expBits(next)&&expBits(q)<=expBits(state))
            n=skip(state,target,decay,count,next);
        if(n)count-=n;
    }
    return mirror?-state:state;
}
}
