#include "mpc_plugin.h"
#include "FastApproxMath.h"
#include "DynamicsMath.h"
#include "ColorFilter.h"
#include "ColorRamp.h"
#include "FloatGainMapping.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <limits>

// Independently measured response model; public fastapprox math is adapted
// under BSD-3-Clause in FastApproxMath.h. Signal flow:
// high-pass/EQ -> Float input Gain -> linked peak compression -> Float
// Fatness makeup -> Float soft limiter. Numerical forcing and state clocks
// follow the measured callback/filter lifecycle; no transport delay is fitted.
// Plugin identity and parameter IDs/order retain v0.1 project compatibility.
namespace {
constexpr double pi = 3.14159265358979323846;
struct Coefficients { double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0; };
Coefficients interpolate(const Coefficients& a, const Coefficients& b, double t) {
    return {a.b0 + t * (b.b0 - a.b0), a.b1 + t * (b.b1 - a.b1), a.b2 + t * (b.b2 - a.b2),
            a.a1 + t * (b.a1 - a.a1), a.a2 + t * (b.a2 - a.a2)};
}
struct Biquad {
    Coefficients c;
    double x1 = 0, x2 = 0, y1 = 0, y2 = 0;
    void reset() { x1 = x2 = y1 = y2 = 0; }

    // Float state and explicit FMA order; the current-input bias does not
    // enter the stored input histories. Used by both HP stages and Color.
    double processColorFloat(double x,float bias) {
        const float input=static_cast<float>(x);
        volatile float current=input+bias;
        float y=static_cast<float>(c.b0)*current;
        y=std::fma(static_cast<float>(c.b1),static_cast<float>(x1),y);
        y=std::fma(static_cast<float>(c.b2),static_cast<float>(x2),y);
        y=std::fma(-static_cast<float>(c.a1),static_cast<float>(y1),y);
        y=std::fma(-static_cast<float>(c.a2),static_cast<float>(y2),y);
        if (!std::isfinite(y)) { reset(); return 0; }
        x2=x1;x1=input;y2=y1;y1=y;return y;
    }
    double process(double x) {
        const double y = c.b0 * x + c.b1 * x1 + c.b2 * x2 - c.a1 * y1 - c.a2 * y2;
        x2 = x1; x1 = x; y2 = y1; y1 = y;
        return y;
    }
};
Coefficients highpass(double rate, double frequency, double q) {
    const double w = 2 * pi * std::min(frequency, rate * .499999) / rate;
    const double cosine = std::cos(w), alpha = std::sin(w) / (2 * q), scale = 1 / (1 + alpha);
    return {(1 + cosine) * .5 * scale, -(1 + cosine) * scale,
            (1 + cosine) * .5 * scale, -2 * cosine * scale, (1 - alpha) * scale};
}
double colorFrequency(double color) {
    if (color <= 0) return 40;
    return std::fma(6680.f,fatstackMath::pow(static_cast<float>(color),3.219f),40.f);
}
Coefficients colorFilter(double rate,double frequency,double gainDb) {
    const auto c=fatstackColor::peaking(rate,static_cast<float>(frequency),static_cast<float>(gainDb),.71f);
    return {c[0],c[1],c[2],c[3],c[4]};
}
struct ColorStorageState {
    fatstackColor::CoefficientRamp ramp;
    void reset(){ramp.reset({1,0,0,0,0});}
    void refresh(const std::array<double,5>& values,bool activation) {
        fatstackColor::Coefficients target;
        for(int j=0;j<5;++j)target[j]=static_cast<float>(values[j]);
        if(activation)ramp.resume(target);
        ramp.refresh(target,32);
    }
    Coefficients emitAndAdvance() {
        const auto c=ramp.current();ramp.endFrame();
        return {c[0],c[1],c[2],c[3],c[4]};
    }
};
double db(double value) { return std::pow(10.0, value / 20); }
float smoothFloat(float state, float target, float decay) {
    const float next = std::fma(decay, state - target, target);
    return next == state ? target : next; // Intentional stagnation detection.
}
// Scalar exact reset-seed replay, with no cap or approximated trajectory.
// Test absorption after a real step to preserve opposite signed zero.

namespace distanceReplay {
inline uint32_t bits(float x){uint32_t b;std::memcpy(&b,&x,4);return b;}
inline float value(uint32_t b){float x;std::memcpy(&x,&b,4);return x;}
inline uint32_t rounded(uint32_t distance,uint32_t mantissa,uint32_t parity){
    const uint64_t p=uint64_t(distance)*mantissa;
    uint32_t q=uint32_t((p+0x800000u)>>24);
    if((p&0xffffffu)==0x800000u&&((q^parity)&1))--q;
    return q;
}
inline uint32_t lower(uint32_t distance,uint32_t stride,uint32_t a,uint32_t parity){
    const uint64_t n=(uint64_t(stride)<<24)-0x800000u;
    const bool include=((distance-stride)&1)==parity;
    return uint32_t(include?(n+a-1)/a:n/a+1);
}
inline uint32_t run(uint32_t distance,uint32_t mantissa,uint32_t targetParity,uint64_t steps){
    const uint32_t a=0x1000000u-mantissa;
    while(steps&&distance){
        const uint32_t q=rounded(distance,mantissa,targetParity);
        if(q==distance||q==0)return 0; // Original stagnation snap / exact target.
        if(steps==1)return q;
        const uint32_t stride=distance-q;
        if(uint64_t(stride)*a>(uint64_t(1)<<20)){
            distance=q;--steps;continue;
        }
        if(!(stride&1)){
            const uint32_t bound=lower(distance,stride,a,targetParity);
            const uint64_t n=std::min(steps,uint64_t((distance-bound)/stride)+1);
            distance-=uint32_t(n*stride);steps-=n;
        }else{
            const uint32_t q1=rounded(q,mantissa,targetParity);
            if(q1==q||q1==0)return 0; // At least two steps remain.
            const uint32_t stride1=q-q1;
            if(!(stride1&1)){distance=q;--steps;continue;}
            const uint32_t cycle=stride+stride1;
            const uint32_t b0=lower(distance,stride,a,targetParity),b1=lower(q,stride1,a,targetParity);
            const uint64_t pairs=std::min({steps/2,uint64_t((distance-b0)/cycle)+1,uint64_t((q-b1)/cycle)+1});
            distance-=uint32_t(pairs*cycle);steps-=2*pairs;
        }
    }
    return distance;
}
inline float steps(float state,float target,float decay,uint64_t count){
    const uint32_t s=bits(state)&0x7fffffu,t=bits(target)&0x7fffffu;
    const uint32_t delta=s>t?s-t:t-s;
    const uint32_t result=run(delta,(bits(decay)&0x7fffffu)|0x800000u,t&1,count);
    return value((bits(target)&0x7f800000u)|(s>t?t+result:t-result));
}
}
// Exact finite-precision run skipping. Isolated optimization prototype.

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

namespace bundleReplay {
struct Partial {float gain,makeup,threshold;uint64_t consumed;};
inline Partial partial(float gainTarget,float makeupTarget,float thresholdTarget,float decay,uint64_t steps){
#if defined(__clang__) && __has_builtin(__builtin_elementwise_fma)
    typedef float Float4 __attribute__((ext_vector_type(4)));
    const Float4 targets={gainTarget,makeupTarget,thresholdTarget,0.f};
    const Float4 d={decay,decay,decay,decay};
    Float4 state={0.f,1.f,fatstackDynamics::threshold(0.f),0.f};uint64_t consumed=0;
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
    return {batchReplay::steps(0,gainTarget,decay,steps),batchReplay::steps(1,makeupTarget,decay,steps),batchReplay::steps(fatstackDynamics::threshold(0.f),thresholdTarget,decay,steps),steps};
#endif
}
struct Result{float gain,makeup,threshold;};
inline Result finish(float gt,float mt,float tt,float decay,uint64_t steps){
    const auto p=partial(gt,mt,tt,decay,steps);
    const uint64_t left=steps-p.consumed;
    return {integerReplay::steps(p.gain,gt,decay,left),integerReplay::steps(p.makeup,mt,decay,left),integerReplay::steps(p.threshold,tt,decay,left)};
}
}
// A conservative finite-time certificate for the absorbing target word.
// This bounds the ORIGINAL rounded recurrence; it does not approximate it.
bool replayDefinitelyAbsorbed(float seed,float target,float decay,uint64_t steps) {
    constexpr double epsilon=0x1p-24;
    const double t=std::abs(double(target)),s=std::abs(double(seed));
    if(!steps || !std::isfinite(t) || !std::isfinite(s) || !std::isfinite(decay)
       || !(decay>0 && decay<1) || t<0x1p-64 || t>0x1p64 || s>0x1p64
       || (s!=0 && s<0x1p-64)
       || (seed!=0 && std::signbit(seed)!=std::signbit(target))) return false;
    // gamma is exact in binary64 for a binary32 decay. gamma>16*epsilon
    // keeps all intermediate differences normal in the certified domain.
    const double gamma=(1.-double(decay))-(1.+double(decay))*epsilon;
    if(!(gamma>16*epsilon)) return false;
    const double infinity=std::numeric_limits<double>::infinity();
    const double box=std::nextafter((2*epsilon*t)/gamma,infinity);
    if(!(box<t*.5)) return false;
    double error=std::nextafter(std::abs(double(seed)-double(target)),infinity);
    uint64_t halvings=0;
    while(error>box) {error*=.5;++halvings;}
    // e_new <= (1-gamma)*e + epsilon*t. Outside box it contracts by
    // at least gamma/2. exp(-.7)<.5, hence ceil(1.4/gamma)+2 steps halve e.
    const uint64_t halfSteps=uint64_t(std::ceil(1.4/gamma))+2;
    int exponent=0;std::frexp(t,&exponent);
    const double minimumSpacing=std::ldexp(1.,exponent-25);
    // Within box, all state words are >=t/2. Every nonabsorbed step moves
    // by at least minimumSpacing, so finite progress bounds the rest.
    const uint64_t finalSteps=uint64_t(std::ceil(std::nextafter(box/minimumSpacing,infinity)))+2;
    const uint64_t bound=halvings*halfSteps+finalSteps;
    return steps>=bound;
}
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

ReplayPair replayCompShortWake(float makeup,float threshold,float decay,uint64_t compQuiet,uint64_t gainQuiet,bool havePartial,const bundleReplay::Partial& partial) {
    if(havePartial && compQuiet==gainQuiet && compQuiet>=partial.consumed) {
        const uint64_t left=compQuiet-partial.consumed;
        return {integerReplay::steps(partial.makeup,makeup,decay,left),integerReplay::steps(partial.threshold,threshold,decay,left)};
    }
    return replayPair(1.f,makeup,fatstackDynamics::threshold(0.f),threshold,decay,compQuiet);
}
float replayShortWake(float seed,float target,float decay,uint64_t steps) { return integerReplay::steps(seed,target,decay,steps); }

}


