#include <juce_audio_utils/juce_audio_utils.h>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

namespace
{
void require(bool condition, const juce::String& message)
{
    if (!condition) throw std::runtime_error(message.toStdString());
}

double parseSampleRate(const juce::String& text)
{
    const auto source = text.toStdString();
    size_t consumed = 0;
    double value = 0.0;
    try { value = std::stod(source, &consumed); }
    catch (const std::exception&) { throw std::runtime_error("--sample-rate must be an integer from 8000 to 192000"); }
    require(consumed == source.size() && std::isfinite(value)
                && value >= 8000.0 && value <= 192000.0 && std::floor(value) == value,
            "--sample-rate must be an integer from 8000 to 192000");
    return value;
}

int parseBlockSize(const juce::String& text)
{
    const auto source = text.toStdString();
    size_t consumed = 0;
    long long value = 0;
    try { value = std::stoll(source, &consumed); }
    catch (const std::exception&) { throw std::runtime_error("--block-size must be an integer from 1 to 8192"); }
    require(consumed == source.size() && value >= 1 && value <= 8192,
            "--block-size must be an integer from 1 to 8192");
    return static_cast<int>(value);
}

juce::var object()
{
    return juce::var(new juce::DynamicObject());
}

void set(juce::var& item, const juce::Identifier& key, const juce::var& value)
{
    item.getDynamicObject()->setProperty(key, value);
}

juce::var readJson(const juce::File& path)
{
    require(path.existsAsFile(), "Missing JSON file: " + path.getFullPathName());
    juce::var parsed;
    const auto result = juce::JSON::parse(path.loadFileAsString(), parsed);
    require(result.wasOk(), "Invalid JSON: " + result.getErrorMessage());
    return parsed;
}

juce::String parameterId(juce::AudioProcessorParameter* parameter)
{
    if (const auto* hosted = dynamic_cast<juce::HostedAudioProcessorParameter*>(parameter))
        return hosted->getParameterID();
    return juce::String(parameter->getParameterIndex());
}

juce::var parameterDescriptions(juce::AudioPluginInstance& plugin)
{
    juce::Array<juce::var> result;
    for (auto* parameter : plugin.getParameters())
    {
        auto item = object();
        set(item, "id", parameterId(parameter));
        set(item, "index", parameter->getParameterIndex());
        set(item, "name", parameter->getName(1024));
        set(item, "normalized", parameter->getValue());
        set(item, "text", parameter->getText(parameter->getValue(), 1024));
        set(item, "label", parameter->getLabel());
        set(item, "default_normalized", parameter->getDefaultValue());
        set(item, "is_discrete", parameter->isDiscrete());
        auto mapping = object();
        for (float value : {0.0f, 0.1f, 0.25f, 0.5f, 0.75f, 0.9f, 1.0f})
            set(mapping, juce::Identifier(juce::String(value)), parameter->getText(value, 1024));
        set(item, "text_at_normalized", mapping);
        result.add(item);
    }
    return result;
}

void applyParameters(juce::AudioPluginInstance& plugin, const juce::var& mapping)
{
    auto* entries = mapping.getDynamicObject();
    require(entries != nullptr, "Parameter mapping must be a JSON object");
    const auto& properties = entries->getProperties();
    for (int index = 0; index < properties.size(); ++index)
    {
        const auto key = properties.getName(index).toString();
        const auto value = properties.getValueAt(index);
        require(value.isInt() || value.isInt64() || value.isDouble(), "Non-numeric parameter value: " + key);
        const double normalized = static_cast<double>(value);
        require(std::isfinite(normalized) && normalized >= 0.0 && normalized <= 1.0,
                "Parameter values must be normalized to [0, 1]: " + key);
        juce::AudioProcessorParameter* match = nullptr;
        for (auto* parameter : plugin.getParameters())
            if (parameterId(parameter) == key)
            {
                require(match == nullptr, "Ambiguous parameter ID: " + key);
                match = parameter;
            }
        if (match == nullptr)
            for (auto* parameter : plugin.getParameters())
                if (parameter->getName(1024) == key)
                {
                    require(match == nullptr, "Ambiguous parameter name: " + key);
                    match = parameter;
                }
        require(match != nullptr, "Unknown parameter: " + key);
        match->setValueNotifyingHost(static_cast<float>(normalized));
        require(std::abs(match->getValue() - normalized) < 1e-5,
                "Parameter did not accept normalized value: " + key);
    }
}

struct Event
{
    int frame = 0;
    juce::var parameters;
};
struct Case
{
    juce::String name;
    juce::var parameters;
    std::vector<Event> events;
};

struct Input
{
    juce::File path;
    juce::AudioBuffer<float> samples;
};
}

