#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "model.cpp"
#include "FloatGainMapping.h"
#include <cmath>
#include <vector>

// Mirror JUCE linearPlain(), then the unchanged SDK plain/normalized roundtrip.
static void syncParameters(Fatstack& dsp, const float* normalized) {
    for (int k = 0; k < 4; ++k) {
        const auto& p = dsp.param(k);
        const float plain = std::fma(p.max - p.min, normalized[k], p.min);
        if (k == 3) dsp.setNormalised(3, fatstackParameters::gainNormalised(plain));
        else dsp.set(k, plain);
    }
}

extern "C" __attribute__((visibility("default"))) int render_schedule_trace(
    int count, const float* input, float* output, const float* initial,
    int eventCount, const int* eventFrames, const float* eventValues,
    int block, double rate,
    int traceCapacity, int* traceCount, int* traceFrames,
    double* traceEnvelope, float* traceThreshold, float* traceReduction,
    int* traceActivated, int* traceCompAwake) {
    if (count < 1 || block < 1 || eventCount < 0) return 1;
    // TRACE_INIT_BEGIN
    if (eventCount != 0 || traceCapacity < (count + block - 1) / block
        || !traceCount || !traceFrames || !traceEnvelope || !traceThreshold
        || !traceReduction || !traceActivated || !traceCompAwake) return 4;
    int traceNumber = 0;
    // TRACE_INIT_END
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
    // TRACE_COPY_BEGIN
        traceFrames[traceNumber] = end - 1;
        traceEnvelope[traceNumber] = dsp.envelope;
        traceThreshold[traceNumber] = dsp.thresholdState;
        const double tracedRatio = dsp.envelope / (double(dsp.thresholdState) * detectorNormalization);
        traceReduction[traceNumber] = dsp.activated && tracedRatio > 1
            ? fatstackMath::pow(static_cast<float>(std::min(tracedRatio,
                double(std::numeric_limits<float>::max()))), -.9f) : 1.f;
        traceActivated[traceNumber] = dsp.activated ? 1 : 0;
        traceCompAwake[traceNumber] = dsp.idleGates[4].awake ? 1 : 0;
        ++traceNumber;
    // TRACE_COPY_END
        offset = end;
    }
    if (event != eventCount) return 3;
    for (int i = 0; i < count; ++i) {
        output[i * 2] = outLeft[i];
        output[i * 2 + 1] = outRight[i];
    }
    // TRACE_DONE_BEGIN
    *traceCount = traceNumber;
    // TRACE_DONE_END
    return 0;
}