// Each stereo stage wakes on its input and sleeps only after one second
// with both input and output below the measured public -100 dB boundary.
// Detection and timeout updates follow chunks of at most 64 host frames.
struct IdleGate {
    // Exact fastapprox decibels(-100.f), measured independently at 48/96 kHz.
    static constexpr double threshold = 0x1.4f8bp-17;
    bool awake = false;
    uint64_t quiet = 0;
    static bool hot(const double* a, const double* b, int count) {
        for (int n=0; n<count; ++n)
            if (std::max(std::abs(a[n]),std::abs(b[n])) > threshold) return true;
        return false;
    }
    bool begin(const double* a,const double* b,int count) {
        if (hot(a,b,count)) { awake=true; quiet=0; }
        return awake;
    }
    void end(const double* a,const double* b,const double* c,const double* d,int count,double rate) {
        if (!awake) { quiet+=static_cast<uint64_t>(count);return; }
        if (hot(a,b,count) || hot(c,d,count)) quiet=0;
        else quiet+=static_cast<uint64_t>(count);
        if (quiet >= static_cast<uint64_t>(rate)) awake=false;
    }
};

class Fatstack : public mpc::Plugin {
public:
    static mpc::PluginInfo makeInfo() {
        mpc::PluginInfo info;
        info.name = "Fatstack"; info.vendor = "FreqHeads";
        info.uniqueId = MPC_FOURCC('C', 'n', 'F', 's'); info.version = 1001;
        info.isInstrument = false; info.numInputs = 2; info.numOutputs = 2;
        return info;
    }
    Fatstack() : mpc::Plugin(makeInfo()) {
        using namespace mpc;
        addParam(floatParam("output", "Output", -24.f, 6.f, 0.f, "dB", 1));
        addParam(floatParam("fatness", "Fatness", 0.f, 100.f, 0.f, "%", 0));
        addParam(floatParam("color", "Color", 0.f, 100.f, 0.f, "%", 0));
        addParam(floatParam("gain", "Gain", -36.f, 36.f, 0.f, "dB", 1));
        addProgram("Init", {0, 0, 0, 0});
        addProgram("House Bass", {-3, 55, 35, 0});
        addProgram("Drum Bus", {-3, 35, 55, 0});
        addProgram("Supersaw", {-4, 50, 65, 0});
        addProgram("Festival Drop", {-5, 80, 65, 0});
        addProgram("Warm Vocals", {-2, 20, 35, 0});
        addProgram("Master Glue", {-1, 12, 50, 0});
    }
    void prepare(double rate, int) override {
        sampleRate = std::isfinite(rate) ? std::clamp(rate, 8000.0, 384000.0) : 44100.0;
        smooth = 1 - std::exp(-1 / (.015 * sampleRate));
        // Float decay values recovered independently from quiet automation.
        // Other rates use the nominal 10 ms decay until measured.
        controlDecay = static_cast<float>(std::exp(-1 / (.010 * sampleRate)));
        if (std::abs(sampleRate - 44100) < .5) controlDecay = .99773406982421875f;
        if (std::abs(sampleRate - 48000) < .5) controlDecay = .997920989990234375f;
        if (std::abs(sampleRate - 96000) < .5) controlDecay = .99896240234375f;
        // Per-rate response fits; interpolate physical parameters between anchors.
        constexpr double rates[3] = {44100, 48000, 96000};
        constexpr double anchors[3][5] = {
            {19.519600192132188, .64907917608362165, 29.185864624508525, .6547511327224701, .99971431268246802},
            {20.0950443481, .678870705121, 30.0228179404, .666773486739, .999392928179},
            {19.6298296477, .655865439885, 30.1497347037, .674668268186, .999444102667}
        };
        const int lower = sampleRate > 48000 ? 1 : 0;
        const double fraction = std::clamp((sampleRate - rates[lower]) / (rates[lower + 1] - rates[lower]), 0.0, 1.0);
        double parameters[5] = {};
        for (int i = 0; i < 5; ++i)
            parameters[i] = anchors[lower][i] + fraction * (anchors[lower + 1][i] - anchors[lower][i]);
        highpassTarget[0] = highpass(sampleRate, parameters[0], parameters[1]);
        highpassTarget[1] = highpass(sampleRate, parameters[2], parameters[3]);
        highpassInitial = highpass(sampleRate, sampleRate * .5 - 100.23505172518392, .67159662959165878);
        highpassStartup = std::abs(sampleRate - 44100.0) < .5;
        reset();
    }
    void reset() override {

        identifiedHpPair=highpassStartup?1:std::abs(sampleRate-48000.)<.5?2:std::abs(sampleRate-96000.)<.5?3:0;
        if(identifiedHpPair==1) {
            measuredB0=fatstackMath::fromBits(0x38529c89);
            measuredA1=fatstackMath::fromBits(0x3ffd47f6);
            measuredA2=fatstackMath::fromBits(0x3f7a9d15);
        } else if(identifiedHpPair==2) {
            measuredB0=fatstackMath::fromBits(0x3f7f8019);
            measuredA1=fatstackMath::fromBits(0xbfff7ffc);
            measuredA2=fatstackMath::fromBits(0x3f7f006c);
        } else if(identifiedHpPair==3) {
            measuredB0=fatstackMath::fromBits(0x3f7fc004);
            measuredA1=fatstackMath::fromBits(0xbfffbffd);
            measuredA2=fatstackMath::fromBits(0x3f7f8016);
        }


        if(identifiedHpPair==1) {
            measuredSecondB0=fatstackMath::fromBits(0x38529c89);
            measuredSecondA1=fatstackMath::fromBits(0x3ffd47f6);
            measuredSecondA2=fatstackMath::fromBits(0x3f7a9d15);
        } else if(identifiedHpPair==2) {
            measuredSecondB0=fatstackMath::fromBits(0x3f7f4040);
            measuredSecondA1=fatstackMath::fromBits(0xbfff4000);
            measuredSecondA2=fatstackMath::fromBits(0x3f7e8101);
        } else if(identifiedHpPair==3) {
            measuredSecondB0=fatstackMath::fromBits(0x3f7fa00c);
            measuredSecondA1=fatstackMath::fromBits(0xbfff9ffc);
            measuredSecondA2=fatstackMath::fromBits(0x3f7f4039);
        }

        measuredHpPhase[0]=measuredHpPhase[1]=0;
        hpBiasRemaining[0]=hpBiasRemaining[1]=0;
        idleGates = {};
        envelope = 0; thresholdState = fatstackDynamics::threshold(0.f);
        activated = false; frameCount = 0; startupPhase = 0;
        for (auto& channel : filters) for (auto& filter : channel) filter.reset();
        colorStorage.reset();
        colorFrames = colorSleepFrames = 0;
        colorActive = false;
        for (auto& channel : filters) {
            for (size_t section = 0; section < highpassTarget.size(); ++section)
                channel[section].c = highpassStartup ? highpassInitial : highpassTarget[section];
            channel[2].c = {};
        }
        makeupDbState = 1;
        kneeState = .9f;
        colorGainState = 0; inputGainState = 0;
        colorFrequencyState = 40;
        outputGain = db(value(0));
    }

