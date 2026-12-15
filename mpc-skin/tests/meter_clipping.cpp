#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "../plugins/Fatstack/src/Fatstack.cpp"
#include <iostream>
#include <stdexcept>

static void require(bool value,const char* message){if(!value)throw std::runtime_error(message);}
int main() {
 try {
    int cases=0;
    for(int rate:{44100,48000,96000})for(int channel:{0,1})
    for(float sample:{std::nextafter(1.f,0.f),1.f,std::nextafter(1.f,2.f),-1.f,-1.25f}) {
        FatstackSkin plugin;plugin.set(4,0);plugin.set(6,0);plugin.prepare(rate,128);
        std::array<std::array<float,128>,4> buffers{};
        const float* input[]={buffers[0].data(),buffers[1].data()};
        float* output[]={buffers[2].data(),buffers[3].data()};
        int processed=0;
        auto renderTo=[&](int end) {
            while(processed<end) {
                const int count=std::min(128,end-processed);
                buffers[0].fill(0);buffers[1].fill(0);
                if(processed==0)buffers[size_t(channel)][0]=sample;
                mpc::ProcessContext context;context.inputs=input;context.outputs=output;
                context.numInputs=context.numOutputs=2;context.numFrames=count;plugin.process(context);
                processed+=count;
            }
        };
        renderTo(128);
        const bool clipped=std::abs(sample)>=1;
        require(plugin.getBool(11+channel)==clipped,"Input clipping threshold or channel is wrong");
        // In dry mode at unity, Output sees the same impulse after 32 frames.
        require(plugin.getBool(13+channel)==clipped,"Output clipping threshold or latency is wrong");
        require(!plugin.getBool(11+1-channel)&&!plugin.getBool(13+1-channel),"Clip leaked to the silent channel");
        const int hold=int(std::lround(.75*rate));
        renderTo(hold);
        require(plugin.getBool(11+channel)==clipped,"Short clip did not hold for 750 ms");
        renderTo(hold+1);
        require(!plugin.getBool(11+channel),"Input clip hold did not expire");
        renderTo(hold+33);
        require(!plugin.getBool(13+channel),"Output clip hold did not expire after delayed impulse");
        plugin.reset();
        for(int i=11;i<15;++i)require(!plugin.getBool(i)&&!plugin.param(i).automatable,"Clip flag reset/automation is wrong");
        ++cases;
    }
    FatstackSkin boosted;boosted.set(0,10);boosted.set(4,0);boosted.set(6,0);boosted.prepare(48000,128);
    std::array<float,128> in{},outL{},outR{};in.fill(.5f);
    const float* inputs[]={in.data(),in.data()};float* outputs[]={outL.data(),outR.data()};
    mpc::ProcessContext context;context.inputs=inputs;context.outputs=outputs;
    context.numInputs=context.numOutputs=2;context.numFrames=128;boosted.process(context);
    require(!boosted.getBool(11)&&!boosted.getBool(12),"Clean input was marked clipping");
    require(boosted.getBool(13)&&boosted.getBool(14),"Post-fader Output clipping was missed");
    for(int poll=0;poll<21;++poll)require(boosted.serviceMeterIdle()==1,"Idle timer stopped");
    require(!boosted.getBool(13)&&!boosted.getBool(14),"Clip hold stuck after audio callbacks stopped");
    std::cout<<"PASS "<<cases<<" signed/adjacent-float/stereo/rate threshold cases; 750 ms hold/expiry/reset; post-fader Output clipping\n";
    return 0;
 }catch(const std::exception& error){std::cerr<<"FAIL "<<error.what()<<'\n';return 1;}
}
