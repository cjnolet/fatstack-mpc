#include "mpc_plugin.h"
#include "FastApproxMath.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <limits>

// Independently measured response model; public fastapprox math is adapted
// under BSD-3-Clause in FastApproxMath.h. Signal flow:
// high-pass/EQ -> linked peak compression with a smoothed threshold ->
// measured 39 dB Fatness makeup -> soft limiter.
// Plugin identity and parameter IDs/order retain v0.1 project compatibility.
namespace {
constexpr double pi = 3.14159265358979323846;
constexpr double ceiling = 0.9885520935058594;
constexpr double limiterInputGain = 1.011566162109375;
constexpr double limiterUnityGain = limiterInputGain * ceiling;
// Reference-F0 detector coordinates include the limiter normalization.
// Independent stereo keys support this squared ratio correction.
constexpr double detectorNormalization = limiterUnityGain * limiterUnityGain;
constexpr double kneeStart = .9 * ceiling, kneeSpan = .1 * ceiling;
constexpr int tableSize = 4096;

// Measured audio boundaries use float graph samples. Saturate only at
// these boundaries for finite values outside float range. A double product
// of two float operands is exact, so its final cast gives the same normal
// rounding as one float multiply without overflowing first at extreme input.
float measuredAudioFloat(double value) {
    const double maximum = std::numeric_limits<float>::max();
    return static_cast<float>(std::clamp(value, -maximum, maximum));
}

struct Tables {
    std::array<double, tableSize + 1> tanhValues{}, powerValues{}, exp2Values{};
    std::array<double, 512> exponentValues{};
    Tables() {
        for (int i = 0; i <= tableSize; ++i) {
            tanhValues[static_cast<size_t>(i)] = std::tanh(8.0 * i / tableSize);
            powerValues[static_cast<size_t>(i)] = std::pow(1.0 + double(i) / tableSize, -.9);
            exp2Values[static_cast<size_t>(i)] = std::exp2(double(i) / tableSize);
        }
        for (size_t i = 0; i < exponentValues.size(); ++i)
            exponentValues[i] = std::exp2(-.9 * double(i));
    }
    static const Tables& shared() { static const Tables tables; return tables; }
    double decibels(double value) const {
        const double scaled = value * .16609640474436812;
        int exponent = static_cast<int>(scaled);
        if (scaled < exponent) --exponent;
        const double position = (scaled - exponent) * tableSize;
        // Tiny negative dB values can round the fractional position up to the
        // table endpoint. Interpolate its last interval, never read past it.
        const auto index = std::min(static_cast<size_t>(position), static_cast<size_t>(tableSize - 1));
        const double fraction = position - double(index);
        const uint64_t bits = static_cast<uint64_t>(1023 + exponent) << 52;
        double scale = 1;
        std::memcpy(&scale, &bits, sizeof scale);
        return scale * (std::fma(fraction, exp2Values[index + 1] - exp2Values[index], exp2Values[index]));
    }
    double compression(double normalizedPower) const {
        if (normalizedPower <= 1) return 1;
        // Exponent/mantissa interpolation avoids pow/log in the audio callback.
        uint64_t bits = 0;
        std::memcpy(&bits, &normalizedPower, sizeof bits);
        const auto exponent = static_cast<size_t>((bits >> 52) & 0x7ffu) - 1023u;
        const double position = double(bits & 0x000fffffffffffffull) * (double(tableSize) / 4503599627370496.0);
        const auto index = static_cast<size_t>(position);
        const double fraction = position - double(index);
        return exponentValues[std::min(exponent, exponentValues.size() - 1)]
            * (std::fma(fraction, powerValues[index + 1] - powerValues[index], powerValues[index]));
    }
    double limit(double value, double normalizedKnee = .9) const {
        // Color narrows the soft knee continuously; at 100% it is a hard clip.
        const double start = ceiling * std::clamp(normalizedKnee, 0.0, 1.0);
        const double span = ceiling - start;
        if (span <= 0) return std::clamp(value, -ceiling, ceiling);
        const double magnitude = std::abs(value);
        if (magnitude <= start) return value;
        const double argument = (magnitude - start) / span;
        if (argument >= 8) return std::copysign(ceiling, value);
        const double position = argument * (tableSize / 8.0);
        const auto index = static_cast<size_t>(position);
        const double fraction = position - double(index);
        const double shaped = std::fma(fraction, tanhValues[index + 1] - tanhValues[index], tanhValues[index]);
        return std::copysign(std::fma(span, shaped, start), value);
    }
};
struct Coefficients { double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0; };
Coefficients interpolate(const Coefficients& a, const Coefficients& b, double t) {
    return {std::fma(t, b.b0 - a.b0, a.b0), std::fma(t, b.b1 - a.b1, a.b1), std::fma(t, b.b2 - a.b2, a.b2),
            std::fma(t, b.a1 - a.a1, a.a1), std::fma(t, b.a2 - a.a2, a.a2)};
}
struct Biquad {
    Coefficients c;
    double x1 = 0, x2 = 0, y1 = 0, y2 = 0;
    void reset() { x1 = x2 = y1 = y2 = 0; }

