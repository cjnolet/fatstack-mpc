#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "../plugins/Fatstack/src/Fatstack.cpp"
#include <iostream>
#include <cstring>
#include <memory>
#include <stdexcept>

extern "C" {
void* canonical_create();
void canonical_destroy(void*);
void canonical_prepare(void*, double, int);
void canonical_set(void*, int, float);
void canonical_set_normalised(void*, int, float);
void canonical_reset(void*);
void canonical_process(void*, const float* const*, float* const*, int, int);
}

void require(bool valid, const char* message) {
    if (!valid) throw std::runtime_error(message);
}

void longIdleGainRegression() {
    int cases = 0;
    size_t words = 0;
    for (int rate : {44100, 48000, 96000}) for (int block : {64, 127, 128}) {
        const int prefix = ((rate + 127) / 128) * 128 + 128;
        using Audio = std::array<std::array<float, 257>, 2>;
        auto render = [&](float initialGain) {
            std::unique_ptr<void, decltype(&canonical_destroy)> instance(canonical_create(), canonical_destroy);
            canonical_set(instance.get(), 0, 0);
            canonical_set(instance.get(), 1, 0);
            canonical_set(instance.get(), 2, 0);
            canonical_set_normalised(instance.get(), 3, initialGain);
            canonical_prepare(instance.get(), rate, block);
            canonical_reset(instance.get());
            std::array<std::array<float, 128>, 2> zero{}, discarded{};
            const float* quietInput[] = {zero[0].data(), zero[1].data()};
            float* quietOutput[] = {discarded[0].data(), discarded[1].data()};
            for (int offset = 0; offset < prefix; offset += block)
                canonical_process(instance.get(), quietInput, quietOutput, 2, std::min(block, prefix - offset));
            // Keep the late setter off the 128-frame prefix boundary, before
            // any nonzero input. This is still one continuous long silence.
            canonical_process(instance.get(), quietInput, quietOutput, 2, 1);
            canonical_set_normalised(instance.get(), 3, 0.f); // Exact -36 dB.
            Audio input{}, output{};
            for (int n = 0; n < 257; ++n) {
                // Exact binary fractions: low level, with enough pre-Gain
                // activity to wake the measured input stage in the live chunk.
                input[0][n] = float(16 + n % 7) * (1.f / 65536.f);
                input[1][n] = -float(12 + n % 11) * (1.f / 65536.f);
            }
            for (int offset = 0; offset < 257; offset += block) {
                const float* in[] = {input[0].data() + offset, input[1].data() + offset};
                float* out[] = {output[0].data() + offset, output[1].data() + offset};
                canonical_process(instance.get(), in, out, 2, std::min(block, 257 - offset));
            }
            return output;
        };
        const Audio early = render(0.f), late = render(.5f); // -36 dB versus 0 dB histories.
        bool nonzero = false;
        for (int ch = 0; ch < 2; ++ch) for (int n = 0; n < 257; ++n) {
            require(std::isfinite(early[ch][n]) && std::isfinite(late[ch][n]), "Nonfinite long-idle Gain output");
            nonzero = nonzero || early[ch][n] != 0;
            if (std::memcmp(&early[ch][n], &late[ch][n], sizeof(float)) != 0) {
                uint32_t earlyWord = 0, lateWord = 0;
                std::memcpy(&earlyWord, &early[ch][n], sizeof(float));
                std::memcpy(&lateWord, &late[ch][n], sizeof(float));
                std::cerr << "LONG_IDLE_GAIN_MISMATCH rate=" << rate << " block=" << block
                          << " frame=" << n << " channel=" << ch << " early_word=0x" << std::hex
                          << earlyWord << " late_word=0x" << lateWord << std::dec << '\n';
                require(false, "Long-idle Gain wake must use current Gain before first audio sample");
            }
            ++words;
        }
        require(nonzero, "Long-idle Gain regression rendered only zero audio");
        ++cases;
    }
    std::cout << "PASS " << cases << " public-audio long-idle Gain history cases; " << words
              << " exact Float32 word checks, finite nonzero output, no shift or normalization\n";
}

