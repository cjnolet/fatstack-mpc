// Source-prepared actual-ABI callback benchmark. No model/helper substitution.
#include "mpc_vst2_abi.h"
#include <algorithm>
#include <array>
#include <atomic>
#include <cerrno>
#include <cfenv>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <dlfcn.h>
#include <exception>
#include <fcntl.h>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unistd.h>
#include <utility>
#include <vector>

namespace {
using Clock = std::chrono::steady_clock;
struct Config {
    std::string plugin, profile, phase, outputPrefix;
    int rate = 0, factor = 0, block = 0, repeat = -1;
};
struct TimedCall { const char* phase; int index, frames; int64_t duration; };
struct Host {
    VstTimeInfo time{};
    int rate = 0, announcedBlock = 128;
    std::atomic<uint64_t> calls{0}, automate{0}, display{0}, needIdle{0};
};
Host host;
static_assert(std::atomic<uint64_t>::is_always_lock_free, "Host callback counters must not lock");

void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}
std::string quoted(const std::string& value) {
    std::ostringstream out; out << '"';
    for (unsigned char ch : value) {
        if (ch == '"' || ch == '\\') out << '\\' << char(ch);
        else if (ch < 32) out << "\\u" << std::hex << std::setfill('0') << std::setw(4) << unsigned(ch) << std::dec;
        else out << char(ch);
    }
    out << '"'; return out.str();
}
std::string hex64(uint64_t value) {
    std::ostringstream out; out << std::hex << std::setfill('0') << std::setw(16) << value;
    return out.str();
}
std::string hex32(float value) {
    uint32_t word = 0; std::memcpy(&word, &value, sizeof word);
    std::ostringstream out; out << "0x" << std::hex << std::setfill('0') << std::setw(8) << word;
    return out.str();
}
int integer(const std::string& value) {
    size_t used = 0; const int answer = std::stoi(value, &used);
    require(used == value.size(), "Invalid integer argument"); return answer;
}
Config arguments(int argc, char** argv) {
    Config c; std::vector<std::string> seen;
    for (int n = 1; n < argc; n += 2) {
        require(n + 1 < argc, "Every option requires one value");
        const std::string key(argv[n]), value(argv[n + 1]);
        require(std::find(seen.begin(), seen.end(), key) == seen.end(), "Duplicate option");
        seen.push_back(key);
        if (key == "--plugin") c.plugin = value;
        else if (key == "--profile") c.profile = value;
        else if (key == "--rate") c.rate = integer(value);
        else if (key == "--factor") c.factor = integer(value);
        else if (key == "--block") c.block = integer(value);
        else if (key == "--repeat") c.repeat = integer(value);
        else if (key == "--phase") c.phase = value;
        else if (key == "--output-prefix") c.outputPrefix = value;
        else throw std::runtime_error("Unknown option: " + key);
    }
    require(!c.plugin.empty() && c.plugin[0] == '/', "--plugin must be absolute");
    require(!c.outputPrefix.empty() && c.outputPrefix[0] == '/', "--output-prefix must be absolute");
    require(c.profile == "raw" || c.profile == "wrapper", "Invalid profile");
    require(c.rate >= 8000 && c.rate <= 384000, "Rate outside unchanged raw/host cap");
    require(c.factor == 1 || c.factor == 2 || c.factor == 4 || c.factor == 8, "Invalid factor");
    require(c.profile == "wrapper" || c.factor == 1, "Raw profile has no oversampling wrapper");
    require(c.block == 32 || c.block == 128, "Invalid actual callback count");
    require(c.repeat >= 0 && c.repeat < 7, "Repeat must be0..6");
    require(c.phase == "primary" || c.phase == "expired" || c.phase == "crossfade", "Invalid phase");
    require(c.phase == "primary" || (c.profile == "wrapper" && c.rate == 44100 && c.factor == 4 && c.block == 128),
            "Extra phases are restricted to wrapper44.1k/4x/B128");
    return c;
}

VstIntPtr callback(AEffect*, VstInt32 opcode, VstInt32, VstIntPtr, void* ptr, float) {
    host.calls.fetch_add(1, std::memory_order_relaxed);
    switch (opcode) {
        case audioMasterVersion: return 2400;
        case audioMasterGetSampleRate: return host.rate;
        case audioMasterGetBlockSize: return host.announcedBlock;
        case audioMasterGetTime: return reinterpret_cast<VstIntPtr>(&host.time);
        case audioMasterAutomate: host.automate.fetch_add(1, std::memory_order_relaxed); return 0;
        case audioMasterUpdateDisplay: host.display.fetch_add(1, std::memory_order_relaxed); return 0;
        case audioMasterNeedIdle_Deprecated: host.needIdle.fetch_add(1, std::memory_order_relaxed); return 1;
        case audioMasterGetCurrentProcessLevel: return 2; // Realtime audio callback.
        case audioMasterCanDo:
            return ptr && (std::strcmp(static_cast<const char*>(ptr), "sendVstTimeInfo") == 0
                           || std::strcmp(static_cast<const char*>(ptr), "sendVstEvents") == 0
                           || std::strcmp(static_cast<const char*>(ptr), "sendVstMidiEvent") == 0);
        default: return 0;
    }
}

