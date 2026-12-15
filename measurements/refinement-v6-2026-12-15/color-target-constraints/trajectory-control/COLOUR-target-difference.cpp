
// Research hypothesis: coefficient accumulation and signal arithmetic both
// use floats. The first audio wake snaps; ordinary reactivation retains state.
struct TargetDifferenceColourRamp {
    std::array<float,5> previousTarget{1,0,0,0,0};
    std::array<float,5> current{1,0,0,0,0}, delta{};
    static std::array<float,5> calculate(double rate,float frequency,float gainDb) {
#if defined(__clang__)
#pragma clang fp contract(off)
#endif
        if(gainDb==0.f) return {1,0,0,0,0};
        const float w=static_cast<float>(6.283185307179586476925286766559
            *std::min(double(frequency),rate*.45)/rate);
        const float sine=std::sin(w),cosine=std::cos(w);
        const float amplitude=std::sqrt(fatstackMath::decibels(gainDb));
        const float alpha=sine*std::sinh(static_cast<float>(std::log(2.))* .5f *1.893f*w/sine);
        const float scale=1.f/(1.f+alpha/amplitude);
        return {(1.f+alpha*amplitude)*scale,-2.f*cosine*scale,
                (1.f-alpha*amplitude)*scale,-2.f*cosine*scale,
                (1.f-alpha/amplitude)*scale};
    }
    Coefficients sample(double rate,float frequency,float gainDb,unsigned phase,bool firstWake) {
        if(phase==0) {
            const auto target=calculate(rate,frequency,gainDb);
            for(size_t k=0;k<5;++k)delta[k]=(target[k]-previousTarget[k])*(1.f/32.f);
            previousTarget=target;
        }
        if(firstWake) { current=calculate(rate,frequency,gainDb);delta.fill(0.f); }
        const Coefficients result{current[0],current[1],current[2],current[3],current[4]};
        for(size_t k=0;k<5;++k)current[k]+=delta[k];
        return result;
    }
};
