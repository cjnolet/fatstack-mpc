// Source-known regressions for Color arithmetic and sleep lifecycle.
// Uses only owned source, mathematical properties, and hand-chosen states.
#include "mpc_plugin.h"
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

// Access the owned processor's state for controlled lifecycle experiments.
// Include the SDK first so this does not alter its declarations.
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#define private public
#include "../src/Fatstack.cpp"
#undef private

namespace {
unsigned checks=0;
void require(bool good,const char* name) {
    ++checks;
    if(!good) throw std::runtime_error(name);
}
uint32_t word(float v) { uint32_t w;std::memcpy(&w,&v,4);return w; }
bool same(float a,float b) { return word(a)==word(b); }

void forcingAndRecovery() {
    Biquad filter;
    const float bias=1e-18f;
    require(same(static_cast<float>(filter.processColorFloat(0.,bias)),bias),"identity passes tiny forcing");
    require(filter.x1==0. && filter.x2==0.,"forcing never enters clean input histories");
    require(same(static_cast<float>(filter.processColorFloat(0.,-bias)),-bias),"forcing sign remains observable");
    require(filter.x1==0. && filter.x2==0.,"successive forcing keeps clean histories");

    filter.c={std::numeric_limits<float>::max(),0.,0.,0.,0.};
    require(filter.processColorFloat(std::numeric_limits<float>::max(),0.f)==0.,"multiply overflow returns finite zero");
    require(filter.x1==0.&&filter.x2==0.&&filter.y1==0.&&filter.y2==0.,"overflow clears all histories");
    filter.c={1.,std::numeric_limits<float>::max(),0.,0.,0.};
    filter.x1=std::numeric_limits<float>::max();
    require(filter.processColorFloat(.125,0.f)==0.,"FMA overflow returns finite zero");
    require(filter.x1==0.&&filter.x2==0.&&filter.y1==0.&&filter.y2==0.,"FMA recovery clears all histories");
    filter.c={};
    require(filter.processColorFloat(.125,0.f)==.125,"valid samples recover after overflow");
}

void rampArithmetic() {
    using fatstackColor::CoefficientRamp;
    using fatstackColor::Coefficients;
    CoefficientRamp ramp;
    const Coefficients target{2.f,-1.f,.5f,-.25f,.125f};
    unsigned refreshes=0;
    for(unsigned frame=0;frame!=160;++frame) {
        const bool due=ramp.beginFrame();
        require(due==(frame%32==0),"32-frame refresh clock");
        if(due) {++refreshes;ramp.refresh(target);}
        require(same(ramp.bias(),(frame&32)?1e-18f:-1e-18f),"32-frame forcing halfperiod");
        if(frame<32) {
            const float t=static_cast<float>(frame)/32.f;
            require(ramp.current()[0]==1.f+t,"first ramp component");
            require(ramp.current()[1]==-t,"second ramp component");
            require(ramp.current()[2]==.5f*t,"third ramp component");
            require(ramp.current()[3]==-.25f*t,"fourth ramp component");
            require(ramp.current()[4]==.125f*t,"fifth ramp component");
        } else for(unsigned j=0;j!=5;++j) require(ramp.current()[j]==target[j],"settled exact dyadic target");
        ramp.endFrame();
    }
    require(refreshes==5,"complete refresh count");
    Coefficients below{1.f-0x1p-19f,0.f,0.f,0.f,0.f};
    Coefficients edge{1.f,0.f,0.f,0.f,0.f};
    ramp.reset(below);require(ramp.beginFrame(),"reset refreshes before first sample");ramp.refresh(edge);
    require(below[0]+0x1p-24f!=below[0],"tie witness can advance current");
    require(edge[0]+0x1p-24f==edge[0],"tie witness cannot advance requested");
    require(ramp.stopped()&&ramp.delta()[0]==0.f,"requested-relative tie suppresses step");
    ramp.endFrame();require(same(ramp.current()[0],below[0]),"stopped ramp retains current debt");
    below={0.f,0.f,0.f,0.f,1.f-0x1p-19f};edge={0.f,0.f,0.f,0.f,1.f};
    ramp.reset(below);require(ramp.beginFrame(),"fifth-component reset refresh");ramp.refresh(edge);
    require(ramp.stopped()&&ramp.delta()[4]==0.f,"fifth-component requested-relative tie");
    require(CoefficientRamp::period(32,96000.f,1000.f)==32,"explicit refresh period");
    require(CoefficientRamp::period(0,96000.f,1000.f)==97,"96k automatic refresh period");
    require(CoefficientRamp::period(0,44100.f,1000.f)==45,"44k automatic refresh period");
    const float priorBias=ramp.bias();ramp.resume(edge);
    require(same(ramp.bias(),priorBias),"resume retains forcing sign");
    require(ramp.remaining()==0&&ramp.stopped(),"resume restarts a stopped clock");
    require(ramp.beginFrame(),"resume requests refresh");ramp.refresh(edge);
    require(same(ramp.bias(),-priorBias),"first resumed refresh flips retained sign");
    require(fatstackColor::decayAcross(.5f,0)==1.f,"zero elapsed decay");
    require(fatstackColor::decayAcross(.5f,3)==.125f,"integer decay composition");
    require(fatstackColor::decayAcross(.5f,uint64_t(1)<<33)==0.f,"long idle count stays 64 bit");
    require(fatstackColor::advanceControl(0.f,1.f,.5f,3)==.875f,"elapsed control update");
}

using Histories=std::array<double,8>;
Histories history(const Fatstack& dsp) {
    const auto& a=dsp.filters[0][2];const auto& b=dsp.filters[1][2];
    return {a.x1,a.x2,a.y1,a.y2,b.x1,b.x2,b.y1,b.y2};
}
void seed(Fatstack& dsp,bool zeroHistory=false) {
    dsp.set(2,50.f);dsp.prepare(96000.,128);dsp.reset();
    const double color=std::clamp(dsp.value(2)*.01,0.,1.);
    dsp.colorFrequencyState=static_cast<float>(colorFrequency(color));
    dsp.colorGainState=8.f*fatstackMath::pow(static_cast<float>(color),1.f);
    const auto c=colorFilter(96000.,dsp.colorFrequencyState,dsp.colorGainState);
    fatstackColor::Coefficients target{float(c.b0),float(c.b1),float(c.b2),float(c.a1),float(c.a2)};
    auto retained=target;
    retained[0]=std::nextafter(retained[0],0.f);
    dsp.colorStorage.ramp.resume(retained);dsp.colorStorage.ramp.refresh(target);
    require(dsp.colorStorage.ramp.stopped(),"seed has a stopped rounded coefficient debt");
    dsp.colorFrames=13;dsp.colorSleepFrames=0;dsp.colorActive=true;
    for(unsigned ch=0;ch!=2;++ch) {
        auto& b=dsp.filters[ch][2];
        b.c={retained[0],retained[1],retained[2],retained[3],retained[4]};
        const double sign=ch?-1.:1.;
        b.x1=zeroHistory?0.:sign*0x1p-40;b.x2=zeroHistory?0.:-sign*0x1p-41;
        b.y1=zeroHistory?0.:sign*0x1p-42;b.y2=zeroHistory?0.:-sign*0x1p-43;
    }
}
std::vector<float> render(Fatstack& dsp,int frames,bool hot) {
    std::vector<float> left(frames,hot?0x1p-7f:0.f),right(frames,hot?-0x1p-8f:0.f);
    std::vector<float> a(frames),b(frames),out(size_t(frames)*2);
    const float* inputs[]={left.data(),right.data()};float* outputs[]={a.data(),b.data()};
    mpc::ProcessContext context;context.inputs=inputs;context.outputs=outputs;
    context.numInputs=context.numOutputs=2;context.numFrames=frames;context.sampleRate=96000.;
    dsp.process(context);
    for(int i=0;i<frames;++i){out[2*i]=a[i];out[2*i+1]=b[i];}
    return out;
}
void sleepLifecycle() {
    Fatstack paused,continuous;seed(paused);seed(continuous);
    const auto h=history(paused);const auto current=paused.colorStorage.ramp.current();
    const auto delta=paused.colorStorage.ramp.delta();const auto bias=paused.colorStorage.ramp.bias();
    const auto remaining=paused.colorStorage.ramp.remaining();
    render(paused,128,false);
    require(history(paused)==h,"settled sleep preserves both channels' audio histories");
    require(paused.colorStorage.ramp.current()==current,"settled sleep preserves rounded endpoint");
    require(paused.colorStorage.ramp.delta()==delta,"settled sleep preserves deltas");
    require(same(paused.colorStorage.ramp.bias(),bias),"settled sleep preserves forcing phase");
    require(paused.colorStorage.ramp.remaining()==remaining,"settled sleep preserves countdown");
    require(paused.colorActive&&paused.colorFrames==13&&paused.colorSleepFrames==128,"settled sleep preserves active epoch");
    const auto a=render(paused,64,true),b=render(continuous,64,true);
    require(a==b,"settled sleep and resumed stream equal a paused continuous filter");
    require(paused.colorFrames==77,"settled resume keeps coefficient clock origin");

    Fatstack pending,fresh;seed(pending);seed(fresh,true);
    pending.colorFrequencyState=std::nextafter(pending.colorFrequencyState,0.f);
    const float target=static_cast<float>(colorFrequency(std::clamp(pending.value(2)*.01,0.,1.)));
    require(std::fma(pending.controlDecay,pending.colorFrequencyState-target,target)==pending.colorFrequencyState,"dirty control stalls before callback scan");
    render(pending,128,false);
    require(pending.colorFrequencyState==target,"callback scan absorbs stalled control");
    require(!pending.colorActive,"dirty list precedes scan absorption and requests reset");
    render(pending,128,false);
    require(!pending.colorActive,"pending reset survives a later clean sleep callback");
    fresh.colorActive=false;
    const auto resumed=render(pending,64,true),newlyReset=render(fresh,64,true);
    require(resumed==newlyReset,"dirty resume clears old histories and snaps requested coefficients");
    require(pending.colorFrames==64,"dirty resume restarts coefficient clock");
    const auto requested=colorFilter(96000.,pending.colorFrequencyState,pending.colorGainState);
    const fatstackColor::Coefficients expected{float(requested.b0),float(requested.b1),float(requested.b2),float(requested.a1),float(requested.a2)};
    require(pending.colorStorage.ramp.current()==expected,"dirty resume removes previous coefficient debt");

    for(bool frequency : {true,false}) {
        Fatstack waking,clean;seed(waking);seed(clean,true);
        float& state=frequency?waking.colorFrequencyState:waking.colorGainState;
        const float requestedState=state;
        state=std::nextafter(state,0.f);
        require(std::fma(waking.controlDecay,state-requestedState,requestedState)==state,"dirty wake starts with a stalled control");
        require(!waking.idleGates[2].awake&&waking.colorActive,"dirty wake starts with a sleeping gate and retained epoch");
        clean.colorActive=false;
        const auto actual=render(waking,64,true),expectedWake=render(clean,64,true);
        require(state==requestedState,"wake scan absorbs stalled control");
        require(std::equal(actual.begin(),actual.end(),expectedWake.begin(),same),"dirty wake clears stale histories before gate activation");
        require(waking.colorFrames==64,"dirty wake restarts coefficient clock");
    }
}
}
int main() {
    try {
        mpc::ScopedDenormalsOff denormals;
        forcingAndRecovery();rampArithmetic();sleepLifecycle();
        std::cout<<"Color regressions: "<<checks<<" assertions passed\n";
    } catch(const std::exception& e) {
        std::cerr<<"Color regression failed: "<<e.what()<<"\n";return 1;
    }
}