    void process(mpc::ProcessContext& context) override {
        if (context.numInputs < 1 || context.numOutputs < 1 || context.numFrames <= 0) return;
        // This floor changes once per original host callback, before the
        // internal 64-frame chunks. Preserve its phase across DSP resets.
        callbackFloor=-callbackFloor;
        const double fatness=std::clamp(value(1)*.01,0.0,1.0);
        const double color=std::clamp(value(2)*.01,0.0,1.0);
        const double targetFrequency=colorFrequency(color), targetColorGain=(color<=0?0.:8.f*fatstackMath::pow(static_cast<float>(color),1.f));
        // The graph captures its dirty control list once per host callback.
        // A reset requested during sleep remains pending until the next wake.
        const float frequencyTarget = static_cast<float>(targetFrequency);
        const float gainTarget = static_cast<float>(targetColorGain);
        const bool colorPending = colorFrequencyState != frequencyTarget || colorGainState != gainTarget;
        if (controlDecay != 1.f) {
            if (std::fma(controlDecay, colorFrequencyState - frequencyTarget, frequencyTarget) == colorFrequencyState)
                colorFrequencyState = frequencyTarget;
            if (std::fma(controlDecay, colorGainState - gainTarget, gainTarget) == colorGainState)
                colorGainState = gainTarget;
        }
        const double targetInputGain=value(3), targetOutput=db(value(0));
        const float targetMakeupDb=1.f+39.f*(static_cast<float>(value(1))*.01f);
        const float targetKnee=.9f+.1f*static_cast<float>(color);
        const float targetThreshold=fatstackDynamics::threshold(static_cast<float>(fatness));
        struct Controls {
            double inGain, rawMakeup, outGain;
            float threshold,knee,colorFrequency,colorGain,colorBias;
            bool colorBypass;
            Coefficients hp[2],eq;
        };
        for (int offset=0;offset<context.numFrames;offset+=64) {
            const int count=std::min(64,context.numFrames-offset);
            double a[2][64]={},b[2][64]={}; Controls p[64];
            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                const double x=context.inputs[ch<context.numInputs?ch:0][offset+n];
                a[ch][n]=std::isfinite(x)?static_cast<float>(static_cast<float>(x)+callbackFloor):0;
            }
            const bool newActivation=!activated && IdleGate::hot(a[0],a[1],count);
            if(newActivation) { activated=true;startupPhase=highpassStartup?0:33; }
            for(int n=0;n<count;++n) {
                outputGain+=smooth*(targetOutput-outputGain);
                p[n].eq={};p[n].colorBias=0;p[n].colorBypass=true;p[n].colorFrequency=colorFrequencyState;p[n].colorGain=colorGainState;
                for(int k=0;k<2;++k) {
                    p[n].hp[k]=highpassTarget[k];
                    if(highpassStartup && (!activated || startupPhase<=32))
                        p[n].hp[k]=interpolate(highpassInitial,highpassTarget[k],
                                             activated?std::min(startupPhase/32.,1.):0.);
                }


                if(activated && startupPhase<=32)++startupPhase;
                p[n].outGain=outputGain;
                ++frameCount;
            }
            for(int stage=0;stage<3;++stage) {
                const bool awake=idleGates[stage].begin(a[0],a[1],count);
                if(stage==2 && !awake) {
                    colorSleepFrames += static_cast<uint64_t>(count);
                    if (colorPending) colorActive = false;
                }
                if(stage==2 && awake)for(int n=0;n<count;++n) {
                    uint64_t exponent=colorSleepFrames+1;colorSleepFrames=0;
                    float factor=1.f,base=controlDecay;
                    while(exponent){if(exponent&1u)factor*=base;exponent>>=1u;if(exponent)base*=base;}
                    colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),factor);
                    colorGainState=smoothFloat(colorGainState,static_cast<float>(targetColorGain),factor);
                    p[n].colorFrequency=colorFrequencyState;p[n].colorGain=colorGainState;

                    if(p[n].colorGain==0.f){colorActive=false;continue;}p[n].colorBypass=false;
                    const bool first=!colorActive;
                    if(first){colorActive=true;colorFrames=0;for(int ch=0;ch<2;++ch)filters[ch][2].reset();}
                    if((colorFrames&31u)==0) {
                        const auto t=colorFilter(sampleRate,p[n].colorFrequency,p[n].colorGain);
                        colorStorage.refresh({t.b0,t.b1,t.b2,t.a1,t.a2},first);
                    }
                    p[n].colorBias=colorStorage.ramp.bias();p[n].eq=colorStorage.emitAndAdvance();++colorFrames;
                }

