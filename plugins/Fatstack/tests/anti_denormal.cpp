// Owned regression tests for callback and per-filter numerical forcing.
// Expected values use public Float arithmetic and phase/lifecycle invariants.
#include "mpc_plugin.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#ifndef FATSTACK_SOURCE
#define FATSTACK_SOURCE "../src/Fatstack.cpp"
#endif
// Read-only state checks avoid inferring filter clocks from downstream dynamics.
// All library headers above have already been parsed with their real access.
#define private public
#include FATSTACK_SOURCE
#undef private

namespace {
int checks=0;
constexpr float tiny=1.e-18f;
void require(bool pass,const std::string& message) {
    ++checks;
    if(!pass)throw std::runtime_error(message);
}
uint32_t bits(float x){uint32_t v;std::memcpy(&v,&x,sizeof v);return v;}
void exact(float actual,float expected,const std::string& label) {
    require(bits(actual)==bits(expected),label);
}

struct Audio {
    std::array<std::vector<float>,2> input,output;
    std::array<const float*,2> inputs{};
    std::array<float*,2> outputs{};
    mpc::ProcessContext context{};
    explicit Audio(int count,int channels=2) {
        for(int ch=0;ch<2;++ch){input[ch].resize(std::max(count,1));output[ch].resize(std::max(count,1),-7.f);inputs[ch]=input[ch].data();outputs[ch]=output[ch].data();}
        context.inputs=inputs.data();context.outputs=outputs.data();context.numInputs=context.numOutputs=channels;
        context.numFrames=count;context.sampleRate=96000;
    }
    void process(Fatstack& p){p.process(context);}
};

void callbackPhase() {
    for(int channels:{1,2})for(int count:{1,63,64,65,129,193}) {
        Fatstack p;p.prepare(96000,count);
        Audio a(count,channels);
        a.process(p);
        for(int ch=0;ch<channels;++ch)for(int n=0;n<count;++n) {
            exact(a.output[ch][n],-tiny,"first callback must use one negative Float floor across all internal chunks");
            exact(a.input[ch][n],0.f,"out-of-place input buffer must remain unchanged");
        }
        // Empty/invalid calls must return before advancing any callback phase.
        auto empty=a.context;empty.inputs=nullptr;empty.outputs=nullptr;empty.numFrames=0;p.process(empty);
        empty.numFrames=-1;p.process(empty);
        empty.numFrames=1;empty.numInputs=0;p.process(empty);
        empty.numInputs=2;empty.numOutputs=0;p.process(empty);
        a.process(p);
        for(int ch=0;ch<channels;++ch)for(int n=0;n<count;++n)
            exact(a.output[ch][n],tiny,"second nonempty callback must use the positive floor; zero-frame calls cannot flip it");
        // In-place processing must retain the same once-per-callback rule.
        for(int ch=0;ch<channels;++ch)a.outputs[ch]=a.input[ch].data();
        a.process(p);
        for(int ch=0;ch<channels;++ch)for(int n=0;n<count;++n)
            exact(a.input[ch][n],-tiny,"in-place callback must apply exactly one shared phase");
    }
}

void currentInputOnly() {
    Biquad f;f.c={.75,0,0,0,0};
    const float input=std::ldexp(1.f,-60);
    volatile float forced=input+tiny;
    const float expected=.75f*forced;
    exact(static_cast<float>(f.processColorFloat(input,tiny)),expected,"filter current input must receive its Float local offset");
    exact(static_cast<float>(f.x1),input,"filter history must retain the input before its local offset");
    f.c={0,1,0,0,0};
    exact(static_cast<float>(f.processColorFloat(0.f,-tiny)),input,"next frame's x1 tap must use the clean preceding input");
    exact(static_cast<float>(f.x2),input,"second input history must remain clean");
}

#ifndef FATSTACK_BASELINE
void appliedLocalOffset() {
    Fatstack p;p.prepare(48000,1);
    // Keep the real integrated HP stages awake with cleared histories. This
    // isolates the local forcing from much larger recurrence terms without
    // replacing either filter's coefficients or processing implementation.
    p.idleGates[0].awake=p.idleGates[1].awake=true;
    Audio a(1);a.process(p);
    volatile float firstInput=-tiny+-tiny;
    const float first=static_cast<float>(p.filters[0][0].c.b0)*firstInput;
    volatile float secondInput=first-tiny;
    const float second=static_cast<float>(p.filters[0][1].c.b0)*secondInput;
    for(int ch=0;ch<2;++ch) {
        exact(static_cast<float>(p.filters[ch][0].x1),-tiny,"integrated first HP stores only outer callback forcing");
        exact(static_cast<float>(p.filters[ch][0].y1),first,"first HP must apply local forcing before its current-input multiplication");
        exact(static_cast<float>(p.filters[ch][1].x1),first,"second HP stores upstream output before its own local forcing");
        exact(static_cast<float>(p.filters[ch][1].y1),second,"second HP must apply its own shared stereo local forcing");
    }
}

void initialAndStereoClock() {
    for(double rate:{44100.,48000.,96000.})for(int channels:{1,2}) {
        Fatstack p;p.prepare(rate,65);
        Audio silent(65,channels);silent.process(p);
        for(int stage=0;stage<2;++stage){exact(p.hpBias[stage],tiny,"silent filter must retain initial local offset sign");require(p.hpBiasRemaining[stage]==0,"silent filter clock must not begin");}
        Audio first(1,channels);first.input[0][0]=.25f;first.input[1][0]=-.125f;first.process(p);
        for(int stage=0;stage<2;++stage){exact(p.hpBias[stage],-tiny,"first awake frame flips local offset");require(p.hpBiasRemaining[stage]==31,"one stereo frame consumes one clock tick, not one tick per channel");}
        Audio rest(31,channels);rest.process(p);
        for(int stage=0;stage<2;++stage){exact(p.hpBias[stage],-tiny,"first32 frames use one local offset sign");require(p.hpBiasRemaining[stage]==0,"32 awake frames exhaust exactly one period");}
        Audio next(1,channels);next.process(p);
        for(int stage=0;stage<2;++stage){exact(p.hpBias[stage],tiny,"33rd awake frame begins opposite local phase");require(p.hpBiasRemaining[stage]==31,"next local period begins with31 frames remaining");}
        // HP20 receives the outer floor; its own local offset must not enter x1.
        exact(static_cast<float>(p.filters[0][0].x1),p.callbackFloor,"integrated HP input history must exclude filter-local offset");
        if(channels==2)exact(static_cast<float>(p.filters[1][0].x1),p.callbackFloor,"both channels retain the same clean callback floor");
    }
}

void chunkBoundaries() {
    for(int count:{31,32,33,63,64,65,127,128,129}) {
        Fatstack p;p.prepare(96000,count);Audio a(count);a.input[0][0]=.25f;a.input[1][0]=-.125f;a.process(p);
        const unsigned periods=unsigned((count+31)/32);
        const float expected=periods%2?-tiny:tiny;
        const unsigned remaining=unsigned((32-count%32)%32);
        for(int stage=0;stage<2;++stage){exact(p.hpBias[stage],expected,"local offset phase must span internal64-frame boundaries");require(p.hpBiasRemaining[stage]==remaining,"local32-frame countdown must span internal chunks");}
        exact(p.callbackFloor,-tiny,"internal chunks cannot advance outer callback phase");
    }
}

void sleepAndWake() {
    Fatstack p;p.prepare(96000,65);Audio first(33);first.input[0][0]=.25f;first.input[1][0]=-.125f;first.process(p);
    Audio tail(192017);tail.process(p);
    std::array<unsigned,2> remaining{};std::array<float,2> bias{};
    std::array<std::array<Biquad,2>,2> histories{};
    for(int stage=0;stage<2;++stage){require(!p.idleGates[stage].awake,"one second below threshold must let HP sleep");remaining[stage]=p.hpBiasRemaining[stage];bias[stage]=p.hpBias[stage];for(int ch=0;ch<2;++ch)histories[ch][stage]=p.filters[ch][stage];}
    Audio sleep1(65),sleep2(113);sleep1.process(p);sleep2.process(p);
    for(int stage=0;stage<2;++stage){require(p.hpBiasRemaining[stage]==remaining[stage],"sleep must pause local countdown");exact(p.hpBias[stage],bias[stage],"sleep must preserve local sign");for(int ch=0;ch<2;++ch){const auto&a=p.filters[ch][stage];const auto&b=histories[ch][stage];require(a.x1==b.x1&&a.x2==b.x2&&a.y1==b.y1&&a.y2==b.y2,"sleep must preserve HP histories");}}
    // Exactly64 awake samples comprise two full local periods regardless of
    // the retained phase; wake must not reseed either filter clock.
    Audio wake(64);wake.input[0][0]=-.3f;wake.input[1][0]=.4f;wake.process(p);
    for(int stage=0;stage<2;++stage){require(p.idleGates[stage].awake,"new signal must wake HP");require(p.hpBiasRemaining[stage]==remaining[stage],"wake must resume retained local countdown");exact(p.hpBias[stage],bias[stage],"64 awake samples preserve retained phase after two complete periods");}
    Audio extra(1);extra.process(p);
    for(int stage=0;stage<2;++stage){require(p.hpBiasRemaining[stage]==(remaining[stage]?remaining[stage]-1:31),"post-wake clock must continue one sample at a time");exact(p.hpBias[stage],remaining[stage]?bias[stage]:-bias[stage],"post-wake sign must flip only at retained boundary");}
}

void resetAndRateChange() {
    Fatstack p;p.prepare(96000,65);Audio active(1);active.input[0][0]=.25f;active.input[1][0]=-.125f;active.process(p);
    const float outer=p.callbackFloor;const std::array<float,2> local={p.hpBias[0],p.hpBias[1]};
    p.reset();
    exact(p.callbackFloor,outer,"reset must preserve callback floor sign");
    for(int stage=0;stage<2;++stage){exact(p.hpBias[stage],local[stage],"reset must preserve local offset signs");require(p.hpBiasRemaining[stage]==0,"reset must clear local countdown");for(int ch=0;ch<2;++ch){const auto&f=p.filters[ch][stage];require(f.x1==0&&f.x2==0&&f.y1==0&&f.y2==0,"reset must clear HP histories");}}
    Audio asleep(5);asleep.process(p);
    for(int stage=0;stage<2;++stage){exact(p.hpBias[stage],local[stage],"reset then silence must not consume local phase");require(p.hpBiasRemaining[stage]==0,"reset then silence must retain stopped clock");}
    Audio wake(1);wake.input[0][0]=.25f;wake.input[1][0]=-.125f;wake.process(p);
    for(int stage=0;stage<2;++stage){exact(p.hpBias[stage],-local[stage],"first awake frame after reset must flip retained local sign");require(p.hpBiasRemaining[stage]==31,"first awake frame after reset starts a fresh32-frame period");}
    const float beforeRate=p.callbackFloor;const std::array<float,2> beforeLocal={p.hpBias[0],p.hpBias[1]};
    p.prepare(48000,65);
    exact(p.callbackFloor,beforeRate,"rate change must preserve callback floor phase");
    for(int stage=0;stage<2;++stage){exact(p.hpBias[stage],beforeLocal[stage],"rate change must preserve local sign");require(p.hpBiasRemaining[stage]==0,"rate change must clear local countdown");}
    wake.process(p);
    for(int stage=0;stage<2;++stage)exact(p.hpBias[stage],-beforeLocal[stage],"first awake frame at new rate flips retained local sign");
}
#endif
}

int main(){try{mpc::ScopedDenormalsOff denormals;callbackPhase();currentInputOnly();
#ifndef FATSTACK_BASELINE
appliedLocalOffset();initialAndStereoClock();chunkBoundaries();sleepAndWake();resetAndRateChange();
#endif
std::cout<<"PASS "<<checks<<" callback/filter forcing checks: Float addition, original callbacks, empty calls, mono/stereo, clean histories,32-frame phase, sleep/wake, reset/rate change\n";return 0;}catch(const std::exception&e){std::cerr<<"FAIL after "<<checks<<" checks: "<<e.what()<<"\n";return 1;}}