void writeBytes(int fd, const char* bytes, size_t size) {
    while (size) {
        const auto count = ::write(fd, bytes, size);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) throw std::runtime_error("Output write failed");
        bytes += count; size -= static_cast<size_t>(count);
    }
}
void initialMetadata(const std::string& path, const std::string& text) {
    const int fd = ::open(path.c_str(), O_WRONLY | O_CREAT | O_EXCL, 0600);
    require(fd >= 0, "Metadata output exists or cannot be created");
    try { writeBytes(fd, text.data(), text.size()); }
    catch (...) { ::close(fd); throw; }
    require(::close(fd) == 0, "Metadata close failed");
}
void finalMetadata(const std::string& path, const std::string& text) {
    const std::string temporary = path + ".final.tmp";
    initialMetadata(temporary, text);
    require(::rename(temporary.c_str(), path.c_str()) == 0, "Atomic metadata replacement failed");
}

class Run {
public:
    explicit Run(Config selected) : c(std::move(selected)) {
        durations.reserve(40); overhead.reserve(33); initialWords.reserve(17);
        prefixFrames = uint64_t(c.block) * ((uint64_t(c.rate) * 3u) / (uint64_t(c.block) * 4u));
    }
    ~Run() { closePlugin(); if (audioFd >= 0) ::close(audioFd); }
    void openAudio() {
        const uint16_t little = 1;
        require(*reinterpret_cast<const uint8_t*>(&little) == 1, "Benchmark requires little-endian Float32 host");
        static_assert(sizeof(float) == 4, "Float32 output required");
        audioFd = ::open(audioPath().c_str(), O_WRONLY | O_CREAT | O_EXCL, 0600);
        require(audioFd >= 0, "Audio output exists or cannot be created");
    }
    void openPlugin() {
        captureInitialFP();
        host.rate = c.rate; host.announcedBlock = std::max(128, c.block);
        host.time.sampleRate = c.rate; host.time.tempo = 120;
        host.time.timeSigNumerator = host.time.timeSigDenominator = 4;
        host.time.flags = kVstTransportPlaying | kVstTempoValid | kVstTimeSigValid | kVstPpqPosValid;
        library = ::dlopen(c.plugin.c_str(), RTLD_NOW | RTLD_LOCAL);
        if (!library) { const char* error = ::dlerror(); throw std::runtime_error(error ? error : "dlopen failed"); }
        using Entry = AEffect*(*)(audioMasterCallback);
        auto entry = reinterpret_cast<Entry>(::dlsym(library, "VSTPluginMain"));
        require(entry, "VSTPluginMain missing");
        witnessReport = reinterpret_cast<const char*(*)()>(::dlsym(library, "fatstack_perf_witness_report"));
        auto witnessReset = reinterpret_cast<void(*)()>(::dlsym(library, "fatstack_perf_witness_reset"));
        require(bool(witnessReport) == bool(witnessReset), "Incomplete witness export pair");
        if (witnessReset) witnessReset(); // Instrument counters only; before lifecycle/history.
        effect = entry(callback);
        require(effect && effect->magic == kEffectMagic && effect->dispatcher && effect->processReplacing
                && effect->setParameter && effect->getParameter, "Invalid plugin ABI");
        require(effect->numInputs == 2 && effect->numOutputs == 2, "Stereo effect ABI changed");
        require(effect->numParams == (c.profile == "wrapper" ? 17 : 4), "Parameter count changed");
        parameterCount = effect->numParams; latency = effect->initialDelay;
        require(latency == (c.profile == "wrapper" ? 32 : 0), "Declared latency changed");
        effect->dispatcher(effect, effOpen, 0, 0, nullptr, 0);
        // Leave Output at its exact constructor0dB anchor. No preset/chunk load.
        effect->setParameter(effect, 1, 1.f);   // Fatness100%.
        effect->setParameter(effect, 2, .25f); // Color25%.
        effect->setParameter(effect, 3, 0.f);  // Gain-36dB.
        if (c.profile == "wrapper") {
            const int mode = c.factor == 1 ? 0 : c.factor == 2 ? 1 : c.factor == 4 ? 2 : 3;
            effect->setParameter(effect, 4, float(mode) / 3.f);
            effect->setParameter(effect, 5, 0.f); // Auto GainOff.
            effect->setParameter(effect, 6, 1.f); // Mix100%.
        }
        effect->dispatcher(effect, effSetSampleRate, 0, 0, nullptr, float(c.rate));
        effect->dispatcher(effect, effSetBlockSize, 0, host.announcedBlock, nullptr, 0);
        effect->dispatcher(effect, effMainsChanged, 0, 1, nullptr, 0); // prepare/reset outside clock.
        effect->dispatcher(effect, effStartProcess, 0, 0, nullptr, 0);
        for (int n = 0; n < parameterCount; ++n) initialWords.push_back(hex32(effect->getParameter(effect, n)));
        require(effect->getParameter(effect, 1) == 1.f && effect->getParameter(effect, 2) == .25f
                && effect->getParameter(effect, 3) == 0.f, "Requested controls not retained");
        if (c.profile == "wrapper") require(effect->getParameter(effect, 5) == 0.f
                                              && effect->getParameter(effect, 6) == 1.f, "Wrapper defaults not retained");
        for (int n = 0; n < 33; ++n) {
            const auto a = Clock::now(); const auto b = Clock::now();
            overhead.push_back(std::chrono::duration_cast<std::chrono::nanoseconds>(b-a).count());
        }
    }
    void execute() {
        for (uint64_t n = 0; n < prefixFrames; n += uint64_t(c.block)) invoke(false, false, "prefix", int(n / c.block));
        if (c.phase == "primary") {
            for (int n = 0; n < 33; ++n) invoke(true, true, n ? "active" : "first_hot", n);
        } else {
            for (int n = 0; n < 33; ++n) invoke(true, false, "prelude_hot", n);
            if (c.phase == "expired") {
                silenceFrames = ((uint64_t(c.rate) * 2u + uint64_t(c.block) - 1u) / uint64_t(c.block)) * uint64_t(c.block);
                for (uint64_t n = 0; n < silenceFrames; n += uint64_t(c.block)) invoke(false, false, "expiry_silence", int(n / c.block));
                invoke(true, true, "expired_wake", 0);
            } else {
                effect->setParameter(effect, 4, 1.f); //4x->8x, outside clock; no injected state.
                require(effect->getParameter(effect, 4) == 1.f, "Crossfade mode write not retained");
                for (int n = 0; n < 4; ++n) invoke(true, true, "crossfade", n);
                invoke(true, true, "after_crossfade", 4);
            }
        }
    }
    void captureWitness() {
        if (witnessReport) {
            const char* text = witnessReport();
            require(text && *text, "Witness report is empty");
            witness.assign(text); // Formatter and allocation occur outside callback timer.
        }
    }
    void captureFinalFP() {
        roundingAfter = std::fegetround();
        require(fpSupported(), "Unsupported host: FP provenance requires native macOS ARM64");
        fpcrAfter = readFPCR(); fpAfterCaptured = true;
        require(fpBeforeCaptured, "Initial host FP state was not captured");
        require(roundingAfter == FE_TONEAREST && ((fpcrAfter >> 22) & 3u) == 0,
                "Final host rounding mode is not nearest-even");
        require(roundingBefore == roundingAfter && fpcrBefore == fpcrAfter,
                "Host FPCR controls or rounding mode changed during plugin lifecycle/processing");
        fpStateUnchanged = true;
    }
    bool closePlugin() noexcept {
        bool ok = true;
        if (effect) {
            try { effect->dispatcher(effect, effStopProcess, 0, 0, nullptr, 0); } catch (...) { ok = false; }
            try { effect->dispatcher(effect, effMainsChanged, 0, 0, nullptr, 0); } catch (...) { ok = false; }
            auto* closing = effect; effect = nullptr;
            try { closing->dispatcher(closing, effClose, 0, 0, nullptr, 0); } catch (...) { ok = false; }
        }
        witnessReport = nullptr;
        if (library) { if (::dlclose(library) != 0) ok = false; library = nullptr; }
        return ok;
    }
    std::string audioPath() const { return c.outputPrefix + ".f32le"; }
    std::string json(bool success, const std::string& error, const char* status) const {
        std::ostringstream out;
        out << "{\n\"success\":" << (success ? "true" : "false") << ",\"error\":" << (error.empty() ? "null" : quoted(error))
            << ",\"status\":" << quoted(status) << ",\"plugin\":" << quoted(c.plugin)
            << ",\"profile\":" << quoted(c.profile) << ",\"rate\":" << c.rate << ",\"factor\":" << c.factor
            << ",\"block\":" << c.block << ",\"repeat\":" << c.repeat << ",\"phase\":" << quoted(c.phase)
            << ",\"announced_max_block\":" << std::max(128, c.block) << ",\"prefix_frames\":" << prefixFrames
            << ",\"expiry_silence_frames\":" << silenceFrames << ",\"total_output_frames\":" << audioBytes / 8u
            << ",\"audio_bytes\":" << audioBytes << ",\"all_output_finite\":" << (allFinite ? "true" : "false")
            << ",\"audio_file\":" << quoted(audioPath()) << ",\"audio_format\":\"interleaved stereo Float32 little-endian\""
            << ",\"audio_fnv1a64\":" << quoted(hex64(checksum)) << ",\"parameter_count\":" << parameterCount
            << ",\"declared_latency_frames\":" << latency << ",\"initial_parameter_words\":[";
        for (size_t n = 0; n < initialWords.size(); ++n) { if (n) out << ','; out << quoted(initialWords[n]); }
        out << "],\"timed_calls\":[";
        for (size_t n = 0; n < durations.size(); ++n) {
            if (n) out << ',';
            const auto& row = durations[n];
            out << "{\"phase\":" << quoted(row.phase) << ",\"index\":" << row.index << ",\"frames\":" << row.frames
                << ",\"duration_ns\":" << row.duration << '}';
        }
        out << "],\"overhead_ns\":[";
        for (size_t n = 0; n < overhead.size(); ++n) { if (n) out << ','; out << overhead[n]; }
        out << "],\"fp_provenance_supported\":" << (fpSupported() ? "true" : "false")
            << ",\"fpcr_before\":" << (fpBeforeCaptured ? std::to_string(fpcrBefore) : "null")
            << ",\"fpcr_after\":" << (fpAfterCaptured ? std::to_string(fpcrAfter) : "null")
            << ",\"rounding_before\":" << (roundingBefore >= 0 ? std::to_string(roundingBefore) : "null")
            << ",\"rounding_after\":" << (roundingAfter >= 0 ? std::to_string(roundingAfter) : "null")
            << ",\"fp_state_unchanged\":" << (fpStateUnchanged ? "true" : "false")
            << ",\"fp_scope\":\"Host FPCR/read-only fenv before plugin open and after cleanup; SDK controls in-callback denormals; FPSR exception flags are not compared\""
            << ",\"clock\":\"std::chrono::steady_clock, complete actual processReplacing call; no subtraction\""
            << ",\"host_callbacks\":" << host.calls.load(std::memory_order_relaxed)
            << ",\"host_automate_callbacks\":" << host.automate.load(std::memory_order_relaxed)
            << ",\"host_display_callbacks\":" << host.display.load(std::memory_order_relaxed)
            << ",\"host_need_idle_callbacks\":" << host.needIdle.load(std::memory_order_relaxed)
            << ",\"witness_report\":" << (witness.empty() ? "null" : witness)
            << ",\"capture_contract\":\"All completed prefix/prelude/silence/timed blocks retained. A crash/SIGKILL may leave running metadata and only completed output bytes; runner exit status is mandatory.\"\n}\n";
        return out.str();
    }
private:
    static constexpr bool fpSupported() {
#if defined(__APPLE__) && (defined(__aarch64__) || defined(__arm64__))
        return true;
#else
        return false;
#endif
    }
    static uint64_t readFPCR() {
#if defined(__APPLE__) && (defined(__aarch64__) || defined(__arm64__))
        uint64_t value = 0;
        __asm__ __volatile__("mrs %0, fpcr" : "=r"(value));
        return value;
#else
        return 0; // Never admitted as real FPCR metadata on an unsupported host.
#endif
    }
    void captureInitialFP() {
        roundingBefore = std::fegetround();
        require(fpSupported(), "Unsupported host: FP provenance requires native macOS ARM64");
        fpcrBefore = readFPCR(); fpBeforeCaptured = true;
        require(roundingBefore == FE_TONEAREST && ((fpcrBefore >> 22) & 3u) == 0,
                "Initial host rounding mode is not nearest-even");
    }
    void appendAudio() {
        std::array<float, 256> interleaved{};
        bool finite = true;
        for (int n = 0; n < c.block; ++n) {
            interleaved[size_t(2*n)] = left[size_t(n)];
            interleaved[size_t(2*n+1)] = right[size_t(n)];
            finite = finite && std::isfinite(left[size_t(n)]) && std::isfinite(right[size_t(n)]);
        }
        allFinite = allFinite && finite;
        const auto* bytes = reinterpret_cast<const unsigned char*>(interleaved.data());
        size_t remaining = size_t(c.block) * 2u * sizeof(float);
        while (remaining) {
            const auto count = ::write(audioFd, bytes, remaining);
            if (count < 0 && errno == EINTR) continue;
            if (count <= 0) throw std::runtime_error("Audio output write failed; partial file retained");
            for (ssize_t i = 0; i < count; ++i) { checksum ^= bytes[i]; checksum *= 1099511628211ull; }
            bytes += count; remaining -= size_t(count); audioBytes += uint64_t(count);
        }
        require(finite, "Nonfinite output; complete failing block retained");
    }
    void invoke(bool active, bool timed, const char* phase, int index) {
        static constexpr float l[] = {.25f, .25f, -.25f, -.25f};
        static constexpr float r[] = {.1875f, -.1875f, .1875f, -.1875f};
        for (int n = 0; n < c.block; ++n) {
            left[size_t(n)] = active ? l[(hotFrames + uint64_t(n)) & 3u] : 0.f;
            right[size_t(n)] = active ? r[(hotFrames + uint64_t(n)) & 3u] : 0.f;
        }
        host.time.samplePos = double(processedFrames);
        host.time.ppqPos = 2. * host.time.samplePos / double(c.rate);
        float* buffers[] = {left.data(), right.data()};
        std::exception_ptr thrown;
        Clock::time_point begin{}, end{};
        if (timed) begin = Clock::now();
        try { effect->processReplacing(effect, buffers, buffers, c.block); }
        catch (...) { thrown = std::current_exception(); }
        if (timed) end = Clock::now();
        // All container work, output copies/checksums/validation and I/O are outside the interval.
        if (timed) durations.push_back({phase, index, c.block,
            std::chrono::duration_cast<std::chrono::nanoseconds>(end-begin).count()});
        processedFrames += uint64_t(c.block);
        if (active) hotFrames += uint64_t(c.block);
        appendAudio();
        if (thrown) std::rethrow_exception(thrown);
    }
    Config c;
    void* library = nullptr;
    AEffect* effect = nullptr;
    const char*(*witnessReport)() = nullptr;
    int audioFd = -1, parameterCount = 0, latency = 0;
    uint64_t prefixFrames = 0, silenceFrames = 0, processedFrames = 0, hotFrames = 0, audioBytes = 0;
    uint64_t checksum = 14695981039346656037ull;
    uint64_t fpcrBefore = 0, fpcrAfter = 0;
    int roundingBefore = -1, roundingAfter = -1;
    bool fpBeforeCaptured = false, fpAfterCaptured = false, fpStateUnchanged = false;
    bool allFinite = true;
    std::array<float, 128> left{}, right{};
    std::vector<TimedCall> durations;
    std::vector<int64_t> overhead;
    std::vector<std::string> initialWords;
    std::string witness;
};
}