                float hpCurrentBias[64]={};
                if(stage<2 && awake)for(int n=0;n<count;++n) {
                    // Each active filter flips its current-input bias every
                    // 32 frames. Sleep pauses this clock. Histories store
                    // the input before this filter-local bias is added.
                    if(hpBiasRemaining[stage]==0) {
                        hpBias[stage]=-hpBias[stage];hpBiasRemaining[stage]=32;
                    }
                    hpCurrentBias[n]=hpBias[stage];--hpBiasRemaining[stage];
                }

                // The stage's own wake starts its measured coefficient ramp.
                // Prepare once, before either channel consumes this frame set.
                if(stage<2 && identifiedHpPair) {
                    float& b0=stage==0?measuredB0:measuredSecondB0;
                    float& a1=stage==0?measuredA1:measuredSecondA1;
                    float& a2=stage==0?measuredA2:measuredSecondA2;
                    for(int n=0;n<count;++n) {
                        p[n].hp[stage]={b0,-2.f*b0,b0,a1,a2};
                        if(awake && identifiedHpPair==1 && measuredHpPhase[stage]<32) {
                            if(stage==0) {
                                b0+=fatstackMath::fromBits(0x3cff7183);
                                a1+=fatstackMath::fromBits(0xbdfe5e50);
                                a2+=.00052487850189208984375f;
                            } else {
                                b0+=fatstackMath::fromBits(0x3cff2c09);
                                a1+=fatstackMath::fromBits(0xbdfe3b7e);
                                a2+=.000458776950836181640625f;
                            }
                            ++measuredHpPhase[stage];
                        }
                    }
                }

