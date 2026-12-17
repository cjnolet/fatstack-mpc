#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "model.cpp"
#include <cmath>
#include <vector>

// Mirror JUCE linearPlain(), then the unchanged SDK plain/normalized roundtrip.
static void syncParameters(Fatstack& dsp, const float* normalized) {
    for (int k = 0; k < 4; ++k) {
        const auto& p = dsp.param(k);
        const float plain = std::fma(p.max - p.min, normalized[k], p.min);
        dsp.set(k, plain);
    }
}

extern "C" __attribute__((visibility("default"))) int render_schedule(
    int count, const float* input, float* output, const float* initial,
    int eventCount, const int* eventFrames, const float* eventValues,
    int block, double rate) {
    if (count < 1 || block < 1 || eventCount < 0) return 1;
    mpc::ScopedDenormalsOff denormals;
    Fatstack dsp;
    syncParameters(dsp, initial);
    dsp.prepare(rate, block);
    syncParameters(dsp, initial);
    dsp.reset();
    const float* current = initial;
    std::vector<float> left(count), right(count), outLeft(count), outRight(count);
    for (int i = 0; i < count; ++i) {
        left[i] = input[i * 2];
        right[i] = input[i * 2 + 1];
    }
    int offset = 0, event = 0;
    while (offset < count) {
        while (event < eventCount && eventFrames[event] == offset) {
            current = eventValues + event * 4;
            ++event;
        }
        int end = offset + std::min(block, count - offset);
        if (event < eventCount) end = std::min(end, eventFrames[event]);
        if (end <= offset) return 2;
        // The desktop processor syncs all plain parameters at every call.
        syncParameters(dsp, current);
        const float* in[] = {left.data() + offset, right.data() + offset};
        float* out[] = {outLeft.data() + offset, outRight.data() + offset};
        mpc::ProcessContext context;
        context.inputs = in;
        context.outputs = out;
        context.numInputs = context.numOutputs = 2;
        context.numFrames = end - offset;
        context.sampleRate = rate;
        dsp.process(context);
        offset = end;
    }
    if (event != eventCount) return 3;
    for (int i = 0; i < count; ++i) {
        output[i * 2] = outLeft[i];
        output[i * 2 + 1] = outRight[i];
    }
    return 0;
}

#include <chrono>
extern "C" __attribute__((visibility("default"))) double diagnose_wake(int rate,int prefix,float* out){
 mpc::ScopedDenormalsOff denormals;
 Fatstack dsp;float initial[4]={.8f,0.f,0.f,.5f};syncParameters(dsp,initial);dsp.prepare(rate,32);syncParameters(dsp,initial);dsp.reset();
 float l[32]={},r[32]={},ol[32]={},orr[32]={};const float* ins[]={l,r};float* outs[]={ol,orr};
 mpc::ProcessContext context;context.inputs=ins;context.outputs=outs;context.numInputs=context.numOutputs=2;context.numFrames=32;context.sampleRate=rate;
 for(int n=0;n<prefix;n+=32){syncParameters(dsp,initial);dsp.process(context);}
 float target[4]={.8f,1.f,0.f,.75f};syncParameters(dsp,target);for(int n=0;n<32;++n){l[n]=.137f;r[n]=-.193f;}
 auto a=std::chrono::steady_clock::now();dsp.process(context);auto b=std::chrono::steady_clock::now();
 for(int n=0;n<32;++n){out[n*2]=ol[n];out[n*2+1]=orr[n];}
 return std::chrono::duration<double,std::nano>(b-a).count();
}
