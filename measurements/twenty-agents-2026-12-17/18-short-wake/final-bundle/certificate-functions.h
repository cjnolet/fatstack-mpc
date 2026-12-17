#include <cstdint>
#include <cstring>
#include <cmath>
#include <limits>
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
