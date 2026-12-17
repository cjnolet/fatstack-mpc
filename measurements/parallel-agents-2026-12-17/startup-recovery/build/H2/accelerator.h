#pragma once
#include <cmath>
#include <cstdint>
#include <cstring>
#include <algorithm>
static uint32_t floatWord(float x){uint32_t w;std::memcpy(&w,&x,4);return w;}
static float wordFloat(uint32_t w){float x;std::memcpy(&x,&w,4);return x;}
static float stepControl(float s,float t,float d){float n=std::fma(d,s-t,t);return n==s?t:n;}
static float replayScalar(float s,float t,float d,uint64_t n){for(uint64_t i=0;i<n;++i){s=stepControl(s,t,d);if(floatWord(s)==floatWord(t))break;}return s;}
// Exact plateau jumps only in a proved single-binade, exact-subtraction region.
static float replayPlateaus(float s,float t,float d,uint64_t n){
    if(!(d>0.f && d<1.f) || !std::isfinite(s) || !std::isfinite(t))return replayScalar(s,t,d,n);
    while(n){
        float next=stepControl(s,t,d);--n;
        if(floatWord(next)==floatWord(t))return next;
        // Keep the scalar current step, including its exact stagnation snap.
        s=next;
        if(n<8 || s==0 || t==0 || std::signbit(s)!=std::signbit(t))continue;
        float q=std::abs(s),u=std::abs(t);
        // Sterbenz: every point between q and u has an exact subtraction.
        if(!(q>=u*.5f && q<=u*2.f))continue;
        const uint32_t qb=floatWord(q),tb=floatWord(u),exp=qb&0x7f800000u;
        if(exp==0 || exp==0x7f800000u)continue;
        const bool increasing=qb<tb;
        uint32_t edge=increasing?std::min(tb-1,exp|0x7fffffu):std::max(tb+1,exp);
        if(edge==qb)continue;
        float v=stepControl(q,u,d);uint32_t vb=floatWord(v);
        // No sign, exponent, target-crossing or stagnation boundary is jumped.
        if((vb&0x7f800000u)!=exp || vb==tb || vb==qb)continue;
        const int64_t delta=int64_t(vb)-qb;
        if((delta>0)!=increasing || std::abs(delta)>1024)continue;
        // On this region successor(q)-q in ULP units is monotone. Its first
        // plateau can therefore be bounded by endpoint tests and binary search.
        const auto same=[&](uint32_t bits){float z=wordFloat(bits);float w=stepControl(z,u,d);uint32_t wb=floatWord(w);return (wb&0x7f800000u)==exp && wb!=tb && wb!=bits && int64_t(wb)-bits==delta;};
        uint32_t good=qb,bad=edge;
        if(same(edge))good=edge;
        else while((increasing?bad-good:good-bad)>1){uint32_t mid=uint32_t((uint64_t(good)+bad)/2);if(same(mid))good=mid;else bad=mid;}
        const uint64_t distance=increasing?good-qb:qb-good;
        // At most this many successors begin inside the certified plateau.
        uint64_t jump=std::min<uint64_t>(n,distance/uint64_t(std::abs(delta))+1);
        if(jump<2)continue;
        const int64_t end=int64_t(qb)+int64_t(jump)*delta;
        if(end<0 || end>0x7f7fffff)continue;
        s=std::copysign(wordFloat(uint32_t(end)),s);n-=jump;
    }
    return s;
}
