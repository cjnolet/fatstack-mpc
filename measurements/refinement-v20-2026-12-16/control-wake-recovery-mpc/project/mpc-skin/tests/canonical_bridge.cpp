// Compile the unmodified canonical processor in its own translation unit.
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "../../plugins/Fatstack/src/Fatstack.cpp"

extern "C" {
void* canonical_create() { return new Fatstack; }
void canonical_destroy(void* instance) { delete static_cast<Fatstack*>(instance); }
void canonical_prepare(void* instance, double rate, int frames) {
    static_cast<Fatstack*>(instance)->prepare(rate, frames);
}
void canonical_set(void* instance, int index, float plain) {
    static_cast<Fatstack*>(instance)->set(index, plain);
}
void canonical_set_normalised(void* instance, int index, float normalised) {
    static_cast<Fatstack*>(instance)->setNormalised(index, normalised);
}
void canonical_reset(void* instance) { static_cast<Fatstack*>(instance)->reset(); }
void canonical_process(void* instance, const float* const* inputs, float* const* outputs,
                       int channels, int frames) {
    mpc::ProcessContext context;
    context.inputs = inputs; context.outputs = outputs;
    context.numInputs = context.numOutputs = channels; context.numFrames = frames;
    static_cast<Fatstack*>(instance)->process(context);
}
}
