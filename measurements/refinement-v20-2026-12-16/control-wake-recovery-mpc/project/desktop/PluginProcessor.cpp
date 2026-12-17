#include <juce_audio_utils/juce_audio_utils.h>
#include "mpc_plugin.h"
#include "../plugins/Fatstack/src/FloatGainMapping.h"
#include <cmath>

// Reuse the MPC processor directly, suppressing only its VST2 entry points.
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "../plugins/Fatstack/src/Fatstack.cpp"

namespace {
// Keep the ARM float mapping explicit on every architecture. This preserves
// the existing normalized/plain roundtrip and saved-state representation.
float linearPlain(float start, float end, float normalized)
{
    return std::fma(end - start, normalized, start);
}

juce::NormalisableRange<float> parameterRange(const mpc::Param& p)
{
    if (p.id == "gain")
        return {p.min, p.max,
            [](float start, float end, float normalized) { return linearPlain(start, end, normalized); },
            [](float, float, float plain) { return fatstackParameters::gainNormalised(plain); }};
    return {p.min, p.max,
        [](float start, float end, float normalized) { return linearPlain(start, end, normalized); },
        [](float start, float end, float plain) { return (plain - start) / (end - start); }};
}
}

class FatstackProcessor final : public juce::AudioProcessor
{
public:
    FatstackProcessor()
        : AudioProcessor(BusesProperties()
            .withInput("Input", juce::AudioChannelSet::stereo(), true)
            .withOutput("Output", juce::AudioChannelSet::stereo(), true))
    {
        for (int i = 0; i < dsp.numParams(); ++i)
        {
            const auto& p = dsp.param(i);
            auto* parameter = new juce::AudioParameterFloat(
                juce::ParameterID(p.id, 1), p.name,
                parameterRange(p), p.def,
                juce::AudioParameterFloatAttributes().withLabel(p.unit));
            addParameter(parameter);
            parameters[static_cast<size_t>(i)] = parameter;
        }
        Fatstack factory;
        for (size_t program = 0; program < factoryValues.size(); ++program)
        {
            factory.setProgram(static_cast<int>(program));
            for (size_t parameter = 0; parameter < parameters.size(); ++parameter)
                {
                const auto& p = factory.param(static_cast<int>(parameter));
                factoryValues[program][parameter] = linearPlain(
                    p.min, p.max, factory.getNormalised(static_cast<int>(parameter)));
            }
        }
    }

    const juce::String getName() const override { return "Fatstack"; }
    bool acceptsMidi() const override { return false; }
    bool producesMidi() const override { return false; }
    double getTailLengthSeconds() const override { return 0.5; }
    void prepareToPlay(double sampleRate, int blockSize) override
    {
        syncParameters();
        dsp.prepare(sampleRate, blockSize);
    }
    void releaseResources() override {}
    void reset() override { syncParameters(); dsp.reset(); }
    bool isBusesLayoutSupported(const BusesLayout& layout) const override
    {
        const auto channels = layout.getMainOutputChannelSet();
        return (channels == juce::AudioChannelSet::mono()
            || channels == juce::AudioChannelSet::stereo())
            && layout.getMainInputChannelSet() == channels;
    }
    void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer&) override
    {
        juce::ScopedNoDenormals noDenormals;
        syncParameters();
        if (resetPending.exchange(false)) dsp.reset();
        mpc::ProcessContext context;
        context.inputs = buffer.getArrayOfReadPointers();
        context.outputs = buffer.getArrayOfWritePointers();
        context.numInputs = getTotalNumInputChannels();
        context.numOutputs = getTotalNumOutputChannels();
        context.numFrames = buffer.getNumSamples();
        context.sampleRate = getSampleRate();
        dsp.process(context);
    }
    bool hasEditor() const override { return true; }
    juce::AudioProcessorEditor* createEditor() override
    {
        return new juce::GenericAudioProcessorEditor(*this);
    }
    int getNumPrograms() override { return dsp.numPrograms(); }
    int getCurrentProgram() override { return currentProgram.load(); }
    const juce::String getProgramName(int index) override
    {
        return dsp.programName(index);
    }
    void changeProgramName(int, const juce::String&) override {}
    void setCurrentProgram(int index) override
    {
        if (index < 0 || index >= dsp.numPrograms()) return;
        for (size_t i = 0; i < parameters.size(); ++i)
            parameters[i]->setValueNotifyingHost(parameters[i]->convertTo0to1(factoryValues[static_cast<size_t>(index)][i]));
        currentProgram.store(index);
        resetPending.store(true);
    }
    void getStateInformation(juce::MemoryBlock& dest) override
    {
        juce::XmlElement state("FATSTACK");
        state.setAttribute("program", currentProgram.load());
        for (size_t i = 0; i < parameters.size(); ++i)
            state.setAttribute(dsp.param(static_cast<int>(i)).id.c_str(), parameters[i]->get());
        copyXmlToBinary(state, dest);
    }
    void setStateInformation(const void* data, int size) override
    {
        const auto state = getXmlFromBinary(data, size);
        if (state == nullptr || !state->hasTagName("FATSTACK")) return;
        for (size_t i = 0; i < parameters.size(); ++i)
        {
            const auto& p = dsp.param(static_cast<int>(i));
            const float value = static_cast<float>(state->getDoubleAttribute(p.id.c_str(), p.def));
            if (std::isfinite(value))
                parameters[i]->setValueNotifyingHost(parameters[i]->convertTo0to1(value));
        }
        currentProgram.store(juce::jlimit(0, dsp.numPrograms() - 1, state->getIntAttribute("program")));
        resetPending.store(true);
    }
private:
    void syncParameters()
    {
        for (size_t i = 0; i < parameters.size(); ++i)
            if (i == 3)
                dsp.setNormalised(3, fatstackParameters::gainNormalised(parameters[i]->get()));
            else
                dsp.set(static_cast<int>(i), parameters[i]->get());
    }
    Fatstack dsp;
    std::array<juce::AudioParameterFloat*, 4> parameters{};
    std::array<std::array<float, 4>, 7> factoryValues{};
    std::atomic<int> currentProgram{0};
    std::atomic<bool> resetPending{false};
};

juce::AudioProcessor* JUCE_CALLTYPE createPluginFilter() { return new FatstackProcessor(); }