int main(int argc, char** argv)
{
    juce::ScopedJuceInitialiser_GUI gui;
    try
    {
        juce::String pluginPath, inputPath, outputPath, parameterPath, planPath;
        double sampleRate = 44100.0;
        int blockSize = 128;
        int warmupCycles = 0;
        bool list = false, overwrite = false;
        for (int index = 1; index < argc; ++index)
        {
            const juce::String argument(argv[index]);
            if (argument == "--list") list = true;
            else if (argument == "--overwrite") overwrite = true;
            else
            {
                require(index + 1 < argc, "Missing value after " + argument);
                const juce::String value(argv[++index]);
                if (argument == "--plugin") pluginPath = value;
                else if (argument == "--input") inputPath = value;
                else if (argument == "--output") outputPath = value;
                else if (argument == "--parameters") parameterPath = value;
                else if (argument == "--plan") planPath = value;
                else if (argument == "--sample-rate") sampleRate = parseSampleRate(value);
                else if (argument == "--block-size") blockSize = parseBlockSize(value);
                else if (argument == "--warmup-cycles")
                {
                    warmupCycles = parseBlockSize(value);
                    require(warmupCycles <= 16, "--warmup-cycles must be 1..16 when supplied");
                }
                else throw std::runtime_error("Unknown argument: " + argument.toStdString());
            }
        }
        require(juce::File::isAbsolutePath(pluginPath) && pluginPath.endsWithIgnoreCase(".vst3"),
                "Supply --plugin /absolute/path/Plugin.vst3");
        require(parameterPath.isEmpty() || planPath.isEmpty(), "Use either --parameters or --plan");
        juce::VST3PluginFormat format;
        juce::OwnedArray<juce::PluginDescription> descriptions;
        format.findAllTypesForFile(descriptions, pluginPath);
        require(descriptions.size() == 1, "Expected exactly one VST3 plugin in bundle");
        auto create = [&]()
        {
            juce::String error;
            auto plugin = format.createInstanceFromDescription(*descriptions[0], sampleRate, blockSize, error);
            require(plugin != nullptr, "Cannot instantiate plugin: " + error);
            return plugin;
        };
        if (list)
        {
            auto plugin = create();
            if (parameterPath.isNotEmpty()) applyParameters(*plugin, readJson(juce::File(parameterPath)));
            auto report = object();
            set(report, "plugin", pluginPath);
            set(report, "name", plugin->getName());
            set(report, "version", descriptions[0]->version);
            set(report, "sample_rate", sampleRate);
            set(report, "buffer_size", blockSize);
            set(report, "parameters", parameterDescriptions(*plugin));
            std::cout << juce::JSON::toString(report).toStdString() << '\n';
            return 0;
        }
        require(inputPath.isNotEmpty() && outputPath.isNotEmpty(), "Rendering requires --input and --output directories");
        require(juce::File(inputPath).isDirectory(), "Input directory does not exist");
        std::vector<Case> cases;
        if (planPath.isNotEmpty())
        {
            const auto plan = readJson(juce::File(planPath));
            const auto caseList = plan["cases"];
            require(caseList.isArray(), "Plan must contain a cases array");
            juce::StringArray names;
            for (const auto& item : *caseList.getArray())
            {
                const auto name = item["name"].toString();
                require(name.isNotEmpty() && !name.containsAnyOf("/\\") && name != "." && name != "..",
                        "Unsafe or empty case name");
                require(!names.contains(name), "Duplicate case name: " + name);
                names.add(name);
                require(item["parameters"].isObject(), "Each case needs a parameters object");
                Case renderCase{name, item["parameters"], {}};
                const auto events = item["events"];
                if (!events.isVoid())
                {
                    require(events.isArray(), "Case events must be an array");
                    int previousFrame = -1;
                    for (const auto& event : *events.getArray())
                    {
                        const auto frameValue = event["frame"];
                        require(frameValue.isInt() || frameValue.isInt64() || frameValue.isDouble(), "Event frame must be numeric");
                        const double frame = static_cast<double>(frameValue);
                        require(std::isfinite(frame) && frame >= 0 && frame <= std::numeric_limits<int>::max()
                                    && std::floor(frame) == frame && frame >= previousFrame,
                                "Events must have ordered, nonnegative integer frame positions");
                        require(event["parameters"].isObject(), "Event parameters must be an object");
                        previousFrame = static_cast<int>(frame);
                        renderCase.events.push_back({previousFrame, event["parameters"]});
                    }
                }
                cases.push_back(std::move(renderCase));
            }
        }
        else cases.push_back({{}, parameterPath.isNotEmpty() ? readJson(juce::File(parameterPath)) : object(), {}});
        require(!cases.empty(), "Plan contains no cases");
        juce::AudioFormatManager formats;
        formats.registerBasicFormats();
        auto files = juce::File(inputPath).findChildFiles(juce::File::findFiles, false, "*.wav");
        std::sort(files.begin(), files.end(), [](const auto& a, const auto& b) { return a.getFileName() < b.getFileName(); });
        require(!files.isEmpty(), "No WAV files in input directory");
        std::vector<Input> inputs;
        for (const auto& file : files)
        {
            std::unique_ptr<juce::AudioFormatReader> reader(formats.createReaderFor(file));
            require(reader != nullptr, "Cannot open input: " + file.getFullPathName());
            require(reader->sampleRate == sampleRate && reader->numChannels == 2,
                    "Expected " + juce::String(sampleRate, 0) + " Hz stereo input: " + file.getFileName());
            require(reader->lengthInSamples > 0 && reader->lengthInSamples <= std::numeric_limits<int>::max(),
                    "Input length is unsupported");
            Input input{file, juce::AudioBuffer<float>(2, static_cast<int>(reader->lengthInSamples))};
            require(reader->read(&input.samples, 0, input.samples.getNumSamples(), 0, true, true), "Cannot read input samples");
            for (int channel = 0; channel < 2; ++channel)
                for (int frame = 0; frame < input.samples.getNumSamples(); ++frame)
                    require(std::isfinite(input.samples.getSample(channel, frame)), "Nonfinite input samples");
            inputs.push_back(std::move(input));
        }
        for (const auto& renderCase : cases)
        {
            const auto destination = renderCase.name.isEmpty() ? juce::File(outputPath) : juce::File(outputPath).getChildFile(renderCase.name);
            require(destination.createDirectory().wasOk(), "Cannot create output directory");
            require(overwrite || !destination.getChildFile("manifest.json").existsAsFile(), "Output manifest exists; choose fresh output or --overwrite");
            juce::Array<juce::var> records;
            juce::var actualParameters;
            for (const auto& input : inputs)
            {
                require(renderCase.events.empty() || renderCase.events.back().frame < input.samples.getNumSamples(),
                        "Automation event is beyond the input render boundary");
                auto plugin = create();
                auto layout = plugin->getBusesLayout();
                require(layout.inputBuses.size() == 1 && layout.outputBuses.size() == 1, "Expected a single input/output bus");
                layout.inputBuses.set(0, juce::AudioChannelSet::stereo());
                layout.outputBuses.set(0, juce::AudioChannelSet::stereo());
                require(plugin->setBusesLayout(layout), "Plugin rejected stereo layout");
                applyParameters(*plugin, renderCase.parameters);
                plugin->setNonRealtime(true);
                plugin->setRateAndBufferSizeDetails(sampleRate, blockSize);
                plugin->prepareToPlay(sampleRate, blockSize);
                plugin->reset();
                actualParameters = parameterDescriptions(*plugin);
                const int latency = plugin->getLatencySamples();
                int lastLatency=latency,latencyQueries=1,latencyBlocks=0,latencyWarmupBlocks=0,latencyEvents=0;
                juce::Array<juce::var> latencyChanges;
                const auto pollLatency=[&](int frame,const char* phase) {
                    const int current=plugin->getLatencySamples();++latencyQueries;
                    if(current!=lastLatency) {
                        auto change=object();set(change,"frame",frame);set(change,"phase",phase);
                        set(change,"previous_samples",lastLatency);set(change,"samples",current);
                        latencyChanges.add(change);lastLatency=current;
                    }
                };
                const auto outputFile = destination.getChildFile(input.path.getFileName());
                require(overwrite || !outputFile.existsAsFile(), "Output exists: " + outputFile.getFullPathName());
                const auto temporaryFile = outputFile.getSiblingFile(outputFile.getFileNameWithoutExtension() + ".tmp.wav");
                require(!temporaryFile.existsAsFile(), "Stale temporary output: " + temporaryFile.getFullPathName());
                std::unique_ptr<juce::OutputStream> stream(temporaryFile.createOutputStream());
                require(stream != nullptr, "Cannot create output file");
                juce::WavAudioFormat wav;
                const auto options = juce::AudioFormatWriterOptions()
                    .withSampleRate(sampleRate).withNumChannels(2).withBitsPerSample(32)
                    .withSampleFormat(juce::AudioFormatWriterOptions::SampleFormat::floatingPoint);
                auto writer = wav.createWriterFor(stream, options);
                require(writer != nullptr, "Cannot create float WAV writer");
                juce::AudioBuffer<float> block(2, blockSize);
                juce::MidiBuffer midi;
                // Repeat the same probe before recording, without resetting the
                // processor. Keep cold-start and settled measurements distinct.
                for (int cycle = 0; cycle < warmupCycles; ++cycle)
                    for (int offset = 0; offset < input.samples.getNumSamples(); offset += blockSize)
                    {
                        const int count = std::min(blockSize, input.samples.getNumSamples() - offset);
                        block.setSize(2, count, false, false, true);
                        for (int channel = 0; channel < 2; ++channel)
                            block.copyFrom(channel, 0, input.samples, channel, offset, count);
                        midi.clear();
                        juce::ScopedNoDenormals noDenormals;
                        plugin->processBlock(block, midi);
                        ++latencyWarmupBlocks;pollLatency(offset+count,"warmup");
                    }
                double energy = 0.0, peak = 0.0;
                size_t eventIndex = 0;
                for (int offset = 0; offset < input.samples.getNumSamples();)
                {
                    while (eventIndex < renderCase.events.size() && renderCase.events[eventIndex].frame == offset) {
                        pollLatency(offset,"before_event");
                        applyParameters(*plugin, renderCase.events[eventIndex++].parameters);
                        ++latencyEvents;pollLatency(offset,"after_event");
                    }
                    int end = offset + std::min(blockSize, input.samples.getNumSamples() - offset);
                    if (eventIndex < renderCase.events.size()) end = std::min(end, renderCase.events[eventIndex].frame);
                    const int count = end - offset;
                    require(count > 0, "Automation scheduling did not advance the render");
                    block.setSize(2, count, false, false, true);
                    for (int channel = 0; channel < 2; ++channel)
                        block.copyFrom(channel, 0, input.samples, channel, offset, count);
                    midi.clear();
                    {
                        juce::ScopedNoDenormals noDenormals;
                        plugin->processBlock(block, midi);
                    }
                    ++latencyBlocks;pollLatency(offset+count,"after_process");
                    for (int channel = 0; channel < 2; ++channel)
                        for (int frame = 0; frame < count; ++frame)
                        {
                            const double value = block.getSample(channel, frame);
                            require(std::isfinite(value), "Nonfinite plugin output");
                            peak = std::max(peak, std::abs(value));
                            energy += value * value;
                        }
                    require(writer->writeFromAudioSampleBuffer(block, 0, count), "Cannot write WAV samples");
                    offset += count;
                }
                pollLatency(input.samples.getNumSamples(),"final");
                writer.reset();
                require(temporaryFile.moveFileTo(outputFile), "Cannot finalize WAV output");
                plugin->releaseResources();
                auto record = object();
                set(record, "file", input.path.getFileName());
                set(record, "input", input.path.getFullPathName());
                set(record, "frames", input.samples.getNumSamples());
                set(record, "latency_samples", latency);
                set(record,"final_latency_samples",lastLatency);
                set(record,"latency_query_count",latencyQueries);
                set(record,"latency_process_blocks",latencyBlocks);
                set(record,"latency_warmup_blocks",latencyWarmupBlocks);
                set(record,"latency_event_groups",latencyEvents);
                set(record,"latency_changes",latencyChanges);
                set(record, "peak", peak);
                set(record, "rms", std::sqrt(energy / (2.0 * input.samples.getNumSamples())));
                records.add(record);
            }
            auto manifest = object();
            set(manifest, "plugin", pluginPath);
            set(manifest, "plugin_name", descriptions[0]->name);
            set(manifest, "plugin_version", descriptions[0]->version);
            set(manifest, "host", "JUCE " JUCE_STRINGIFY(JUCE_MAJOR_VERSION) "." JUCE_STRINGIFY(JUCE_MINOR_VERSION) "." JUCE_STRINGIFY(JUCE_BUILDNUMBER));
            set(manifest, "sample_rate", sampleRate);
            set(manifest, "buffer_size", blockSize);
            set(manifest, "warmup_cycles", warmupCycles);
            set(manifest, "normalized_parameters", renderCase.parameters);
            juce::Array<juce::var> eventRecords;
            for (const auto& event : renderCase.events)
            {
                auto record = object();
                set(record, "frame", event.frame);
                set(record, "parameters", event.parameters);
                eventRecords.add(record);
            }
            set(manifest, "automation_events", eventRecords);
            set(manifest, "actual_parameters", actualParameters);
            set(manifest, "latency_compensation", false);
            set(manifest, "files", records);
            require(destination.getChildFile("manifest.json").replaceWithText(juce::JSON::toString(manifest)), "Cannot write manifest");
            std::cout << "Rendered " << destination.getFullPathName() << ": " << records.size() << " probes" << std::endl;
        }
        return 0;
    }
    catch (const std::exception& error)
    {
        std::cerr << "FAIL " << error.what() << '\n';
        return 1;
    }
}