void shortWakeGainRegression() {
    int cases = 0;
    size_t words = 0;
    for (int rate : {44100, 48000, 96000}) for (int block : {64, 127, 128}) {
        const int prefix = rate / 4;
        using Audio = std::array<std::array<float, 257>, 2>;
        auto render = [&](float initialGain) {
            std::unique_ptr<void, decltype(&canonical_destroy)> instance(canonical_create(), canonical_destroy);
            canonical_set(instance.get(), 0, 0);
            canonical_set(instance.get(), 1, 0);
            canonical_set(instance.get(), 2, 0);
            canonical_set_normalised(instance.get(), 3, initialGain);
            canonical_prepare(instance.get(), rate, block);
            canonical_reset(instance.get());
            std::array<std::array<float, 128>, 2> zero{}, discarded{};
            const float* quietInput[] = {zero[0].data(), zero[1].data()};
            float* quietOutput[] = {discarded[0].data(), discarded[1].data()};
            for (int offset = 0; offset < prefix; offset += block)
                canonical_process(instance.get(), quietInput, quietOutput, 2, std::min(block, prefix - offset));
            // One extra zero frame places the late setter off the prefix boundary.
            // Total initial silence is floor(rate/4)+1, less than one second.
            canonical_process(instance.get(), quietInput, quietOutput, 2, 1);
            canonical_set_normalised(instance.get(), 3, 0.f); // Exact -36 dB.
            Audio input{}, output{};
            for (int n = 0; n < 257; ++n) {
                // Exact binary fractions: low level, with enough pre-Gain
                // activity to wake the measured input stage in the live chunk.
                input[0][n] = float(16 + n % 7) * (1.f / 65536.f);
                input[1][n] = -float(12 + n % 11) * (1.f / 65536.f);
            }
            for (int offset = 0; offset < 257; offset += block) {
                const float* in[] = {input[0].data() + offset, input[1].data() + offset};
                float* out[] = {output[0].data() + offset, output[1].data() + offset};
                canonical_process(instance.get(), in, out, 2, std::min(block, 257 - offset));
            }
            return output;
        };
        const Audio early = render(0.f), late = render(.5f); // -36 dB versus 0 dB histories.
        bool nonzero = false;
        for (int ch = 0; ch < 2; ++ch) for (int n = 0; n < 257; ++n) {
            require(std::isfinite(early[ch][n]) && std::isfinite(late[ch][n]), "Nonfinite short-wake Gain output");
            nonzero = nonzero || early[ch][n] != 0;
            if (std::memcmp(&early[ch][n], &late[ch][n], sizeof(float)) != 0) {
                uint32_t earlyWord = 0, lateWord = 0;
                std::memcpy(&earlyWord, &early[ch][n], sizeof(float));
                std::memcpy(&lateWord, &late[ch][n], sizeof(float));
                std::cerr << "SHORT_WAKE_GAIN_MISMATCH rate=" << rate << " block=" << block
                          << " frame=" << n << " channel=" << ch << " early_word=0x" << std::hex
                          << earlyWord << " late_word=0x" << lateWord << std::dec << '\n';
                require(false, "Short-wake Gain target replay must match its fixed-target initial history");
            }
            ++words;
        }
        require(nonzero, "Short-wake Gain regression rendered only zero audio");
        ++cases;
    }
    std::cout << "PASS " << cases << " public-audio short-wake Gain history cases; " << words
              << " exact Float32 word checks, finite nonzero output, no shift or normalization\n";
}