int main(int argc, char** argv) {
    try {
        const Config config = arguments(argc, argv);
        Run run(config);
        run.openAudio();
        const std::string jsonPath = config.outputPrefix + ".json";
        initialMetadata(jsonPath, run.json(false, "", "running"));
        bool success = false; std::string error;
        try {
            run.openPlugin(); run.execute(); run.captureWitness();
            require(run.closePlugin(), "Plugin cleanup failed");
            success = true;
        } catch (const std::exception& exception) {
            error = exception.what();
            try { run.captureWitness(); } catch (...) {}
            run.closePlugin();
        } catch (...) {
            error = "Unknown exception; completed audio retained";
            try { run.captureWitness(); } catch (...) {}
            run.closePlugin();
        }
        try { run.captureFinalFP(); }
        catch (const std::exception& exception) {
            success = false;
            if (error != exception.what()) {
                if (!error.empty()) error += "; ";
                error += exception.what();
            }
        }
        const std::string metadata = run.json(success, error, success ? "complete" : "failed");
        finalMetadata(jsonPath, metadata);
        std::cout << metadata;
        if (!success) std::cerr << "Benchmark failed: " << error << '\n';
        return success ? 0 : 1;
    } catch (const std::exception& exception) {
        // Invalid CLI/output paths can prevent a file; stdout/stderr still carry failure metadata.
        std::cout << "{\"success\":false,\"error\":" << quoted(exception.what()) << "}\n";
        std::cerr << "Benchmark setup failed: " << exception.what() << '\n';
        return 1;
    }
}
