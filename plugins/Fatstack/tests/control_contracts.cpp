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
int pendingCases=0, lifecycleCases=0, retainedCases=0;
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

void sdkFloatOutputBoundaries() {
    Fatstack p;p.prepare(48000.,1);
    for(unsigned i=0;i<=16383;++i) {
        const float normalized=float(i)*(1.f/16383.f);
        p.setNormalised(0,normalized);
        volatile float width=p.param(0).max-p.param(0).min;
        volatile float product=width*normalized;
        volatile float plain=p.param(0).min+product;
        const float expected=normalized==p.param(0).toNormalised(0.f)?0.f:float(plain);
        exact(float(p.value(0)),expected,"public Output Float mapping must retain multiply then add boundary");
    }
}

void coldAndLongSleepWake() {
    for(double rate:{48000.,96000.})for(int quiet:{0,1,17,33,65,4097,int(rate)+17}) {
        Fatstack p;p.prepare(rate,65);
        if(quiet){Audio silence(quiet);silence.process(p);}
        const uint64_t gq=p.idleGates[3].quiet,cq=p.idleGates[4].quiet,lq=p.idleGates[6].quiet;
        const uint64_t tq=p.compressorEnvelopeGate.quiet;
        require(tq==uint64_t(quiet),"compressor cold quiet clock must count independently");
        require(gq==uint64_t(quiet)&&cq==gq&&lq==gq,"cold quiet must count every silent frame independently");
        p.set(1,69.913f);p.set(2,49.12f);p.set(3,17.357f);
        const float percent=float(p.value(1)),fraction=fatstackControls::fraction(float(p.value(2)));
        const float gt=float(p.value(3)),mt=stagedMakeup(percent),tt=stagedThreshold(percent),kt=.9f+.1f*fraction;
        Audio wake(1);wake.input[0][0]=.37f;wake.input[1][0]=-.23f;wake.process(p);
        require(p.idleGates[3].awake&&p.idleGates[4].awake&&p.idleGates[6].awake,"hot one-frame wake must reach each tested control node");
        require(p.inputSleepFrames==0&&p.thresholdSleepFrames==0&&p.makeupSleepFrames==0&&p.kneeSleepFrames==0,"wake consumes each independent asleep counter");
        const float gf=expectedPower(p.controlDecay,gq+1),cf=expectedPower(p.controlDecay,cq+1),lf=expectedPower(p.controlDecay,lq+1);
        const float tf=expectedPower(p.controlDecay,tq+1);
        exact(p.inputGainState,expectedStep(0.f,gt,gf),"input Gain first wake must use elapsed decay from retained state");
        exact(p.makeupDbState,expectedStep(1.f,mt,cf),"makeup first wake must use elapsed decay from retained state");
        exact(p.thresholdState,expectedStep(fatstackDynamics::threshold(0.f),tt,tf),"threshold first wake must use its own elapsed decay from retained state");
        exact(p.kneeState,expectedStep(.9f,kt,lf),"knee first wake must use limiter elapsed decay from retained state");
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


// Color is zero in these one-frame probes. Read only the actual upstream HP
// result, then independently reconstruct the public Float Gain node's output.
float compressorInputLevel(const Fatstack& p) {
    float level=0;
    for(int ch=0;ch<2;++ch) {
        float sample=static_cast<float>(p.filters[ch][1].y1);
        if(p.idleGates[3].awake)
            sample=productWord(sample,fatstackMath::decibels(p.inputGainState));
        level=std::max(level,std::abs(sample));
    }
    return level;
}

void splitCompressorAndPendingReset() {
    // Makeup's amplified output can stay hot after the compressor has slept.
    // Its threshold clock must use compressor quiet debt, never makeup debt.
    for(uint64_t compressorQuiet:{7u,47999u,48017u})for(bool makeupAwake:{false,true}) {
        Fatstack p;p.prepare(48000.,1);p.set(1,69.913f);
        p.compressorEnvelopeGate={false,compressorQuiet};p.thresholdSleepFrames=compressorQuiet;
        p.idleGates[4]={makeupAwake,113};p.makeupSleepFrames=makeupAwake?0:113;
        p.makeupDbState=8.f;p.envelope=.7;
        Audio a(1);a.input[0][0]=.37f;a.input[1][0]=-.23f;
        const float tt=stagedThreshold(float(p.value(1))),mt=stagedMakeup(float(p.value(1)));
        a.process(p);
        const float expectedThreshold=expectedStep(stagedThreshold(0.f),tt,expectedPower(p.controlDecay,compressorQuiet+1));
        exact(p.thresholdState,expectedThreshold,"threshold wake must use compressor debt independently of makeup activity");
        const float expectedMakeup=makeupAwake?expectedStep(8.f,mt,p.controlDecay):
            expectedStep(8.f,mt,expectedPower(p.controlDecay,114));
        exact(p.makeupDbState,expectedMakeup,"makeup wake must use its own debt independently of compressor activity");
        require(!p.compressorResetPending,"dirty sleeping compressor must consume reset on actual wake");
        require(p.envelope==fatstackDynamics::envelope(0.,compressorInputLevel(p)),"dirty wake must clear old envelope before its first detector update");
        ++pendingCases;
    }
    // Makeup must inspect the compressor OUTPUT. A hot compressor input can
    // be reduced below the activity boundary and must not wake its successor.
    {
        Fatstack p;p.prepare(48000.,1);p.set(1,100.f);
        p.thresholdState=stagedThreshold(float(p.value(1)));p.envelope=1.;
        p.compressorEnvelopeGate={true,17};p.idleGates[4]={false,113};
        Audio a(1);const float x=float(IdleGate::threshold)*2.f;
        a.input[0][0]=x;a.input[1][0]=-x;a.process(p);
        const float level=compressorInputLevel(p);
        const float compressed=productWord(level,fatstackDynamics::reduction(float(p.envelope),p.thresholdState));
        require(level>IdleGate::threshold&&compressed<IdleGate::threshold,"split-stage probe must straddle compressor input/output activity threshold");
        require(p.compressorEnvelopeGate.awake&&!p.idleGates[4].awake&&p.idleGates[4].quiet==114,"makeup must wake from compressed output, never compressor input");
        ++pendingCases;
    }
    // A live threshold change does not clear an active envelope. The frame
    // that reaches the one-second sleep boundary is still an active frame.
    for(uint64_t quiet:{0u,47998u,47999u}) {
        Fatstack p;p.prepare(48000.,1);p.set(1,100.f);
        p.compressorEnvelopeGate={true,quiet};p.envelope=.7;
        const float before=p.thresholdState,target=stagedThreshold(float(p.value(1)));
        Audio silence(1);silence.process(p);
        exact(p.thresholdState,expectedStep(before,target,p.controlDecay),"active dirty threshold must take the ordinary smoothing step");
        require(p.envelope==fatstackDynamics::envelope(.7,tiny),"active dirty threshold must retain detector memory through the final awake frame");
        require(!p.compressorResetPending,"active dirty threshold cannot request an asleep reset");
        require(p.compressorEnvelopeGate.awake==(quiet<47999),"compressor must sleep only after completing the boundary frame");
        ++pendingCases;
    }
    // Dirty sleeping state schedules a reset even with no hot input; control
    // state freezes, while detector memory and pending intent are held.
    for(uint64_t quiet:{17u,47999u,48000u,48017u}) {
        Fatstack p;p.prepare(48000.,1);p.set(1,100.f);
        p.compressorEnvelopeGate={false,quiet};p.thresholdSleepFrames=quiet;p.envelope=.7;
        const float before=p.thresholdState,target=stagedThreshold(float(p.value(1)));
        Audio silence(1);silence.process(p);
        require(p.compressorResetPending,"sleeping dirty threshold must retain reset intent without audio");
        require(p.envelope==.7,"pending asleep reset cannot clear detector before wake");
        exact(p.thresholdState,before,"sleeping threshold retains its actual control state");
        require(!p.compressorEnvelopeGate.awake&&p.compressorEnvelopeGate.quiet==quiet+1,"sleeping dirty compressor keeps its quiet clock");
        Audio wake(1);wake.input[0][0]=.37f;wake.input[1][0]=-.23f;wake.process(p);
        require(!p.compressorResetPending,"pending reset must clear after consumption");
        require(p.envelope==fatstackDynamics::envelope(0.,compressorInputLevel(p)),"deferred reset must apply on wake before envelope recurrence");
        ++pendingCases;
    }
    // Dirty is captured before Float stagnation snaps current to target. A
    // post-snap dirty comparison would lose this reset, even on a silent call.
    {
        Fatstack p;p.prepare(48000.,1);p.envelope=.7;
        const float target=stagedThreshold(0.f);
        p.thresholdState=std::nextafter(target,0.f);
        require(bits(p.thresholdState)!=bits(target),"pre-snap dirty probe must begin unequal");
        exact(expectedStep(p.thresholdState,target,p.controlDecay),target,"adjacent-word probe must stagnate and snap at the real 48kHz decay");
        Audio silence(1);silence.process(p);
        exact(p.thresholdState,target,"real-decay stagnation must snap current threshold to exact target");
        require(p.compressorResetPending&&p.envelope==.7,"current!=target must request reset before smoothing can erase dirty evidence");
        Audio wake(1);wake.input[0][0]=.37f;wake.input[1][0]=-.23f;wake.process(p);
        require(!p.compressorResetPending&&p.envelope==fatstackDynamics::envelope(0.,compressorInputLevel(p)),"pending reset survives equality on a later wake");
        ++pendingCases;
    }
    // Repeating an unchanged target on an asleep node must preserve envelope
    // history. This distinguishes target identity from an unconditional wake.
    for(uint64_t quiet:{17u,47999u,48000u,48017u}) {
        Fatstack p;p.prepare(48000.,1);p.set(1,69.913f);
        p.thresholdState=stagedThreshold(float(p.value(1)));
        p.compressorEnvelopeGate={false,quiet};p.thresholdSleepFrames=quiet;p.envelope=.7;
        p.setNormalised(1,p.getNormalised(1));
        Audio wake(1);wake.input[0][0]=.37f;wake.input[1][0]=-.23f;wake.process(p);
        require(!p.compressorResetPending,"unchanged target wake cannot schedule a detector reset");
        const float level=compressorInputLevel(p);
        require(fatstackDynamics::envelope(.7,level)!=fatstackDynamics::envelope(0.,level),"unchanged-target probe must distinguish preserved and cleared memory");
        require(p.envelope==fatstackDynamics::envelope(.7,level),"unchanged-target wake must preserve detector memory regardless of expiry");
        ++pendingCases;
    }
}

VstIntPtr ownedHost(AEffect*,VstInt32 opcode,VstInt32,VstIntPtr,void*,float) {
    return opcode==audioMasterVersion?2400:0;
}
struct PublicEffect {
    AEffect* effect;
    PublicEffect():effect(mpc::detail::createEffect(new Fatstack(),ownedHost)) {
        require(effect!=nullptr,"owned public effect allocation");
        effect->dispatcher=&fatstackCoreLifecycleDispatcher<Fatstack>;
        call(effOpen);call(effSetSampleRate,0,48000.f);call(effSetBlockSize,65);call(effMainsChanged,1);
    }
    ~PublicEffect(){if(effect)call(effClose);}
    VstIntPtr call(VstInt32 opcode,VstIntPtr value=0,float option=0,void* data=nullptr,VstInt32 index=0) {
        return effect->dispatcher(effect,opcode,index,value,data,option);
    }
    Fatstack& processor(){return *static_cast<Fatstack*>(mpc::detail::self(effect));}
    void process(Audio& a) {
        std::array<float*,2> inputs={a.input[0].data(),a.input[1].data()};
        effect->processReplacing(effect,inputs.data(),a.outputs.data(),a.context.numFrames);
    }
};
void sameHistories(const Fatstack& a,const Fatstack& b,const std::string& label) {
    for(int ch=0;ch<2;++ch)for(int stage=0;stage<3;++stage) {
        const auto& x=a.filters[ch][stage];const auto& y=b.filters[ch][stage];
        require(x.x1==y.x1&&x.x2==y.x2&&x.y1==y.y1&&x.y2==y.y2,label+" filter histories");
        require(x.c.b0==y.c.b0&&x.c.b1==y.c.b1&&x.c.b2==y.c.b2&&x.c.a1==y.c.a1&&x.c.a2==y.c.a2,label+" filter coefficients");
    }
}
void sameControllers(const Fatstack& a,const Fatstack& b,const std::string& label) {
    exact(a.inputGainState,b.inputGainState,label+" Input Gain");
    exact(a.makeupDbState,b.makeupDbState,label+" makeup");
    exact(a.thresholdState,b.thresholdState,label+" threshold");
    exact(a.kneeState,b.kneeState,label+" knee");
    exact(a.colorFrequencyState,b.colorFrequencyState,label+" Color frequency");
    exact(a.colorGainState,b.colorGainState,label+" Color gain");
    require(a.envelope==b.envelope&&a.outputGain==b.outputGain,label+" envelope/output");
    require(a.compressorResetPending==b.compressorResetPending,label+" pending compressor reset");
    require(a.compressorEnvelopeGate.awake==b.compressorEnvelopeGate.awake&&a.compressorEnvelopeGate.quiet==b.compressorEnvelopeGate.quiet,label+" compressor gate");
    for(unsigned j=0;j<8;++j)require(a.idleGates[j].awake==b.idleGates[j].awake&&a.idleGates[j].quiet==b.idleGates[j].quiet,label+" independent gate");
    exact(a.callbackFloor,b.callbackFloor,label+" callback phase");
    for(unsigned j=0;j<2;++j)exact(a.hpBias[j],b.hpBias[j],label+" HP phase");
    require(a.frameCount==b.frameCount&&a.colorSleepFrames==b.colorSleepFrames&&a.colorActive==b.colorActive,label+" elapsed clocks");
    require(a.inputSleepFrames==b.inputSleepFrames&&a.thresholdSleepFrames==b.thresholdSleepFrames&&a.makeupSleepFrames==b.makeupSleepFrames&&a.kneeSleepFrames==b.kneeSleepFrames,label+" independent asleep clocks");
    for(int j=0;j<4;++j)exact(a.getNormalised(j),b.getNormalised(j),label+" public parameters");
}
void seedLifecycle(PublicEffect& e) {
    auto& p=e.processor();p.set(0,-5.123f);p.set(1,69.913f);p.set(2,49.12f);p.set(3,17.357f);
    Audio a(65);for(int n=0;n<65;++n){a.input[0][n]=.13f+float(n)*.001f;a.input[1][n]=-.21f+float(n)*.0007f;}e.process(a);
    p.set(1,12.345f);p.set(2,83.21f);p.set(3,-7.321f);
    Audio moving(7);for(int n=0;n<7;++n){moving.input[0][n]=.23f;moving.input[1][n]=-.17f;}e.process(moving);
}
void publicLifecycle() {
    // Mains resume and buffer renegotiation must preserve the whole graph,
    // including active coefficient clocks, through the real public ABI glue.
    for(bool asleep:{false,true})for(int mode:{0,1,2}) {
        PublicEffect changed,control;seedLifecycle(changed);seedLifecycle(control);
        if(asleep)for(auto* e:{&changed,&control}) {
            auto& p=e->processor();p.compressorEnvelopeGate={false,48017};p.compressorResetPending=true;
            for(unsigned j=0;j<8;++j)p.idleGates[j]={false,48017+j};
        }
        auto& a=changed.processor();auto& b=control.processor();
        if(mode!=1){changed.call(effMainsChanged,0);changed.call(effMainsChanged,1);}
        if(mode!=0)changed.call(effSetBlockSize,257);
        sameControllers(a,b,"mains/block immediate continuity");sameHistories(a,b,"mains/block immediate continuity");
        require(a.colorStorage.ramp.current()==b.colorStorage.ramp.current()&&a.colorStorage.ramp.delta()==b.colorStorage.ramp.delta()&&a.colorStorage.ramp.remaining()==b.colorStorage.ramp.remaining(),"mains/block must preserve Color ramp and countdown");
        Audio x(65),y(65);for(int n=0;n<65;++n){x.input[0][n]=y.input[0][n]=.19f;x.input[1][n]=y.input[1][n]=-.11f;}changed.process(x);control.process(y);
        for(int ch=0;ch<2;++ch)for(int n=0;n<65;++n)exact(x.output[ch][n],y.output[ch][n],"mains/block next complete callback must equal uninterrupted graph");
        sameControllers(a,b,"mains/block next callback continuity");sameHistories(a,b,"mains/block next callback continuity");
        ++lifecycleCases;
    }
    // Rate setters have a narrower contract: reset only filter histories and
    // coefficient clocks; retain controllers, envelope, idle debt and phases.
    for(bool asleep:{false,true})for(float rate:{48000.f,44100.f}) {
        PublicEffect changed,control;seedLifecycle(changed);seedLifecycle(control);
        auto& a=changed.processor();auto& b=control.processor();
        if(asleep)for(auto* p:{&a,&b}){p->compressorEnvelopeGate={false,48017};p->compressorResetPending=true;for(unsigned j=0;j<8;++j)p->idleGates[j]={false,48017+j};}
        const auto oldRequested=a.colorStorage.requested;
        const float oldColorBias=a.colorStorage.ramp.bias();
        const auto expectedColor=rate==48000.f?oldRequested:fatstackColor::peaking(rate,a.colorFrequencyState,a.colorGainState,.71f);
        changed.call(effSetSampleRate,0,rate);
        sameControllers(a,b,"rate immediate continuity");
        require(a.sampleRate==double(rate)&&a.hpDesignRate==48000.,"rate notification must update processing rate and retain initial HP design rate");
        exact(a.controlDecay,fatstackHighpass::controlDecay(rate),"rate notification updates control decay");
        require(a.colorStorage.requested==expectedColor&&a.colorStorage.ramp.current()==expectedColor,"same rate reuses last requested Color coefficients; changed rate uses CURRENT controls");
        require(a.colorStorage.ramp.remaining()==0&&a.colorStorage.ramp.stopped()&&a.colorFrames==0,"rate notification cancels Color coefficient countdown");
        exact(a.colorStorage.ramp.bias(),oldColorBias,"rate notification retains Color bias sign");
        for(int ch=0;ch<2;++ch)for(int stage=0;stage<3;++stage){const auto& f=a.filters[ch][stage];require(f.x1==0&&f.x2==0&&f.y1==0&&f.y2==0,"rate setter clears only filter histories");}
        for(int stage=0;stage<2;++stage){require(a.highpassStages[stage].coefficients==fatstackHighpass::target(48000.,stage?30.f:20.f),"rate setter restores initial-design-rate HP targets");require(a.highpassStages[stage].remaining==0&&a.hpBiasRemaining[stage]==0,"rate setter cancels HP countdowns");}
        // Compare a real callback against the same independently notified
        // graph without an SDK reprepare request. Zero-frame public callbacks
        // intentionally never enter SDK processing and cannot prove this.
        b.publicRateNotify(rate);
        require(a.sdkPrepareHandled,"public rate setter must mark deferred SDK prepare as handled");
        Audio x(1),y(1);x.input[0][0]=y.input[0][0]=.19f;x.input[1][0]=y.input[1][0]=-.11f;
        changed.process(x);control.process(y);
        require(!a.sdkPrepareHandled,"next real callback consumes the one-shot SDK prepare deferral");
        for(int ch=0;ch<2;++ch)exact(x.output[ch][0],y.output[ch][0],"public rate/deferred SDK callback must equal narrow direct rate notification");
        sameControllers(a,b,"rate deferred SDK prepare continuity");sameHistories(a,b,"rate deferred SDK prepare continuity");
        ++lifecycleCases;
    }
    // Explicit project/chunk load remains a full reset, unlike host resume.
    {
        PublicEffect e;seedLifecycle(e);auto& p=e.processor();
        void* chunk=nullptr;const auto bytes=e.call(effGetChunk,0,0,&chunk);
        require(bytes>0&&chunk,"public chunk snapshot");
        const auto* begin=static_cast<const uint8_t*>(chunk);std::vector<uint8_t> saved(begin,begin+bytes);
        const std::array<float,4> params={p.getNormalised(0),p.getNormalised(1),p.getNormalised(2),p.getNormalised(3)};
        p.compressorResetPending=true;p.envelope=.7;p.set(1,100.f);
        const float phase=p.callbackFloor;const std::array<float,2> bias={p.hpBias[0],p.hpBias[1]};
        require(e.call(effSetChunk,bytes,0,saved.data())!=0,"valid public chunk restores project state");
        Audio silence(1);e.process(silence);
        require(p.envelope==0&&p.frameCount==1,"project reset clears detector and restarts frame clock before next real frame");
        for(const auto& gate:p.idleGates)require(!gate.awake&&gate.quiet==1,"project reset clears stage activity clocks before first silent frame");
        require(!p.compressorEnvelopeGate.awake&&p.compressorEnvelopeGate.quiet==1,"project reset clears independent compressor clock before first silent frame");
        require(p.compressorResetPending,"restored dirty target requests a fresh pending reset after project reset");
        exact(p.thresholdState,stagedThreshold(0.f),"project reset retains sleeping threshold seed");
        exact(p.makeupDbState,1.f,"project reset retains sleeping makeup seed");
        exact(p.inputGainState,0.f,"project reset retains sleeping Gain seed");
        exact(p.kneeState,.9f,"project reset retains sleeping limiter seed");
        require(p.inputSleepFrames==1&&p.thresholdSleepFrames==1&&p.makeupSleepFrames==1&&p.kneeSleepFrames==1,"project reset restarts independent asleep clocks");
        exact(p.colorFrequencyState,40.f,"project reset restores sleeping Color frequency seed");exact(p.colorGainState,0.f,"project reset restores sleeping Color gain seed");
        require(!p.colorActive&&p.colorFrames==0&&p.colorSleepFrames==1,"project reset clears Color activity and elapsed clocks");
        require(p.colorStorage.requested==fatstackColor::Coefficients{1,0,0,0,0}&&p.colorStorage.ramp.current()==p.colorStorage.requested,"project reset restores identity Color coefficients");
        for(int ch=0;ch<2;++ch)for(int stage=0;stage<3;++stage){const auto& f=p.filters[ch][stage];require(f.x1==0&&f.x2==0&&f.y1==0&&f.y2==0,"project reset clears every filter history before silent frame");}
        exact(p.callbackFloor,-phase,"first project-reset callback advances retained callback phase");
        for(int stage=0;stage<2;++stage){exact(p.hpBias[stage],bias[stage],"project reset retains HP bias signs");require(p.hpBiasRemaining[stage]==0,"project reset clears HP phase countdown");}
        for(int j=0;j<4;++j)exact(p.getNormalised(j),params[j],"project reset retains restored normalized parameters");
        ++lifecycleCases;
    }
}

// Gate quiet includes the final awake chunk and can overshoot one second.
// Elapsed smoothing instead counts only frames actually skipped while asleep.
void retainedStateAndElapsedSleep() {
    for(float rate:{48000.f,96000.f})for(unsigned skip:{0u,1u,17u,65u}) {
        Fatstack p;p.prepare(48000.,65);
        p.set(1,69.913f);p.set(2,49.12f);p.set(3,17.357f);
        p.inputGainState=-7.321f;p.thresholdState=.43f;p.makeupDbState=8.f;p.kneeState=.93f;
        for(unsigned j:{3u,4u,6u})p.idleGates[j]={true,47983};
        p.compressorEnvelopeGate={true,47983};
        // A 33-frame silent chunk ends with quiet=48016 while its controls
        // still perform all 33 awake steps. No sleep time accrued yet.
        Audio finalAwake(33);finalAwake.process(p);
        const float gain=p.inputGainState,threshold=p.thresholdState,makeup=p.makeupDbState,knee=p.kneeState;
        require(!p.idleGates[3].awake&&!p.idleGates[4].awake&&!p.idleGates[6].awake&&!p.compressorEnvelopeGate.awake,"overshoot probe must sleep all four controls after final awake chunk");
        require(p.idleGates[3].quiet==48016&&p.compressorEnvelopeGate.quiet==48016,"gate quiet retains final-chunk overshoot");
        require(p.inputSleepFrames==0&&p.thresholdSleepFrames==0&&p.makeupSleepFrames==0&&p.kneeSleepFrames==0,"final awake chunk cannot accrue asleep elapsed time");
        if(skip){Audio silence(skip);silence.process(p);}
        exact(p.inputGainState,gain,"sleep retains nondefault Input Gain state");
        exact(p.thresholdState,threshold,"sleep retains nondefault threshold state");
        exact(p.makeupDbState,makeup,"sleep retains nondefault makeup state");
        exact(p.kneeState,knee,"sleep retains nondefault knee state");
        require(p.inputSleepFrames==skip&&p.thresholdSleepFrames==skip&&p.makeupSleepFrames==skip&&p.kneeSleepFrames==skip,"asleep elapsed clocks exclude quiet awake overshoot");
        p.publicRateNotify(rate);
        exact(p.inputGainState,gain,"changed rate retains sleeping Gain state");
        exact(p.thresholdState,threshold,"changed rate retains sleeping threshold state");
        exact(p.makeupDbState,makeup,"changed rate retains sleeping makeup state");
        exact(p.kneeState,knee,"changed rate retains sleeping knee state");
        require(p.inputSleepFrames==skip&&p.thresholdSleepFrames==skip&&p.makeupSleepFrames==skip&&p.kneeSleepFrames==skip,"changed rate retains asleep elapsed frame counts");
        Audio wake(1);wake.input[0][0]=.37f;wake.input[1][0]=-.23f;wake.process(p);
        const float decay=expectedPower(fatstackHighpass::controlDecay(rate),uint64_t(skip)+1);
        exact(p.inputGainState,expectedStep(gain,float(p.value(3)),decay),"retained Gain wake uses asleep time and new rate");
        exact(p.thresholdState,expectedStep(threshold,stagedThreshold(float(p.value(1))),decay),"retained threshold wake uses asleep time and new rate");
        exact(p.makeupDbState,expectedStep(makeup,stagedMakeup(float(p.value(1))),decay),"retained makeup wake uses asleep time and new rate");
        exact(p.kneeState,expectedStep(knee,.9f+.1f*fatstackControls::fraction(float(p.value(2))),decay),"retained knee wake uses asleep time and new rate");
        ++retainedCases;
    }
    // Dirty Color must invalidate its retained active history before the
    // begin() hot scan can turn the asleep gate back on.
    {
        Fatstack p;p.prepare(48000.,1);p.set(2,60.f);
        Audio first(65);for(int ch=0;ch<2;++ch)for(float& x:first.input[ch])x=ch?-.17f:.23f;first.process(p);
        require(p.colorActive,"Color prebegin probe starts with active history");
        p.idleGates[2]={false,48017};p.colorSleepFrames=13;
        p.set(2,21.f);
        // Use the same retained graph; only reset intent differs.
        const float beforeFrequency=p.colorFrequencyState,beforeGain=p.colorGainState;
        Audio wake(1);wake.input[0][0]=.29f;wake.input[1][0]=-.19f;wake.process(p);
        require(p.colorFrames==1,"dirty sleeping Color resets activity before hot begin scan");
        exact(p.colorFrequencyState,expectedStep(beforeFrequency,stagedColor(fatstackControls::fraction(float(p.value(2)))),expectedPower(p.controlDecay,14)),"Color wake retains actual frequency and elapsed frames");
        exact(p.colorGainState,expectedStep(beforeGain,8.f*fatstackMath::pow(fatstackControls::fraction(float(p.value(2))),1.f),expectedPower(p.controlDecay,14)),"Color wake retains actual gain and elapsed frames");
        ++retainedCases;
    }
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

int main(){try{mpc::ScopedDenormalsOff denormals;targets();powersAndFma();sdkFloatOutputBoundaries();coldAndLongSleepWake();independentEnvelope();splitCompressorAndPendingReset();independentLimiterNodes();publicLifecycle();retainedStateAndElapsedSleep();
std::cout<<"PASS "<<checks<<" control checks; collapsed_target_differences="<<collapseDifferences<<" serial_smoothing_differences="<<serialDifferences<<" unfused_FMA_differences="<<unfusedDifferences<<" pending_cases="<<pendingCases<<" lifecycle_cases="<<lifecycleCases<<" retained_cases="<<retainedCases<<"\n";return 0;}
catch(const std::exception&e){std::cerr<<"FAIL after "<<checks<<" checks: "<<e.what()<<"\n";return 1;}}
