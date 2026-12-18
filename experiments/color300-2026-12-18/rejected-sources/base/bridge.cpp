#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "model.cpp"
#include <cmath>
#include "FloatGainMapping.h"
#include <vector>

// Mirror JUCE linearPlain(), then the unchanged SDK plain/normalized roundtrip.
static void syncParameters(Fatstack& dsp, const float* normalized) {
    for (int k = 0; k < 4; ++k) {
        const auto& p = dsp.param(k);
        const float plain = k==3 ? std::fma(48.f, normalized[k], -24.f) : std::fma(p.max - p.min, normalized[k], p.min);
        if(k==3)dsp.setNormalised(k,fatstackParameters::gainNormalised(plain));else dsp.set(k, plain);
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

extern "C" __attribute__((visibility("default"))) void public_transport(const float* n,float* plain,float* normalized){ Fatstack d; syncParameters(d,n);for(int k=0;k<4;++k){plain[k]=d.get(k);normalized[k]=d.getNormalised(k);}}
