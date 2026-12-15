#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "../plugins/Fatstack/src/Fatstack.cpp"
#include <iostream>
#include <stdexcept>

struct Result { double on = 0, off = 0, dry = 0; };
Result measure(int kind, double frequency, double amplitude, int rate, int mode) {
    FatstackSkin on, off;
    on.set(5, 1); // Exercise compensation explicitly; factory defaults are Off.
    for (auto* p : {&on, &off}) {
        p->set(1, 70); p->set(2, 50); p->set(4, float(mode));
        p->prepare(rate, 128);
    }
    off.set(5, 0); off.reset();
    std::array<float, 128> left{}, right{}, a{}, b{}, unused{};
    const float* input[] = {left.data(), right.data()};
    float* outOn[] = {a.data(), unused.data()};
    float* outOff[] = {b.data(), unused.data()};
    Result r;
    uint32_t seed = 1234567;
    double noise = 0;
    for (int offset = 0; offset < rate * 6; offset += 128) {
        const int count = std::min(128, rate * 6 - offset);
        for (int n = 0; n < count; ++n) {
            const double time = double(offset + n) / rate;
            double value = std::sin(2 * pi * frequency * time);
            if (kind == 1) {
                seed = seed * 1664525u + 1013904223u;
                const double white = double(seed) / 2147483648.0 - 1;
                noise = .97 * noise + .03 * white;
                value = 2 * noise + .1 * white;
            }
            if (kind == 2) {
                const double beat = std::fmod(time, .5);
                value = std::exp(-25 * beat) * std::sin(2 * pi * (55 * time + .025 * (1 - std::exp(-60 * beat))))
                    + .15 * std::exp(-80 * beat) * std::sin(2 * pi * 7000 * time);
            }
            left[static_cast<size_t>(n)] = right[static_cast<size_t>(n)] = float(amplitude * value);
        }
        mpc::ProcessContext c;
        c.inputs = input; c.numInputs = c.numOutputs = 2; c.numFrames = count;
        c.outputs = outOn; on.process(c);
        c.outputs = outOff; off.process(c);
        if (offset >= rate * 3) for (int n = 0; n < count; ++n) {
            const auto i = static_cast<size_t>(n);
            if (!std::isfinite(a[i]) || !std::isfinite(b[i])) throw std::runtime_error("Nonfinite Auto Gain output");
            r.on += double(a[i]) * a[i]; r.off += double(b[i]) * b[i];
            r.dry += double(left[i]) * left[i];
        }
    }
    return r;
}
int main() {
    try {
        double worstTone = 0, worstNoise = 0, worstDrum = 0;
        int cases = 0;
        for (int rate : {44100, 48000, 96000}) {
            for (double hz : {31.5, 63., 125., 250., 500., 1000., 2000., 4000., 8000., 16000.}) {
                const auto r = measure(0, hz, .2, rate, 2);
                const double error = 10 * std::log10(r.on / r.dry);
                worstTone = std::max(worstTone, std::abs(error)); ++cases;
                if (std::abs(error) > .25) throw std::runtime_error("Auto Gain tone error exceeds 0.25 dB");
            }
            for (int mode : {0, 1, 2, 3}) for (int kind : {1, 2}) {
                const auto r = measure(kind, 997, .5, rate, mode);
                const double error = 10 * std::log10(r.on / r.dry);
                (kind == 1 ? worstNoise : worstDrum) = std::max(kind == 1 ? worstNoise : worstDrum, std::abs(error));
                std::cout << (kind == 1 ? "noise" : "drums") << " rate=" << rate << " mode=" << (1 << mode)
                          << " bypass_error=" << error << " dB off_boost=" << 10 * std::log10(r.off / r.dry) << " dB\n";
                ++cases;
                if (std::abs(error) > 1.5) throw std::runtime_error("Auto Gain programme RMS error exceeds 1.5 dB");
            }
        }
        std::cout << "PASS " << cases << " Auto Gain bypass comparisons; worst tone/noise/drum RMS error="
                  << worstTone << '/' << worstNoise << '/' << worstDrum << " dB\n";
        return 0;
    } catch (const std::exception& e) { std::cerr << "FAIL " << e.what() << '\n'; return 1; }
}