                for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                    filters[ch][stage].c=stage<2?p[n].hp[stage]:p[n].eq;
                    b[ch][n]=!awake?a[ch][n]:(stage<2 && identifiedHpPair)
                        ?filters[ch][stage].processColorFloat(a[ch][n],hpCurrentBias[n])
                        :stage==2?(p[n].colorBypass?a[ch][n]:filters[ch][stage].processColorFloat(a[ch][n],p[n].colorBias)):filters[ch][stage].process(a[ch][n]);
                }
                idleGates[stage].end(a[0],a[1],b[0],b[1],count,sampleRate);
                for(int ch=0;ch<2;++ch)std::copy(b[ch],b[ch]+count,a[ch]);
            }
            bundleReplay::Partial partialReplay{};bool havePartialReplay=false;
            const bool gainWasAsleep=!idleGates[3].awake;
            const uint64_t gainQuiet=idleGates[3].quiet;
            const bool gainExpired=!idleGates[3].awake && idleGates[3].quiet>=static_cast<uint64_t>(sampleRate);
            const bool gainAwake=idleGates[3].begin(a[0],a[1],count);
            if(gainWasAsleep && gainAwake) {
                if(gainExpired) inputGainState=static_cast<float>(targetInputGain);
                else if(!idleGates[4].awake && idleGates[4].quiet==gainQuiet) {
                    partialReplay=bundleReplay::partial(static_cast<float>(targetInputGain),targetMakeupDb,targetThreshold,controlDecay,gainQuiet);
                    havePartialReplay=true;
                    inputGainState=integerReplay::steps(partialReplay.gain,static_cast<float>(targetInputGain),controlDecay,gainQuiet-partialReplay.consumed);
                } else inputGainState=replayShortWake(0.f,static_cast<float>(targetInputGain),controlDecay,gainQuiet);
            }
            for(int n=0;n<count;++n) {
                inputGainState=smoothFloat(inputGainState,static_cast<float>(targetInputGain),controlDecay);
                p[n].inGain=fatstackMath::decibels(inputGainState);
            }
            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)
                b[ch][n]=gainAwake?fatstackDynamics::multiply(static_cast<float>(a[ch][n]),static_cast<float>(p[n].inGain)):a[ch][n];
            idleGates[3].end(a[0],a[1],b[0],b[1],count,sampleRate);
            for(int ch=0;ch<2;++ch)std::copy(b[ch],b[ch]+count,a[ch]);
            const bool compWasAsleep=!idleGates[4].awake;
            const uint64_t compQuiet=idleGates[4].quiet;
            const bool compExpired=!idleGates[4].awake && idleGates[4].quiet>=static_cast<uint64_t>(sampleRate);
            const bool compAwake=idleGates[4].begin(a[0],a[1],count);
            if(compWasAsleep && compAwake) {
                if(compExpired) {makeupDbState=targetMakeupDb;thresholdState=targetThreshold;}
                else {
                    const auto pair=replayCompShortWake(targetMakeupDb,targetThreshold,controlDecay,compQuiet,gainQuiet,havePartialReplay,partialReplay);
                    makeupDbState=pair.first;thresholdState=pair.second;
                }
            }
            for(int n=0;n<count;++n) {
                makeupDbState=smoothFloat(makeupDbState,targetMakeupDb,controlDecay);
                thresholdState=smoothFloat(thresholdState,targetThreshold,controlDecay);
                p[n].rawMakeup=fatstackMath::decibels(makeupDbState);
                p[n].threshold=thresholdState;
                const float left=static_cast<float>(a[0][n]),right=static_cast<float>(a[1][n]);
                const float level=std::max(std::abs(left),std::abs(right));
                envelope=fatstackDynamics::envelope(envelope,level);
                const float reduction=fatstackDynamics::reduction(static_cast<float>(envelope),p[n].threshold);
                for(int ch=0;ch<2;++ch) {
                    const float compressed=static_cast<float>(a[ch][n])*reduction;
                    b[ch][n]=compAwake?static_cast<float>(compressed*static_cast<float>(p[n].rawMakeup)):a[ch][n];
                }
            }
            idleGates[4].end(a[0],a[1],b[0],b[1],count,sampleRate);
            for(int ch=0;ch<2;++ch)std::copy(b[ch],b[ch]+count,a[ch]);
            const bool limitWasAsleep=!idleGates[5].awake;
            const uint64_t limitQuiet=idleGates[5].quiet;
            const bool limitAwake=idleGates[5].begin(a[0],a[1],count);
            // The limiter owns its control wake, independently of the HP,
            // Color, input Gain and compressor stages.
            if(limitWasAsleep && limitAwake && limitQuiet>=static_cast<uint64_t>(sampleRate))kneeState=targetKnee;
            else if(limitWasAsleep && limitAwake)kneeState=replayShortWake(.9f,targetKnee,controlDecay,limitQuiet);
            for(int n=0;n<count;++n){kneeState=smoothFloat(kneeState,targetKnee,controlDecay);p[n].knee=kneeState;}

            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)
                b[ch][n]=limitAwake?static_cast<float>(fatstackDynamics::softClip(static_cast<float>(static_cast<float>(a[ch][n])*fatstackMath::decibels(.1f)),p[n].knee)*fatstackMath::decibels(-.1f)):a[ch][n];
            idleGates[5].end(a[0],a[1],b[0],b[1],count,sampleRate);
            for(int ch=0;ch<std::min(context.numOutputs,2);++ch)for(int n=0;n<count;++n)
                context.outputs[ch][offset+n]=static_cast<float>(b[ch][n]*p[n].outGain);
        }
    }