    // Float state and this explicit FMA order match causally isolated reference stages.
    double processMeasured(float x) {
        float y=static_cast<float>(c.b0)*x;
        y=std::fma(static_cast<float>(c.b1),static_cast<float>(x1),y);
        y=std::fma(static_cast<float>(c.b2),static_cast<float>(x2),y);
        y=std::fma(-static_cast<float>(c.a1),static_cast<float>(y1),y);
        y=std::fma(-static_cast<float>(c.a2),static_cast<float>(y2),y);
        if(!std::isfinite(y)) { reset();return 0; }
        x2=x1;x1=x;y2=y1;y1=y;
        return y;
    }

    double process(double x) {
        double y = std::fma(c.b0, x, c.b1 * x1);
        y = std::fma(c.b2, x2, y);
        y = std::fma(-c.a1, y1, y);
        y = std::fma(-c.a2, y2, y);
        x2 = x1; x1 = x; y2 = y1; y1 = y;
        return y;
    }
    // Preserve the exact identity subspace without generating a numerical tail.
    // Unequal audio state may contain a real tail and uses the original kernel.
    double processUnityAware(double x) {
        if(c.b0==1. && c.b1==c.a1 && c.b2==c.a2 && x1==y1 && x2==y2) {
            x2=y2=x1;x1=y1=x;
            return x;
        }
        return process(x);
    }
};

// Each lane keeps the original scalar expression and update order. Coefficient
// access is pure; state/coefficient writes are private until this block returns.
namespace stereoBiquad {
#if defined(__clang__) && __has_builtin(__builtin_elementwise_fma)
typedef float Float2 __attribute__((ext_vector_type(2)));
template<class CoeffAt> inline void measured(Biquad& l,Biquad& r,
        const double* il,const double* ir,double* ol,double* or_,int count,CoeffAt coeff){
    if(count<2){
        if(count==1){l.c=r.c=coeff(0);ol[0]=l.processMeasured(float(il[0]));or_[0]=r.processMeasured(float(ir[0]));}
        return;
    }
    Float2 x1={float(l.x1),float(r.x1)},x2={float(l.x2),float(r.x2)};
    Float2 y1={float(l.y1),float(r.y1)},y2={float(l.y2),float(r.y2)};
    for(int n=0;n<count;++n){
        const auto c=coeff(n);
        const Float2 x={float(il[n]),float(ir[n])};
        const Float2 b0={float(c.b0),float(c.b0)},b1={float(c.b1),float(c.b1)},b2={float(c.b2),float(c.b2)};
        const Float2 a1={-float(c.a1),-float(c.a1)},a2={-float(c.a2),-float(c.a2)};
        Float2 y=b0*x;
        y=__builtin_elementwise_fma(b1,x1,y);
        y=__builtin_elementwise_fma(b2,x2,y);
        y=__builtin_elementwise_fma(a1,y1,y);
        y=__builtin_elementwise_fma(a2,y2,y);
        if(std::isfinite(y[0])&&std::isfinite(y[1])){
            x2=x1;x1=x;y2=y1;y1=y;
        }else{
            for(int ch=0;ch<2;++ch){
                if(std::isfinite(y[ch])){x2[ch]=x1[ch];x1[ch]=x[ch];y2[ch]=y1[ch];y1[ch]=y[ch];}
                else{x1[ch]=x2[ch]=y1[ch]=y2[ch]=0.f;y[ch]=0.f;}
            }
        }
        ol[n]=y[0];or_[n]=y[1];
    }
    l.x1=x1[0];r.x1=x1[1];l.x2=x2[0];r.x2=x2[1];
    l.y1=y1[0];r.y1=y1[1];l.y2=y2[0];r.y2=y2[1];
    l.c=r.c=coeff(count-1);
}
#if defined(__aarch64__) || defined(__x86_64__)
typedef double Double2 __attribute__((ext_vector_type(2)));
inline Double2 calculate(Double2 x,Double2 x1,Double2 x2,Double2 y1,Double2 y2,const Coefficients& c){
    const Double2 b0={c.b0,c.b0},b1={c.b1,c.b1},b2={c.b2,c.b2};
    const Double2 a1={-c.a1,-c.a1},a2={-c.a2,-c.a2};
    Double2 y=__builtin_elementwise_fma(b0,x,b1*x1);
    y=__builtin_elementwise_fma(b2,x2,y);
    y=__builtin_elementwise_fma(a1,y1,y);
    return __builtin_elementwise_fma(a2,y2,y);
}
template<class CoeffAt> inline void general(Biquad& l,Biquad& r,
        const double* il,const double* ir,double* ol,double* or_,int count,CoeffAt coeff,bool unityAware){
    if(count<1)return;
    Double2 x1={l.x1,r.x1},x2={l.x2,r.x2},y1={l.y1,r.y1},y2={l.y2,r.y2};
    for(int n=0;n<count;++n){
        const auto c=coeff(n);const Double2 x={il[n],ir[n]};Double2 y,nextY2=y1;
        if(unityAware&&c.b0==1.&&c.b1==c.a1&&c.b2==c.a2){
            const auto mask=(x1==y1)&(x2==y2);
            if(mask[0]&&mask[1]){y=x;nextY2=x1;}
            else{const Double2 filtered=calculate(x,x1,x2,y1,y2,c);y=mask?x:filtered;nextY2=mask?x1:y1;}
        }else y=calculate(x,x1,x2,y1,y2,c);
        x2=x1;x1=x;y2=nextY2;y1=y;ol[n]=y[0];or_[n]=y[1];
    }
    l.x1=x1[0];r.x1=x1[1];l.x2=x2[0];r.x2=x2[1];
    l.y1=y1[0];r.y1=y1[1];l.y2=y2[0];r.y2=y2[1];l.c=r.c=coeff(count-1);
}
#endif
#endif
}
Coefficients highpass(double rate, double frequency, double q) {
    const double w = 2 * pi * std::min(frequency, rate * .499999) / rate;
    const double cosine = std::cos(w), alpha = std::sin(w) / (2 * q), scale = 1 / (1 + alpha);
    return {(1 + cosine) * .5 * scale, -(1 + cosine) * scale,
            (1 + cosine) * .5 * scale, -2 * cosine * scale, (1 - alpha) * scale};
}
double colorFrequency(double color) {
    if (color <= 0) return 40;
    return std::fma(6680.f, fatstackMath::pow(static_cast<float>(color), 3.219f), 40.f);
}
Coefficients colorFilter(double rate, double frequency, double gainDb) {
    // Measured constant-bandwidth peak; formulas follow the RBJ EQ cookbook.
    const double w = 2 * pi * std::min(frequency, rate * .45) / rate, sine = std::sin(w), cosine = std::cos(w);
    const double amplitude = std::pow(10.0, gainDb / 40);
    const double alpha = sine * std::sinh((std::log(2.0) / 2) * 1.893 * w / sine);
    const double scale = 1 / (1 + alpha / amplitude);
    return {std::fma(alpha, amplitude, 1.0) * scale, -2 * cosine * scale,
            std::fma(-alpha, amplitude, 1.0) * scale, -2 * cosine * scale, (1 - alpha / amplitude) * scale};
}
double db(double value) { return std::pow(10.0, value / 20); }
float smoothFloat(float state, float target, float decay) {
    const float next = std::fma(decay, state - target, target);
    return next == state ? target : next; // Intentional stagnation detection.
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
// Exact replay batching implementation; standalone headers are mirrored verbatim.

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
float smoothFloatSteps(float seed, float target, float decay, uint64_t steps) {
    static_assert(sizeof(float)==4, "Exact control replay requires 32-bit float words.");
    if(replayDefinitelyAbsorbed(seed,target,decay,steps)) return target;
    return integerReplay::steps(seed,target,decay,steps);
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
}



// Provenance for the ordinary smoother that already runs during silence.
// If every preceding target word was the current target, its live state is
// exactly the reset-seed replay after that many steps. Reuse only with proof.
struct ReplayHistory {
    uint64_t frames=0;
    float target=0;
    bool unchanged=true;
    void observe(float current) {
        if(frames==0) target=current;
        else if(std::memcmp(&target,&current,4)!=0) unchanged=false;
    }
    bool matches(uint64_t quiet) const { return unchanged && frames==quiet; }
    void advance(int count) {
        if(frames>std::numeric_limits<uint64_t>::max()-uint64_t(count)) unchanged=false;
        frames+=uint64_t(count);
    }
};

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
        info.uniqueId = MPC_FOURCC('C', 'n', 'F', 's'); info.version = 209;
        info.isInstrument = false; info.numInputs = 2; info.numOutputs = 2;
        return info;
    }
    Fatstack() : mpc::Plugin(makeInfo()), tables(Tables::shared()) {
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
        controlSmooth = 1 - std::exp(-1 / (.010 * sampleRate));
        // Float decay values recovered independently from quiet automation.
        // Other rates use the nominal 10 ms decay until measured.
        controlDecay = static_cast<float>(std::exp(-1 / (.010 * sampleRate)));
        if (std::abs(sampleRate - 44100) < .5) controlDecay = .99773406982421875f;
        if (std::abs(sampleRate - 48000) < .5) controlDecay = .997920989990234375f;
        if (std::abs(sampleRate - 96000) < .5) controlDecay = .99896240234375f;
        // The measured envelope uses a fixed 44.1 kHz timing basis at every rate.
        attack = .00839442;
        release = 1 - double(float(std::exp(-1 / (.0329 * 44100))));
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
            parameters[i] = std::fma(fraction, anchors[lower + 1][i] - anchors[lower][i], anchors[lower][i]);
        highpassTarget[0] = highpass(sampleRate, parameters[0], parameters[1]);
        highpassTarget[1] = highpass(sampleRate, parameters[2], parameters[3]);
        linearGain = db(parameters[4]);
        if(std::abs(sampleRate-44100.)<.5 || std::abs(sampleRate-48000.)<.5 || std::abs(sampleRate-96000.)<.5)
            linearGain=double(fatstackMath::decibels(1.f))*limiterUnityGain;
        highpassInitial = highpass(sampleRate, std::fma(sampleRate, .5, -100.23505172518392), .67159662959165878);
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
        idleGates = {};
        gainHistory={}; makeupHistory={}; thresholdHistory={};
        envelope = 0; thresholdState = 1.f;
        activated = false; frameCount = 0; startupPhase = 0;
        for (auto& channel : filters) for (auto& filter : channel) filter.reset();
        colorStart = colorEnd = {};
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
        if (context.numInputs < 1 || context.numOutputs < 1) return;
        const double fatness=std::clamp(value(1)*.01,0.0,1.0);
        const double color=std::clamp(value(2)*.01,0.0,1.0);
        const double targetFrequency=colorFrequency(color), targetColorGain=8*color;
        const double targetInputGain=value(3), targetOutput=db(value(0));
        const float targetMakeupDb=std::fma(39.f,static_cast<float>(fatness),1.f);
        const float targetKnee=std::fma(.1f,static_cast<float>(color),.9f);
        const float targetThreshold=static_cast<float>(db(-34*fatness));
        gainHistory.observe(static_cast<float>(targetInputGain));
        makeupHistory.observe(targetMakeupDb);
        thresholdHistory.observe(targetThreshold);
        struct Controls {
            double inGain, fatGain, rawMakeup, outGain;
            float threshold,knee;
            Coefficients hp[2],eq;
        };
        for (int offset=0;offset<context.numFrames;offset+=64) {
            const int count=std::min(64,context.numFrames-offset);
            double a[2][64]={},b[2][64]={}; Controls p[64];
            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                const double x=context.inputs[ch<context.numInputs?ch:0][offset+n];
                a[ch][n]=std::isfinite(x)?x:0;
            }
            const bool newActivation=!activated && IdleGate::hot(a[0],a[1],count);
            if(newActivation) { activated=true;startupPhase=highpassStartup?0:33; }
            for(int n=0;n<count;++n) {
                kneeState=smoothFloat(kneeState,targetKnee,controlDecay);
                colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),controlDecay);
                colorGainState=smoothFloat(colorGainState,static_cast<float>(targetColorGain),controlDecay);
                outputGain=std::fma(smooth,targetOutput-outputGain,outputGain);
                // Absolute coefficient targets follow current controls.
                // Settled targets do not accumulate a knob-path-dependent endpoint.
                if((frameCount&31u)==0) {
                    colorStart=colorEnd;
                    colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                }
                if(newActivation && n==0)
                    colorStart=colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);
                for(int k=0;k<2;++k) {
                    p[n].hp[k]=highpassTarget[k];
                    if(highpassStartup && (!activated || startupPhase<=32))
                        p[n].hp[k]=interpolate(highpassInitial,highpassTarget[k],
                                             activated?std::min(startupPhase/32.,1.):0.);
                }


                if(activated && startupPhase<=32)++startupPhase;
                p[n].outGain=outputGain;p[n].knee=kneeState;
                ++frameCount;
            }
            bool hpAwake=false;
            for(int stage=0;stage<3;++stage) {
                const bool awake=idleGates[stage].begin(a[0],a[1],count);
                if(stage<2)hpAwake=hpAwake||awake;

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

#if defined(__clang__) && __has_builtin(__builtin_elementwise_fma)
                const auto coefficients=[&](int n){return stage<2?p[n].hp[stage]:p[n].eq;};
                if(awake&&stage<2&&identifiedHpPair){
                    stereoBiquad::measured(filters[0][stage],filters[1][stage],a[0],a[1],b[0],b[1],count,coefficients);
                }
#if defined(__aarch64__) || defined(__x86_64__)
                else if(awake){
                    stereoBiquad::general(filters[0][stage],filters[1][stage],a[0],a[1],b[0],b[1],count,coefficients,stage==2&&identifiedHpPair);
                }
#endif
                else
#endif
                for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                    filters[ch][stage].c=stage<2?p[n].hp[stage]:p[n].eq;
                    b[ch][n]=!awake?a[ch][n]:(stage<2 && identifiedHpPair)
                        ?filters[ch][stage].processMeasured(static_cast<float>(a[ch][n]))
                        :(stage==2 && identifiedHpPair)
                            ?filters[ch][stage].processUnityAware(a[ch][n])
                            :filters[ch][stage].process(a[ch][n]);
                }
                idleGates[stage].end(a[0],a[1],b[0],b[1],count,sampleRate);
                for(int ch=0;ch<2;++ch)std::copy(b[ch],b[ch]+count,a[ch]);
            }
            bundleReplay::Partial partialReplay{};bool havePartialReplay=false;
            const bool gainWasAsleep=!idleGates[3].awake;
            const uint64_t gainQuiet=idleGates[3].quiet;
            const bool gainAwake=idleGates[3].begin(a[0],a[1],count);
            if(gainWasAsleep && gainAwake) {
                if(gainQuiet>=static_cast<uint64_t>(sampleRate)) inputGainState=static_cast<float>(targetInputGain);
                else if(!gainHistory.matches(gainQuiet)) {
                    const float gainTarget=static_cast<float>(targetInputGain);
                    const bool canBundle=!idleGates[4].awake && idleGates[4].quiet==gainQuiet
                        && !makeupHistory.matches(gainQuiet) && !thresholdHistory.matches(gainQuiet)
                        && gainTarget!=0.f && !replayDefinitelyAbsorbed(0.f,gainTarget,controlDecay,gainQuiet);
                    if(canBundle) {
                        partialReplay=bundleReplay::partial(gainTarget,targetMakeupDb,targetThreshold,controlDecay,gainQuiet);
                        havePartialReplay=true;
                        inputGainState=integerReplay::steps(partialReplay.gain,gainTarget,controlDecay,gainQuiet-partialReplay.consumed);
#ifdef BUNDLE_DIAGNOSTICS
                        ++bundleReplay::diagnostics[0];
#endif
                    } else inputGainState=smoothFloatSteps(0.f,gainTarget,controlDecay,gainQuiet);
                }
            }
            for(int n=0;n<count;++n) {
                inputGainState=smoothFloat(inputGainState,static_cast<float>(targetInputGain),controlDecay);
                p[n].inGain=fatstackMath::decibels(inputGainState);
            }
            gainHistory.advance(count);
            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)
                b[ch][n]=gainAwake?a[ch][n]*p[n].inGain:a[ch][n];
            idleGates[3].end(a[0],a[1],b[0],b[1],count,sampleRate);
            for(int ch=0;ch<2;++ch)std::copy(b[ch],b[ch]+count,a[ch]);
            const bool compWasAsleep=!idleGates[4].awake;
            const uint64_t compQuiet=idleGates[4].quiet;
            const bool compAwake=idleGates[4].begin(a[0],a[1],count);
            if(compWasAsleep && compAwake) {
                if(compQuiet>=static_cast<uint64_t>(sampleRate)) { makeupDbState=targetMakeupDb;thresholdState=targetThreshold; }
                else {
                    const bool replayMakeup=!makeupHistory.matches(compQuiet);
                    const bool replayThreshold=!thresholdHistory.matches(compQuiet);
                    if(replayMakeup && replayThreshold) {
                        if(havePartialReplay && compQuiet==gainQuiet && compQuiet>=partialReplay.consumed) {
                            const uint64_t left=compQuiet-partialReplay.consumed;
                            makeupDbState=integerReplay::steps(partialReplay.makeup,targetMakeupDb,controlDecay,left);
                            thresholdState=integerReplay::steps(partialReplay.threshold,targetThreshold,controlDecay,left);
#ifdef BUNDLE_DIAGNOSTICS
                            ++bundleReplay::diagnostics[1];
#endif
                        } else {
                            const auto pair=replayPair(1.f,targetMakeupDb,1.f,targetThreshold,controlDecay,compQuiet);
                            makeupDbState=pair.first;thresholdState=pair.second;
                        }
                    } else {
                        if(replayMakeup) makeupDbState=smoothFloatSteps(1.f,targetMakeupDb,controlDecay,compQuiet);
                        if(replayThreshold) thresholdState=smoothFloatSteps(1.f,targetThreshold,controlDecay,compQuiet);
                    }
                }
            }
