#include <juce_audio_utils/juce_audio_utils.h>
#include <iostream>
#include <stdexcept>

static void require(bool condition, const char* message)
{
    if (!condition) throw std::runtime_error(message);
}

int main(int argc, char** argv)
{
    juce::ScopedJuceInitialiser_GUI gui;
    try
    {
        require(argc == 2, "Usage: FatstackValidate /absolute/path/FATSTACK.vst3");
        juce::VST3PluginFormat format;
        juce::OwnedArray<juce::PluginDescription> descriptions;
        format.findAllTypesForFile(descriptions, argv[1]);
        require(descriptions.size() == 1, "Expected exactly one VST3 effect");
        juce::String error;
        auto plugin = format.createInstanceFromDescription(*descriptions[0], 44100.0, 128, error);
        if (plugin == nullptr) throw std::runtime_error(error.toStdString());
        require(plugin->getName() == "FATSTACK", "Wrong plugin identity");
        require(plugin->getNumPrograms() == 7, "Expected seven presets");
        std::array<juce::AudioProcessorParameter*, 4> parameters{};
        const std::array<juce::String, 4> names{"Output", "Fatness", "Color", "Gain"};
        for (size_t i = 0; i < names.size(); ++i)
        {
            for (auto* p : plugin->getParameters())
                if (p->getName(128) == names[i]) parameters[i] = p;
            require(parameters[i] != nullptr, "Missing control");
        }
        std::cout << "PASS VST3 scan, load, four controls, seven presets\n";

        for (int channels : {1, 2})
            for (double rate : {44100.0, 48000.0, 96000.0})
                for (int block : {32, 128, 512})
                {
                    auto layout = plugin->getBusesLayout();
                    layout.inputBuses.set(0, juce::AudioChannelSet::canonicalChannelSet(channels));
                    layout.outputBuses.set(0, juce::AudioChannelSet::canonicalChannelSet(channels));
                    require(plugin->setBusesLayout(layout), "Channel layout rejected");
                    plugin->setRateAndBufferSizeDetails(rate, block);
                    plugin->prepareToPlay(rate, block);
                    for (int program = 0; program < 7; ++program)
                    {
                        plugin->setCurrentProgram(program);
                        require(plugin->getCurrentProgram() == program, "Program not restored");
                        juce::AudioBuffer<float> buffer(channels, block);
                        juce::MidiBuffer midi;
                        double energy = 0.0;
                        for (int pass = 0; pass < 8; ++pass)
                        {
                            for (int c = 0; c < channels; ++c)
                                for (int n = 0; n < block; ++n)
                                    buffer.setSample(c, n, 0.1f * std::sin(static_cast<float>(n + pass * block) * 0.1f));
                            plugin->processBlock(buffer, midi);
                            for (int c = 0; c < channels; ++c)
                                for (int n = 0; n < block; ++n)
                                {
                                    const float value = buffer.getSample(c, n);
                                    require(std::isfinite(value), "Nonfinite audio");
                                    energy += value * value;
                                }
                        }
                        require(energy > 1e-6, "Unexpected silence");
                    }
                    plugin->releaseResources();
                }
        std::cout << "PASS all presets: mono/stereo, 44.1/48/96 kHz, 32/128/512 frames\n";
        plugin->setCurrentProgram(3);
        std::array<float, 4> saved{};
        for (size_t i = 0; i < parameters.size(); ++i) saved[i] = parameters[i]->getValue();
        juce::MemoryBlock state;
        plugin->getStateInformation(state);
        plugin->setCurrentProgram(0);
        plugin->setStateInformation(state.getData(), static_cast<int>(state.getSize()));
        for (size_t i = 0; i < parameters.size(); ++i)
            require(std::abs(parameters[i]->getValue() - saved[i]) < 1e-5f, "State did not restore parameter");
        require(plugin->getCurrentProgram() == 3, "State did not restore preset");
        const char invalid[] = "bad state";
        plugin->setStateInformation(invalid, sizeof invalid);
        std::cout << "PASS state round trip and invalid state handling\n";
        plugin.reset();
        std::cout << "PASS unload\n";
        return 0;
    }
    catch (const std::exception& error)
    {
        std::cerr << "FAIL " << error.what() << '\n';
        return 1;
    }
}