private:
    double value(int index) const {
        const float normalized = getNormalised(index);
        const double result = index == 3 ? fatstackParameters::gainPlain(normalized)
            : param(index).toPlain(normalized);
        if (!std::isfinite(result)) return double(param(index).def);
        // Decode the exact nominal 0 dB anchor without a float FMA residue.
        // Adjacent automation values keep their ordinary continuous mapping.
        if (index == 0 && normalized == param(0).toNormalised(0.f)) return 0;
        return result;
    }
    // HP1, HP2, Color, Input Gain, compressor/makeup, limiter.
    std::array<IdleGate,6> idleGates{};
    int measuredHpPhase[2]={};
    float callbackFloor=1.e-18f;
    float hpBias[2]={1.e-18f,1.e-18f};
    unsigned hpBiasRemaining[2]={};
    // Measured kernels: 1=44.1k (own-wake ramp), 2=48k, 3=96k; 0=original fallback.
    int identifiedHpPair=0;
    float measuredB0=1,measuredA1=0,measuredA2=0;
    float measuredSecondB0=1,measuredSecondA1=0,measuredSecondA2=0;
    std::array<std::array<Biquad, 3>, 2> filters{};
    std::array<Coefficients, 2> highpassTarget{};
    Coefficients highpassInitial;
    ColorStorageState colorStorage;
    uint64_t colorFrames=0,colorSleepFrames=0;bool colorActive=false;
    double sampleRate = 44100, smooth = .001, envelope = 0;
    double outputGain = 1;
    float inputGainState = 0, colorFrequencyState = 40, colorGainState = 0, makeupDbState = 1, controlDecay = .99773406982421875f;
    float kneeState = .9f;
    float thresholdState = 1;
    uint64_t frameCount = 0;
    int startupPhase = 0;
    bool activated = false;
    bool highpassStartup = true;
};
MPC_PLUGIN_ENTRY(Fatstack)
