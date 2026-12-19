// Owned limiter wake lifecycle regressions. The modeled wake rule is a
// measured candidate; these invariants do not establish vendor equivalence.
#define FATSTACK_BASELINE 1
#define main forcing_suite_main
#include "anti_denormal.cpp"
#undef main

namespace {
float step(float previous,float target,float decay) {
    const float difference=previous-target;
    const float next=std::fma(decay,difference,target);
    return next==previous?target:next;
}
float serial(float previous,float target,float decay,uint64_t frames) {
    while(frames--)previous=step(previous,target,decay);
    return previous;
}
float lazy(float seed,float target,float decay,uint64_t quiet,uint64_t active) {
    float factor=1.f,base=decay;uint64_t exponent=quiet+1;
    while(exponent){if(exponent&1u)factor*=base;exponent>>=1u;if(exponent)base*=base;}
    return serial(step(seed,target,factor),target,decay,active-1);
}
void finiteAudio(const Audio&a,int channels) {
    for(int ch=0;ch<channels;++ch)for(float x:a.output[ch])
        require(std::isfinite(x)&&std::abs(x)<=1.001f,"ordinary limiter lifecycle audio must remain finite and bounded");
}
void fill(Audio&a,float left=.85f,float right=.73f) {
    std::fill(a.input[0].begin(),a.input[0].end(),left);
    std::fill(a.input[1].begin(),a.input[1].end(),right);
}

void coldWake() {
    for(double rate:{44100.,48000.,96000.})for(int channels:{1,2})
    for(int quiet:{0,1,17,33,65,int(rate)-1,int(rate),int(rate)+17}) {
        Fatstack p;p.prepare(rate,65);p.set(2,0.f);
        if(quiet){Audio silence(quiet,channels);silence.process(p);finiteAudio(silence,channels);}
        require(!p.idleGates[6].awake,"cold silence must leave the limiter asleep");
        const uint64_t elapsed=p.idleGates[6].quiet;
        require(elapsed==uint64_t(quiet),"limiter quiet count must include full original silent callbacks");
        p.set(2,50.f);Audio wake(65,channels);fill(wake);wake.process(p);
        require(p.idleGates[6].awake,"ordinary signal must wake the limiter in its first64-frame chunk");
        const float target=.95f;
        const float expected=elapsed>=uint64_t(rate)?target:lazy(.9f,target,p.controlDecay,elapsed,65);
        exact(p.kneeState,expected,"wake knee must snap after long silence or replay the CURRENT target with elapsed Float decay before active stepping");
        finiteAudio(wake,channels);
    }
}

void waveformWake() {
    Fatstack p;p.prepare(96000,65);p.set(2,100.f);
    Audio silence(96017);silence.process(p);
    const float oldKnee=p.kneeState;
    require(oldKnee>.99f,"precondition: prior Color made the global knee differ substantially from the new wake target");
    p.set(2,0.f);Audio wake(1);fill(wake,.85f,.85f);wake.process(p);
    exact(p.kneeState,.9f,"long-silence Color change must use the new knee immediately on wake");
    for(int ch=0;ch<2;++ch) {
        const float hp=static_cast<float>(p.filters[ch][1].y1);
        const float gained=hp*fatstackMath::decibels(0.f);
        const float madeUp=gained*fatstackMath::decibels(1.f);
        const float normalized=madeUp*fatstackMath::decibels(.1f);
        const float expected=fatstackDynamics::softClip(normalized,.9f)*fatstackMath::decibels(-.1f);
        exact(wake.output[ch][0],expected,"public first wake sample must use the newly snapped limiter knee");
        const float oldGlobal=fatstackDynamics::softClip(normalized,step(oldKnee,.9f,p.controlDecay))*fatstackMath::decibels(-.1f);
        require(std::abs(expected-oldGlobal)>1e-5f,"waveform probe must distinguish the wake rule from the old global knee clock");
    }
    finiteAudio(wake,2);
}

void repeatedIdle() {
    for(int channels:{1,2}) {
        Fatstack p;p.prepare(96000,65);p.set(2,50.f);
        Audio initial(65,channels);fill(initial);initial.process(p);
        for(int episode=0;episode<3;++episode) {
            Audio tail(192257,channels);tail.process(p);
            require(!p.idleGates[6].awake&&p.idleGates[6].quiet>=96000,"sustained quiet must expire the limiter before a repeated wake");
            p.set(2,episode%2?0.f:100.f);
            Audio silentChange(17,channels);silentChange.process(p);
            p.set(2,episode%2?50.f:0.f);
            const float target=episode%2?.95f:.9f;
            Audio wake(65,channels);fill(wake);wake.process(p);
            exact(p.kneeState,target,"every expired wake must use its current Color target despite intermediate silent Color changes");
            finiteAudio(wake,channels);
        }
    }
}

void alreadyAwakeAndReset() {
    Fatstack p;p.prepare(96000,65);p.set(2,100.f);
    Audio active(97);fill(active);active.process(p);
    require(p.idleGates[6].awake,"sustained ordinary input must keep the limiter active");
    const float before=p.kneeState;p.set(2,0.f);
    Audio next(1);fill(next);next.process(p);
    exact(p.kneeState,step(before,.9f,p.controlDecay),"Color changes while already awake must retain ordinary one-frame smoothing");
    p.reset();p.set(2,0.f);Audio quiet(33);quiet.process(p);
    p.set(2,50.f);Audio wake(65);fill(wake);wake.process(p);
    exact(p.kneeState,lazy(.9f,.95f,p.controlDecay,33,65),"reset must restore the cold short-wake rule");
    finiteAudio(active,2);finiteAudio(next,2);finiteAudio(wake,2);
}
}
int main(){try{mpc::ScopedDenormalsOff denormals;coldWake();waveformWake();repeatedIdle();alreadyAwakeAndReset();std::cout<<"PASS "<<checks<<" limiter knee checks: cold/early wake,long silence,Color changes,first waveform sample,repeated idle,resets,finite mono/stereo audio\n";return 0;}catch(const std::exception&e){std::cerr<<"FAIL after "<<checks<<" checks: "<<e.what()<<"\n";return 1;}}
