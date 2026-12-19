// Owned elementary Float limiter and retained-control lifecycle regressions.
// These invariants do not establish equivalence to another implementation.
#define FATSTACK_BASELINE 1
#define main forcing_suite_main
#include "anti_denormal.cpp"
#undef main

namespace {
// Independent oracle: form the Float subtraction, then round the exact
// double product-plus-sum once. All operands here are bounded near [0,1].
float rawStep(float previous,float target,float decay) {
    const float difference=previous-target;
    return static_cast<float>(double(decay)*double(difference)+double(target));
}
float step(float previous,float target,float decay) {
    const float next=rawStep(previous,target,decay);
    return next==previous?target:next;
}
float elapsed(float decay,uint64_t frames) {
    // Store powers first, then combine selected bits from low to high. Each
    // multiplication rounds to Float; std::pow and serial stepping differ.
    std::array<float,64> powers{};powers[0]=decay;
    for(unsigned bit=1;bit<64;++bit)powers[bit]=powers[bit-1]*powers[bit-1];
    float result=1.f;
    for(unsigned bit=0;bit<64;++bit)if((frames>>bit)&1u)result*=powers[bit];
    return result;
}
float advance(float previous,float target,float decay,uint64_t skipped,uint64_t active) {
    require(active>0,"oracle requires at least one active frame");
    previous=step(previous,target,elapsed(decay,skipped+1));
    while(--active)previous=step(previous,target,decay);
    return previous;
}
float clipOracle(float input,float knee) {
    const float magnitude=std::abs(input);
    if(magnitude<=knee)return input;
    if(knee==1.f)return std::copysign(1.f,input);
    const float width=1.f-knee;
    const float offset=magnitude-knee;
    const float argument=offset/width;
    const float curved=static_cast<float>(std::tanh(double(argument)));
    return std::copysign(static_cast<float>(double(curved)*double(width)+double(knee)),input);
}
void finiteAudio(const Audio&a,int channels) {
    for(int ch=0;ch<channels;++ch)for(float x:a.output[ch])
        require(std::isfinite(x)&&std::abs(x)<=1.001f,"ordinary limiter lifecycle audio must remain finite and bounded");
}
void fill(Audio&a,float left=.85f,float right=.73f) {
    std::fill(a.input[0].begin(),a.input[0].end(),left);
    std::fill(a.input[1].begin(),a.input[1].end(),right);
}
void sleepUntil(Fatstack&p,int channels) {
    const int limit=int(p.sampleRate)*4/33+1;
    for(int n=0;p.idleGates[6].awake&&n<limit;++n){Audio tail(33,channels);tail.process(p);}
    require(!p.idleGates[6].awake,"ordinary zero-input tail must eventually let limiter sleep");
    require(p.idleGates[6].quiet>=uint64_t(p.sampleRate),"sleep requires a full quiet timeout");
    require(p.kneeSleepFrames==0,"timeout-crossing active chunk must not count as skipped knee processing");
}

void limiterFloatMath() {
    const float infinity=std::numeric_limits<float>::infinity();
    for(float knee:{0.f,.9f,.95f,std::nextafter(1.f,0.f),1.f}) {
        for(float sign:{1.f,-1.f}) {
            exact(fatstackDynamics::softClip(sign*0.f,knee),sign*0.f,"limiter must retain signed zero");
            exact(fatstackDynamics::softClip(sign*knee,knee),sign*knee,"limiter knee endpoint must be exact");
            if(knee>0.f) {
                const float below=std::nextafter(knee,0.f);
                exact(fatstackDynamics::softClip(sign*below,knee),sign*below,"sample immediately below knee must pass bit for bit");
            }
            for(float magnitude:{std::nextafter(knee,infinity),1.f,1.125f,2.f,32.f}) {
                const float input=sign*magnitude;
                exact(fatstackDynamics::softClip(input,knee),clipOracle(input,knee),"above-knee limiter must use Float quotient, rounded tanh and fused final interpolation");
            }
        }
    }
}

void coldWake() {
    for(double rate:{44100.,48000.,96000.})for(int channels:{1,2})
    for(int quiet:{0,1,17,33,65,int(rate)-1,int(rate),int(rate)+17}) {
        Fatstack p;p.prepare(rate,65);p.set(2,0.f);
        if(quiet){Audio silence(quiet,channels);silence.process(p);finiteAudio(silence,channels);}
        require(!p.idleGates[6].awake,"cold silence must leave the limiter asleep");
        require(p.kneeSleepFrames==uint64_t(quiet),"cold knee clock must count only skipped processing frames");
        exact(p.kneeState,.9f,"sleeping cold knee must retain its actual seed");
        p.set(2,50.f);Audio wake(65,channels);fill(wake);wake.process(p);
        require(p.idleGates[6].awake,"ordinary signal must wake the limiter in its first64-frame chunk");
        exact(p.kneeState,advance(.9f,.95f,p.controlDecay,quiet,65),"wake knee must apply elapsed Float power to retained state before active stepping");
        require(p.kneeSleepFrames==0,"wake must consume skipped knee frames exactly once");
        finiteAudio(wake,channels);
    }
}

void firstWaveAndReentry() {
    bool sawTimeoutOvershoot=false;
    for(double rate:{44100.,48000.,96000.})for(int channels:{1,2}) {
        std::array<bool,3> distinguishesSnap{};
        // Frozen amplitude sweep avoids tuning a probe to a filter response.
        for(float amplitude:{.55f,.65f,.75f,.85f,.95f}) {
        Fatstack p;p.prepare(rate,65);p.set(2,100.f);
        Audio initial(65,channels);fill(initial);initial.process(p);
        for(int episode=0;episode<3;++episode) {
            sleepUntil(p,channels);
            sawTimeoutOvershoot|=p.idleGates[6].quiet>uint64_t(rate);
            const float retained=p.kneeState;
            // Change twice while asleep: no elapsed smoothing is committed
            // until wake, and its target is the current request at that time.
            p.set(2,episode%2?100.f:0.f);
            Audio silentChange(17,channels);silentChange.process(p);
            exact(p.kneeState,retained,"asleep knee must retain actual state across non-stagnating Color changes");
            require(p.kneeSleepFrames==17,"reentry elapsed clock starts after timeout, independently of gate quiet count");
            p.set(2,episode%2?0.f:50.f);
            const float target=episode%2?.9f:.95f;
            const float expected=advance(retained,target,p.controlDecay,17,1);
            require(bits(expected)!=bits(target),"short skipped interval must distinguish retained-state wake from an expired target snap");
            Audio wake(1,channels);fill(wake,amplitude,-amplitude);wake.process(p);
            exact(p.kneeState,expected,"first reentry frame must use retained knee and skipped-frame decay, without expired snap");
            require(p.kneeSleepFrames==0,"first reentry frame consumes the elapsed clock");
            for(int ch=0;ch<channels;++ch) {
                // Read the upstream stage's actual Float output; independently
                // compose only the downstream memoryless signal operations.
                const float filtered=static_cast<float>(p.filters[ch][2].y1);
                const float gained=filtered*fatstackMath::decibels(p.inputGainState);
                const float reduced=gained*fatstackDynamics::reduction(static_cast<float>(p.envelope),p.thresholdState);
                const float madeUp=reduced*fatstackMath::decibels(p.makeupDbState);
                const float normalized=madeUp*fatstackMath::decibels(.1f);
                const float post=fatstackMath::decibels(-.1f);
                const float output=clipOracle(normalized,expected)*post;
                exact(wake.output[ch][0],output,"public first reentry sample must use independently predicted retained knee");
                distinguishesSnap[episode]=distinguishesSnap[episode] || bits(output)!=bits(clipOracle(normalized,target)*post);
            }
            Audio rest(64,channels);fill(rest);rest.process(p);
            exact(p.kneeState,advance(expected,target,p.controlDecay,0,64),"remaining awake samples must use ordinary single-frame smoothing");
            finiteAudio(wake,channels);finiteAudio(rest,channels);
        }
        }
        for(bool distinguished:distinguishesSnap)require(distinguished,"first-wave sweep must distinguish expired target snapping in public output for every reentry");
    }
    require(sawTimeoutOvershoot,"reentry matrix must exercise a timeout-crossing chunk with quiet-count overshoot");
}

void alreadyAwakeRateAndReset() {
    Fatstack p;p.prepare(96000,65);p.set(2,100.f);
    Audio active(97);fill(active);active.process(p);
    require(p.idleGates[6].awake,"sustained ordinary input must keep the limiter active");
    const float before=p.kneeState;p.set(2,0.f);
    Audio next(1);fill(next);next.process(p);
    exact(p.kneeState,step(before,.9f,p.controlDecay),"Color changes while already awake must retain ordinary one-frame smoothing");
    p.reset();p.set(2,0.f);Audio quiet(33);quiet.process(p);
    const float oldDecay=p.controlDecay;
    p.publicRateNotify(48000);
    exact(p.kneeState,.9f,"public rate notification must retain sleeping knee state");
    require(p.kneeSleepFrames==33,"public rate notification must preserve skipped-frame clock");
    require(bits(advance(.9f,.95f,oldDecay,33,1))!=bits(advance(.9f,.95f,p.controlDecay,33,1)),"rate probe must distinguish old and new elapsed decay");
    p.set(2,50.f);Audio wake(1);fill(wake);wake.process(p);
    exact(p.kneeState,advance(.9f,.95f,p.controlDecay,33,1),"first wake at a changed rate must use new decay with retained elapsed frames");
    p.reset();
    exact(p.kneeState,.9f,"explicit reset must restore cold knee seed");
    require(p.kneeSleepFrames==0&&!p.idleGates[6].awake,"explicit reset must clear elapsed clock and activity");
    Audio resetWake(65);fill(resetWake);resetWake.process(p);
    exact(p.kneeState,advance(.9f,.95f,p.controlDecay,0,65),"reset must restore zero-elapsed cold wake at current rate");
    finiteAudio(active,2);finiteAudio(next,2);finiteAudio(wake,2);finiteAudio(resetWake,2);
}

void stagnationBoundaries() {
    for(double rate:{44100.,48000.,96000.})for(int direction:{-1,1}) {
        Fatstack p;p.prepare(rate,1);p.set(2,50.f);
        const float target=.95f;
        float last=target;
        for(unsigned n=0;n<4096;++n) {
            const float candidate=std::nextafter(last,direction>0?1.f:0.f);
            if(rawStep(candidate,target,p.controlDecay)!=candidate)break;
            last=candidate;
        }
        require(last!=target,"Float stagnation interval must contain adjacent state values");
        const float outside=std::nextafter(last,direction>0?1.f:0.f);
        require(rawStep(outside,target,p.controlDecay)!=outside,"probe must straddle the exact stagnation boundary");
        exact(smoothFloat(last,target,p.controlDecay),target,"stagnating step must absorb exactly to target");
        exact(smoothFloat(outside,target,p.controlDecay),rawStep(outside,target,p.controlDecay),"first non-stagnating step must preserve its rounded FMA result");
        p.kneeState=last;Audio quiet(1);quiet.process(p);
        exact(p.kneeState,target,"sleeping chunk must apply explicit stagnation absorption without waking");
        require(!p.idleGates[6].awake&&p.kneeSleepFrames==1,"stagnation absorption must not consume the skipped-frame clock");
        p.kneeState=outside;quiet.process(p);
        exact(p.kneeState,outside,"sleeping non-stagnating state must remain retained");
        require(p.kneeSleepFrames==2,"retained asleep state must keep accumulating skipped frames");
    }
}
}
int main(){try{mpc::ScopedDenormalsOff denormals;limiterFloatMath();coldWake();firstWaveAndReentry();alreadyAwakeRateAndReset();stagnationBoundaries();std::cout<<"PASS "<<checks<<" limiter checks: Float endpoints/order,cold wake,retained reentry,independent elapsed clock,first waveform sample,rate/reset,stagnation,finite mono/stereo audio\n";return 0;}catch(const std::exception&e){std::cerr<<"FAIL after "<<checks<<" checks: "<<e.what()<<"\n";return 1;}}
