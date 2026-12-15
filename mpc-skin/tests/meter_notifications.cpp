#include "mpc_vst2_abi.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <dlfcn.h>
#include <iostream>
#include <string>
#include <stdexcept>
#include <vector>

// Model a host that keeps a cached UI value and updates it only when notified.
// This catches the hardware regression that ordinary getParameter tests miss.
struct Host {
    std::array<float, 8> cached{};
    std::array<std::vector<int>, 8> ticks;
    int frames = 0, unexpected = 0;
    bool invalid = false;
};
static Host* active = nullptr;
static VstIntPtr callback(AEffect*, VstInt32 opcode, VstInt32 index, VstIntPtr, void*, float value) {
    if (opcode == audioMasterVersion) return 2400;
    if (opcode == audioMasterAutomate && active) {
        if (index < 7 || index > 14) { ++active->unexpected; return 0; }
        active->invalid |= !std::isfinite(value) || value < 0 || value > 1;
        active->cached[static_cast<size_t>(index - 7)] = value;
        active->ticks[static_cast<size_t>(index - 7)].push_back(active->frames);
    }
    return 0;
}
static void require(bool ok, const char* text) { if (!ok) throw std::runtime_error(text); }
int main(int argc, char** argv) {
    try {
        require(argc == 2 || argc == 3, "Expected native plugin path and optional previous-version path");
        void* library = dlopen(argv[1], RTLD_NOW | RTLD_LOCAL);
        require(library != nullptr, "Plugin could not be loaded");
        using Entry = AEffect* (*)(audioMasterCallback);
        auto entry = reinterpret_cast<Entry>(dlsym(library, "VSTPluginMain"));
        require(entry != nullptr, "VSTPluginMain missing");
        if (argc == 3) {
            void* legacyLibrary = dlopen(argv[2], RTLD_NOW | RTLD_LOCAL);
            require(legacyLibrary != nullptr, "Previous-version library could not be loaded");
            auto legacyEntry = reinterpret_cast<Entry>(dlsym(legacyLibrary, "VSTPluginMain"));
            require(legacyEntry != nullptr, "Previous-version entry missing");
            for (float db : {-24.f, -12.f, 0.f, 6.f}) {
                AEffect* oldEffect = legacyEntry(callback);
                oldEffect->dispatcher(oldEffect, effOpen, 0, 0, nullptr, 0);
                oldEffect->setParameter(oldEffect, 0, (db + 24) / 30);
                void* bytes = nullptr;
                const auto size = oldEffect->dispatcher(oldEffect, effGetChunk, 0, 0, &bytes, 0);
                require(size > 0 && bytes != nullptr, "Previous-version chunk was not saved");
                AEffect* newEffect = entry(callback);
                newEffect->dispatcher(newEffect, effOpen, 0, 0, nullptr, 0);
                newEffect->dispatcher(newEffect, effSetChunk, 0, size, bytes, 0);
                require(std::abs(newEffect->getParameter(newEffect, 0) - (db + 24) / 36) < 1e-6,
                        "Expanded Output range changed an existing project's dB setting");
                require(newEffect->getParameter(newEffect, 5) == 1,
                        "New Auto Gain default overwrote an existing project's saved On setting");
                newEffect->dispatcher(newEffect, effClose, 0, 0, nullptr, 0);
                oldEffect->dispatcher(oldEffect, effClose, 0, 0, nullptr, 0);
            }
            dlclose(legacyLibrary);
            std::cout << "PASS four actual v0.2.3 state chunks preserve Output dB with the expanded range\n";
        }
        double largestGapMs = 0;
        int cases = 0;
        for (int rate : {44100, 48000, 96000}) for (int block : {32, 128, 512}) {
            Host host;
            active = &host;
            AEffect* effect = entry(callback);
            require(effect != nullptr && effect->numParams == 15, "Plugin identity changed");
            effect->dispatcher(effect, effOpen, 0, 0, nullptr, 0);
            effect->dispatcher(effect, effSetSampleRate, 0, 0, nullptr, float(rate));
            effect->dispatcher(effect, effSetBlockSize, 0, block, nullptr, 0);
            effect->dispatcher(effect, effMainsChanged, 0, 1, nullptr, 0);
            for (int i = 0; i < 7; ++i)
                require(effect->dispatcher(effect, effCanBeAutomated, i, 0, nullptr, 0) == 1,
                        "User control is not advertised as editable/automatable");
            for (int mode = 0; mode < 4; ++mode) {
                effect->setParameter(effect, 4, float(mode) / 3);
                char display[64]{};
                effect->dispatcher(effect, effGetParamDisplay, 4, 0, display, 0);
                const std::string expected = std::to_string(1 << mode) + "x";
                require(display == expected, "Oversampling button value selects the wrong mode");
            }
            effect->setParameter(effect, 4, 2.f / 3);
            for (int i = 7; i < 15; ++i)
                require(effect->dispatcher(effect, effCanBeAutomated, i, 0, nullptr, 0) == 0,
                        "Live meter became automatable");
            std::array<std::vector<float>, 2> input, output;
            for (auto& c : input) c.resize(static_cast<size_t>(block));
            for (auto& c : output) c.resize(static_cast<size_t>(block));
            float* ins[] = {input[0].data(), input[1].data()};
            float* outs[] = {output[0].data(), output[1].data()};
            const int total = rate * 3;
            bool sawInput = false, sawOutput = false;
            for (int offset = 0; offset < total; offset += block) {
                const int count = std::min(block, total - offset);
                for (int n = 0; n < count; ++n) {
                    const float sample = offset + n < rate / 2
                        ? float(.5 * std::sin(6.283185307179586 * 997 * (offset + n) / rate)) : 0;
                    input[0][static_cast<size_t>(n)] = sample;
                    input[1][static_cast<size_t>(n)] = sample * .5f;
                }
                host.frames += count;
                effect->processReplacing(effect, ins, outs, count);
                sawInput |= host.cached[0] > .8f && host.cached[1] > .7f;
                sawOutput |= host.cached[2] > .5f && host.cached[3] > .4f;
            }
            require(!host.invalid && host.unexpected == 0, "Invalid or unrelated host notification");
            require(sawInput && sawOutput, "Cached UI meters did not respond to audio");
            for (int i = 0; i < 4; ++i) {
                const auto& ticks = host.ticks[static_cast<size_t>(i)];
                require(ticks.size() >= 89 && ticks.size() <= 92, "Meter cadence is not 30 Hz");
                require(host.cached[static_cast<size_t>(i)] == 0, "Cached meter did not decay to silence");
                for (size_t n = 1; n < ticks.size(); ++n) {
                    const int gap = ticks[n] - ticks[n - 1];
                    require(gap <= int(std::lround(rate / 30.0)) + block, "Stale cached meter value");
                    require(gap >= int(std::lround(rate / 30.0)) - block, "Excessive meter callbacks");
                    largestGapMs = std::max(largestGapMs, 1000.0 * gap / rate);
                }
            }
            effect->dispatcher(effect, effMainsChanged, 0, 0, nullptr, 0);
            effect->dispatcher(effect, effClose, 0, 0, nullptr, 0);
            active = nullptr;
            ++cases;
        }
        dlclose(library);
        std::cout << "PASS " << cases << " cached-host cases: 30 Hz notifications, four responsive meters, silence release, no control automation; largest gap " << largestGapMs << " ms\n";
        return 0;
    } catch (const std::exception& e) { std::cerr << "FAIL " << e.what() << '\n'; return 1; }
}