int main() {
 try {
    double maximum = 0;
    size_t checks = 0;
    int cases = 0;
    for (int rate : {44100, 48000, 96000, 192000, 384000}) for (int channels : {1, 2}) {
        void* canonical = canonical_create();
        FatstackSkin skin;
        require(skin.numParams() == 17, "Skin parameter count changed");
        const char* ids[] = {"output", "fatness", "color", "gain", "oversampling", "auto_gain", "mix",
                             "meter_in_l", "meter_in_r", "meter_out_l", "meter_out_r",
                             "clip_in_l", "clip_in_r", "clip_out_l", "clip_out_r"};
        for (int i = 0; i < 15; ++i) require(skin.param(i).id == ids[i], "Skin parameter order changed");
        require(skin.param(15).id == "ui_oversampling_menu" && !skin.param(15).automatable,
                "Appended popup state identity/automation changed");
        require(skin.param(16).id == "ui_mix_popup" && !skin.param(16).automatable,
                "Appended Mix popup identity/automation changed");
        require(skin.param(0).min == -24 && skin.param(0).max == 12, "Skin Output range changed");
        require(skin.param(3).min == -36 && skin.param(3).max == 36, "Gain range differs from reference range");
        skin.set(0, 0); skin.set(4, 0); skin.set(5, 0); skin.set(6, 100);
        canonical_set(canonical, 0, 0);
        canonical_prepare(canonical, rate, 512); skin.prepare(rate, 512);
        require(skin.info().latencySamples == 32, "Wrapper latency changed");
        const int total = rate + 53;
        const std::array<int, 6> events = {17, 257, rate / 5 + 11, rate * 2 / 5 + 29, rate * 3 / 5 + 7, rate * 4 / 5 + 23};
        const float values[][3] = {{100, 0, 0}, {13.25f, 6.75f, -9}, {37.3f, 43.1f, 9},
                                  {82.75f, 91.3f, -24}, {0, 100, 0}, {53.5f, 22.5f, 3}};
        const float gainNormalised[] = {0.f, std::nextafter(.317f,0.f), .9082025289535522f, 1.f, std::nextafter(.5f,0.f), .071f};
        const int blocks[] = {1, 17, 32, 128, 157, 512, 31};
        std::array<std::array<float, 512>, 2> input{}, copied{}, reference{}, separate{};
        std::array<std::array<float, 32>, 2> delayed{};
        size_t cursor = 0, event = 0, block = 0;
        uint32_t random = 123456789;
        for (int offset = 0; offset < total;) {
            if (event < events.size() && offset == events[event]) {
                for (int i = 0; i < 2; ++i) {
                    skin.set(i + 1, values[event][i]);
                    canonical_set(canonical, i + 1, values[event][i]);
                }
                skin.setNormalised(3, gainNormalised[event]);
                canonical_set_normalised(canonical, 3, gainNormalised[event]);
                if (event == 4) {
                    skin.reset(); canonical_reset(canonical);
                    for (auto& channel : delayed) channel.fill(0);
                    cursor = 0;
                }
                ++event;
            }
            int count = std::min(blocks[block++ % 7], total - offset);
            if (event < events.size()) count = std::min(count, events[event] - offset);
            for (int n = 0; n < count; ++n) {
                const double time = double(offset + n) / rate;
                random = random * 1664525u + 1013904223u;
                const double noise = (double(random) / 4294967295. - .5) * .11;
                input[0][n] = offset + n < 23 ? 0 : float(.19 * std::sin(2 * pi * 997 * time) + noise);
                input[1][n] = offset + n < 23 ? 0 : float(.13 * std::cos(2 * pi * 311 * time) - .7 * noise);
                copied[0][n] = input[0][n]; copied[1][n] = input[1][n];
            }
            const float* ins[] = {input[0].data(), input[1].data()};
            float* refs[] = {reference[0].data(), reference[1].data()};
            canonical_process(canonical, ins, refs, channels, count);
            const bool alias = block % 2 != 0;
            const float* skinInputs[] = {copied[0].data(), copied[1].data()};
            float* outs[] = {alias ? copied[0].data() : separate[0].data(),
                             alias ? copied[1].data() : separate[1].data()};
            mpc::ProcessContext context;
            context.inputs = skinInputs; context.outputs = outs;
            context.numInputs = context.numOutputs = channels; context.numFrames = count;
            skin.process(context);
            for (int n = 0; n < count; ++n) {
                for (int channel = 0; channel < channels; ++channel) {
                    const float expected = delayed[channel][cursor % 32];
                    delayed[channel][cursor % 32] = reference[channel][n];
                    const double error = std::abs(double(outs[channel][n]) - expected);
                    maximum = std::max(maximum, error); ++checks;
                    require(std::isfinite(outs[channel][n]), "Nonfinite parity output");
                    require(error <= 1e-7, "1x/AGC-off/Mix100 wrapper differs from canonical core beyond its 32-frame delay");
                }
                ++cursor;
            }
            offset += count;
        }
        canonical_destroy(canonical); ++cases;
    }
    std::cout << "PASS " << cases << " canonical/wrapper parity cases: mono/stereo, 44.1/48/96/192/384 kHz, "
                 "variable blocks, off-grid control steps, resets, in-place/out-of-place; "
              << checks << " sample checks; max error " << maximum << "; known 32-frame delay only\n";
    for (int rate : {96000, 192000, 384000}) {
        FatstackSkin skin;
        skin.set(4, 3); skin.set(5, 0); skin.set(6, 100); skin.set(1, 80); skin.set(2, 60);
        skin.prepare(rate, 512);
        std::array<std::array<float, 512>, 2> audio{};
        const float* input[] = {audio[0].data(), audio[1].data()};
        float* output[] = {audio[0].data(), audio[1].data()};
        for (int pass = 0; pass < 30; ++pass) {
            for (int n = 0; n < 512; ++n) audio[0][n] = audio[1][n] = float(.2 * std::sin(.13 * (pass * 512 + n)));
            mpc::ProcessContext context;
            context.inputs = input; context.outputs = output; context.numInputs = context.numOutputs = 2;
            context.numFrames = 512; skin.process(context);
            for (auto& channel : audio) for (float sample : channel) require(std::isfinite(sample), "Nonfinite high-rate8x output");
        }
    }
    std::cout << "PASS 8x at 96/192/384 kHz host rates (0.768/1.536/3.072 MHz processing), finite output\n";
    longIdleGainRegression();
    shortWakeGainRegression();
    return 0;
 } catch (const std::exception& error) { std::cerr << "FAIL " << error.what() << '\n'; return 1; }
}