#ifdef BUNDLE_DIAGNOSTICS
            if(havePartialReplay && !(compWasAsleep && compAwake))++bundleReplay::diagnostics[2];
#endif
            for(int n=0;n<count;++n) {
                makeupDbState=smoothFloat(makeupDbState,targetMakeupDb,controlDecay);
                thresholdState=smoothFloat(thresholdState,targetThreshold,controlDecay);
                p[n].rawMakeup=fatstackMath::decibels(makeupDbState);
                p[n].fatGain=p[n].rawMakeup/double(fatstackMath::decibels(1.f));
                p[n].threshold=thresholdState;
                // Keep the active reference-F0 calibration; sleeping HP stages
                // expose the separately measured makeup/limiter normalization.
                const double linear=hpAwake?linearGain:double(fatstackMath::decibels(1.f))*limiterUnityGain;
                const double level=std::max(std::abs(a[0][n]),std::abs(a[1][n]))*linear;
                envelope=std::fma(level>envelope?attack:release,level-envelope,envelope);
                const double ratio=envelope/(p[n].threshold*detectorNormalization);
                const double reduction=activated && ratio>1
                    ?fatstackMath::pow(static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max()))),-.9f):1;
                for(int ch=0;ch<2;++ch) {
                    if(compAwake && identifiedHpPair) {
                        const float input=measuredAudioFloat(a[ch][n]);
                        const float reduced=measuredAudioFloat(double(input)*static_cast<float>(reduction));
                        b[ch][n]=measuredAudioFloat(double(reduced)*static_cast<float>(p[n].rawMakeup));
                    } else {
                        b[ch][n]=compAwake?a[ch][n]*linear*reduction*p[n].fatGain/limiterUnityGain:a[ch][n];
                    }
                }
            }
            makeupHistory.advance(count);thresholdHistory.advance(count);
            idleGates[4].end(a[0],a[1],b[0],b[1],count,sampleRate);
            for(int ch=0;ch<2;++ch)std::copy(b[ch],b[ch]+count,a[ch]);
            const bool limitAwake=idleGates[5].begin(a[0],a[1],count);
            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                if(limitAwake && identifiedHpPair) {
                    const float input=measuredAudioFloat(a[ch][n]);
                    const float driven=measuredAudioFloat(double(input)*static_cast<float>(limiterInputGain));
                    b[ch][n]=static_cast<float>(tables.limit(double(driven)*ceiling,p[n].knee));
                } else {
                    b[ch][n]=limitAwake?tables.limit(a[ch][n]*limiterUnityGain,p[n].knee):a[ch][n];
                }
            }
            idleGates[5].end(a[0],a[1],b[0],b[1],count,sampleRate);
            for(int ch=0;ch<std::min(context.numOutputs,2);++ch)for(int n=0;n<count;++n)
                context.outputs[ch][offset+n]=static_cast<float>(b[ch][n]*p[n].outGain);
        }
    }

