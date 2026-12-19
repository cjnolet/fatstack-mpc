// Owned arithmetic/lifecycle regression. No original plugin or recordings.
// Reuse only the public host/context and assertion helper from forcing tests.
#define FATSTACK_BASELINE 1
#define main reused_forcing_suite_main
#ifndef FORCING_HELPER
#define FORCING_HELPER "anti_denormal.cpp"
#endif
#include FORCING_HELPER
#undef main

namespace {
int collapseDifferences=0, serialDifferences=0, unfusedDifferences=0;
float stagedMakeup(float percent) {
    volatile float product=percent*39.f;
    volatile float scaled=product*.01f;
    volatile float result=1.f+scaled;
    return result;
}
float stagedThreshold(float percent) {
    volatile float fraction=percent*.01f;
    volatile float product=34.f*fraction;
    volatile float decibels=-1.f-product;
    return fatstackMath::pow(10.f,decibels/20.f);
}
float stagedColor(float fraction) {
    if(fraction<=0.f)return 40.f;
    volatile float nonlinear=fatstackMath::pow(fraction,3.219f);
    volatile float scaled=6680.f*nonlinear;
    volatile float result=scaled+40.f;
    return result;
}
// Multiplication of two binary32 values is exact in binary64, followed by
// one explicit binary32 rounding. This is an independent Float-product oracle.
float productWord(float a,float b) {
    volatile double exactProduct=double(a)*double(b);
    volatile float rounded=static_cast<float>(exactProduct);
    return rounded;
}
float expectedPower(float decay,uint64_t frames) {
    float factor=1.f,base=decay;
    for(unsigned bit=0;frames;++bit,frames>>=1) {
        if(frames&1u)factor=productWord(factor,base);
        if(frames>1)base=productWord(base,base);
    }
    return factor;
}
float expectedStep(float seed,float target,float decay) {
    volatile float difference=seed-target;
    const float next=std::fma(decay,difference,target);
    return next==seed?target:next;
}
float serialStep(float seed,float target,float decay,uint64_t frames) {
    while(frames--)seed=expectedStep(seed,target,decay);
    return seed;
}

void targets() {
    std::vector<float> values={0.f,100.f};
    for(float center:{0.f,1.f,12.5f,25.f,33.3333f,50.f,69.913f,75.f,99.f,100.f}) {
        values.push_back(center);
        values.push_back(std::nextafter(center,-std::numeric_limits<float>::infinity()));
        values.push_back(std::nextafter(center,std::numeric_limits<float>::infinity()));
    }
    // A fixed deterministic plain-percent grid, plus adjacent Float words.
    for(unsigned i=0;i<=4096;++i)values.push_back(float(i)*(100.f/4096.f));
    for(float percent:values) {
        volatile float fraction=percent*.01f;
        exact(fatstackControls::fraction(percent),fraction,"fraction must retain a Float multiplication");
        exact(fatstackControls::makeup(percent),stagedMakeup(percent),"makeup must round multiply39, multiply.01, then add1");
        exact(fatstackDynamics::threshold(fatstackControls::fraction(percent)),stagedThreshold(percent),"threshold must round fraction, multiply34, subtract and divide before public pow");
        const float f=std::max(0.f,std::min(float(fraction),1.f));
        exact(fatstackControls::colorFrequency(f),stagedColor(f),"Color frequency must round scaled pow before adding40");
        const float collapsed=1.f+percent*.39f;
        if(bits(collapsed)!=bits(stagedMakeup(percent)))++collapseDifferences;
    }
    require(collapseDifferences>0,"target probes must distinguish collapsed .39 multiplication");
}

void powersAndFma() {
    for(double rate:{8000.,44100.,48000.,96000.,192000.,384000.}) {
        const float d=fatstackHighpass::controlDecay(rate);
        for(uint64_t frames:std::array<uint64_t,14>{0,1,2,3,5,17,33,64,65,127,128,513,1024,4096}) {
            const float p=expectedPower(d,frames);
            exact(fatstackControls::elapsedDecay(d,frames),p,"elapsed helper must preserve binary powering Float product words");
            for(const auto& pair:std::array<std::array<float,2>,5>{{{0.f,17.357f},{1.f,28.913f},{.9f,.97391f},{.8912f,.03291f},{-3.7f,9.1f}}}) {
                const float actual=smoothFloat(pair[0],pair[1],p);
                exact(actual,expectedStep(pair[0],pair[1],p),"elapsed wake must perform one Float difference and FMA");
                if(frames>1&&bits(actual)!=bits(serialStep(pair[0],pair[1],d,frames)))++serialDifferences;
                volatile float diff=pair[0]-pair[1];
                volatile float product=p*diff;
                const float plain=product+pair[1];
                const float unfused=plain==pair[0]?pair[1]:plain;
                if(bits(actual)!=bits(unfused))++unfusedDifferences;
            }
        }
    }
    require(serialDifferences>0,"wake probes must reject serial smoothing as a substitute for elapsed power");
    require(unfusedDifferences>0,"wake probes must distinguish explicit FMA from multiply/add");
    // Near-target stagnation snaps to the exact target, including signed zero.
    const float target=1.f,seed=std::nextafter(target,0.f);
    exact(smoothFloat(seed,target,1.f),target,"stagnated control must snap to target");
    exact(smoothFloat(0.f,-0.f,1.f),-0.f,"stagnation snap must retain target signed zero");
}

void coldAndExpiredWake() {
    for(double rate:{48000.,96000.})for(int quiet:{0,1,17,33,65,4097,int(rate)+17}) {
        Fatstack p;p.prepare(rate,65);
        if(quiet){Audio silence(quiet);silence.process(p);}
        const uint64_t gq=p.idleGates[3].quiet,cq=p.idleGates[4].quiet,lq=p.idleGates[6].quiet;
        require(gq==uint64_t(quiet)&&cq==gq&&lq==gq,"cold quiet must count every silent frame independently");
        p.set(1,69.913f);p.set(2,49.12f);p.set(3,17.357f);
        const float percent=float(p.value(1)),fraction=fatstackControls::fraction(float(p.value(2)));
        const float gt=float(p.value(3)),mt=stagedMakeup(percent),tt=stagedThreshold(percent),kt=.9f+.1f*fraction;
        Audio wake(1);wake.input[0][0]=.37f;wake.input[1][0]=-.23f;wake.process(p);
        require(p.idleGates[3].awake&&p.idleGates[4].awake&&p.idleGates[6].awake,"hot one-frame wake must reach each tested control node");
        const bool expired=gq>=uint64_t(rate);
        const float gf=expectedPower(p.controlDecay,gq+1),cf=expectedPower(p.controlDecay,cq+1),lf=expectedPower(p.controlDecay,lq+1);
        exact(p.inputGainState,expired?gt:expectedStep(0.f,gt,gf),"input Gain first wake must use elapsed decay or expired snap");
        exact(p.makeupDbState,expired?mt:expectedStep(1.f,mt,cf),"makeup first wake must use elapsed decay or expired snap");
        exact(p.thresholdState,expired?tt:expectedStep(fatstackDynamics::threshold(0.f),tt,cf),"threshold first wake must use its own elapsed decay or expired snap");
        exact(p.kneeState,expired?kt:expectedStep(.9f,kt,lf),"knee first wake must use limiter elapsed decay or expired snap");
        p.set(1,12.345f);p.set(2,83.21f);p.set(3,-7.321f);
        const float beforeGain=p.inputGainState,beforeMakeup=p.makeupDbState,beforeThreshold=p.thresholdState,beforeKnee=p.kneeState;
        const float activeGain=float(p.value(3)),activeMakeup=stagedMakeup(float(p.value(1))),activeThreshold=stagedThreshold(float(p.value(1))),activeKnee=.9f+.1f*fatstackControls::fraction(float(p.value(2)));
        wake.process(p);
        exact(p.inputGainState,expectedStep(beforeGain,activeGain,p.controlDecay),"already-active input Gain must take one ordinary FMA");
        exact(p.makeupDbState,expectedStep(beforeMakeup,activeMakeup,p.controlDecay),"already-active makeup must take one ordinary FMA");
        exact(p.thresholdState,expectedStep(beforeThreshold,activeThreshold,p.controlDecay),"already-active threshold must take one ordinary FMA");
        exact(p.kneeState,expectedStep(beforeKnee,activeKnee,p.controlDecay),"already-active knee must take one ordinary FMA");
    }
}

void independentEnvelope() {
    Fatstack p;p.prepare(48000.,1);p.set(1,100.f);
    // Legitimate independent state: makeup can remain active on its amplified
    // output while the envelope's own input/pre-makeup output have gone quiet.
    p.idleGates[4].awake=true;p.makeupDbState=40.f;p.thresholdState=stagedThreshold(100.f);
    p.compressorEnvelopeGate.awake=true;p.compressorEnvelopeGate.quiet=47999;
    Audio a(1);const float x=float(IdleGate::threshold)*.5f;
    a.input[0][0]=x;a.input[1][0]=-x;
    const double expectedEnvelope=fatstackDynamics::envelope(0.,x);
    a.process(p);
    require(!p.compressorEnvelopeGate.awake&&p.compressorEnvelopeGate.quiet==48000,"envelope must expire on its own quiet input and pre-makeup output");
    require(p.envelope==expectedEnvelope,"awake envelope must perform its final frame before sleeping");
    require(p.idleGates[4].awake&&p.idleGates[4].quiet==0,"hot makeup output must keep its separate control node awake");
    require(p.idleGates[5].awake&&p.idleGates[6].awake&&p.idleGates[7].awake,"amplified quiet input must independently wake downstream pre/limiter/post nodes");
    const double frozen=p.envelope;a.process(p);
    require(p.envelope==frozen,"sleeping envelope must freeze while makeup node continues active");
    require(p.idleGates[4].awake&&p.idleGates[4].quiet==0,"envelope sleep must not sleep the hot makeup node");
}

void independentLimiterNodes() {
    for(unsigned mask=0;mask<8;++mask)for(unsigned expiredStage=0;expiredStage<3;++expiredStage) {
        Fatstack p;p.prepare(48000.,1);
        for(unsigned node=0;node<3;++node) {
            p.idleGates[5+node].awake=(mask&(1u<<node))!=0;
            p.idleGates[5+node].quiet=node==expiredStage?47999:7+node*13;
        }
        Audio a(1);const float x=float(IdleGate::threshold)*.25f;
        a.input[0][0]=x;a.input[1][0]=-x;
        float expected=x;
        if(mask&1u)expected=fatstackDynamics::multiply(expected,fatstackMath::decibels(.1f));
        if(mask&2u)expected=fatstackDynamics::softClip(expected,.9f);
        if(mask&4u)expected=fatstackDynamics::multiply(expected,fatstackMath::decibels(-.1f));
        a.process(p);
        exact(a.output[0][0],expected,"pre/limiter/post must apply only their own begin-frame awake result");
        for(unsigned node=0;node<3;++node) {
            const uint64_t expectedQuiet=node==expiredStage?48000:8+node*13;
            require(p.idleGates[5+node].quiet==expectedQuiet,"pre/limiter/post must advance only their own quiet count");
            const bool wasAwake=(mask&(1u<<node))!=0;
            require(p.idleGates[5+node].awake==(wasAwake&&node!=expiredStage),"pre/limiter/post must expire independently at their own one-second boundary");
        }
    }
    // A pre-gain node already awake can lift a sub-threshold input above the
    // activity boundary, waking the limiter and post node independently.
    Fatstack p;p.prepare(48000.,1);p.idleGates[5].awake=true;
    Audio a(1);const float g=fatstackMath::decibels(.1f);
    const float x=float(IdleGate::threshold)/std::sqrt(g);
    require(x<IdleGate::threshold&&productWord(x,g)>IdleGate::threshold,"boundary probe must cross only after pre gain");
    a.input[0][0]=x;a.input[1][0]=-x;a.process(p);
    require(!p.idleGates[4].awake&&p.idleGates[5].awake&&p.idleGates[6].awake&&p.idleGates[7].awake,"pre-gain output must wake downstream nodes without waking compressor input");
}
}

int main(){try{mpc::ScopedDenormalsOff denormals;targets();powersAndFma();coldAndExpiredWake();independentEnvelope();independentLimiterNodes();
std::cout<<"PASS "<<checks<<" control checks; collapsed_target_differences="<<collapseDifferences<<" serial_smoothing_differences="<<serialDifferences<<" unfused_FMA_differences="<<unfusedDifferences<<"\n";return 0;}
catch(const std::exception&e){std::cerr<<"FAIL after "<<checks<<" checks: "<<e.what()<<"\n";return 1;}}