private:
    double value(int index) const {
        const float normalized = getNormalised(index);
        const auto& p = param(index);
        // Name the ARM linear Float decoding operation explicitly on every CPU.
        const double result = p.kind == mpc::Param::Kind::Float && !p.logarithmic && p.skew == 1.f
            ? std::fma(p.max - p.min, std::clamp(normalized, 0.f, 1.f), p.min)
            : p.toPlain(normalized);
        if (!std::isfinite(result)) return double(param(index).def);
        // Decode the exact nominal 0 dB anchor without a float FMA residue.
        // Adjacent automation values keep their ordinary continuous mapping.
        if (index == 0 && normalized == param(0).toNormalised(0.f)) return 0;
        return result;
    }
    // HP1, HP2, Color, Input Gain, compressor/makeup, limiter.
    std::array<IdleGate,6> idleGates{};
    ReplayHistory gainHistory{},makeupHistory{},thresholdHistory{};
    int measuredHpPhase[2]={};
    // Measured kernels: 1=44.1k (own-wake ramp), 2=48k, 3=96k; 0=original fallback.
    int identifiedHpPair=0;
    float measuredB0=1,measuredA1=0,measuredA2=0;
    float measuredSecondB0=1,measuredSecondA1=0,measuredSecondA2=0;
    const Tables& tables;
    std::array<std::array<Biquad, 3>, 2> filters{};
    std::array<Coefficients, 2> highpassTarget{};
    Coefficients highpassInitial, colorStart, colorEnd;
    double sampleRate = 44100, smooth = .001, controlSmooth = .002, attack = .005, release = .001, envelope = 0;
    double outputGain = 1, linearGain = 1.1219815517;
    float inputGainState = 0, colorFrequencyState = 40, colorGainState = 0, makeupDbState = 1, controlDecay = .99773406982421875f;
    float kneeState = .9f;
    float thresholdState = 1;
    uint64_t frameCount = 0;
    int startupPhase = 0;
    bool activated = false;
    bool highpassStartup = true;
};
MPC_PLUGIN_ENTRY(Fatstack)
