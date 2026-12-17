// PREPARATION ONLY: never compiled/run without a later explicit Root GO.
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "../h3/model.cpp"
#include <chrono>
#include <cstdio>
#include <vector>

namespace {
uint32_t word(float value) { uint32_t bits=0;std::memcpy(&bits,&value,4);return bits; }
float unshortenedSteps(float seed,float target,float decay,uint64_t steps) {
    float state=seed;
    for(uint64_t n=0;n<steps;++n) state=smoothFloat(state,target,decay);
    return state;
}
float sourceDecay(double sampleRate) {
    float controlDecay;
    controlDecay = static_cast<float>(std::exp(-1 / (.010 * sampleRate)));
    if (std::abs(sampleRate - 44100) < .5) controlDecay = .99773406982421875f;
    if (std::abs(sampleRate - 48000) < .5) controlDecay = .997920989990234375f;
    if (std::abs(sampleRate - 96000) < .5) controlDecay = .99896240234375f;
    return controlDecay;
}
volatile uint32_t observedWords=0;
using Replay=float(*)(float,float,float,uint64_t);
Replay volatile exactReplay=&smoothFloatSteps;
Replay volatile fullReplay=&unshortenedSteps;
struct Target { const char* kind;float seed,target; };
std::vector<Target> targets() {
    std::vector<Target> result;
    for(float target:{-36.f,-18.f,-1.f,-0.f,0.f,1.f,18.f,36.f})
        result.push_back({"Gain",0.f,target});
    for(float fatness:{0.f,.017f,.137f,.173f,.5f,.863f,.936f,1.f}) {
        result.push_back({"Makeup",1.f,std::fma(39.f,fatness,1.f)});
        result.push_back({"Threshold",1.f,static_cast<float>(db(-34*double(fatness)))});
    }
    for(float seed:{-0.f,0.f})for(float target:{-0.f,0.f})
        result.push_back({"SignedZero",seed,target});
    return result;
}
}

int main() {
    static_assert(sizeof(float)==4,"Float word assertions require binary32 width.");
    mpc::ScopedDenormalsOff denormals;
    const double rates[]={8000,44100,48000,96000,192000,384000,3072000};
    const auto controls=targets();
    bool all=true;uint64_t checks=0;
    std::printf("{\"recurrence_rows\":[");bool first=true;
    for(double rate:rates) {
        const float decay=sourceDecay(rate);const uint64_t E=static_cast<uint64_t>(rate);
        const uint64_t counts[]={0,1,2,63,64,127,128,E-1,E,E+1};
        for(const auto& c:controls)for(uint64_t count:counts) {
            const float expected=fullReplay(c.seed,c.target,decay,count);
            const float actual=exactReplay(c.seed,c.target,decay,count);
            const float expectedNext=smoothFloat(expected,c.target,decay);
            const float actualNext=smoothFloat(actual,c.target,decay);
            const bool pass=word(expected)==word(actual) && word(expectedNext)==word(actualNext)
                && std::isfinite(expected) && std::isfinite(actual) && std::isfinite(actualNext);
            all=all&&pass;++checks;
            std::printf("%s{\"rate\":%.0f,\"kind\":\"%s\",\"seed_word\":%u,\"target_word\":%u,\"decay_word\":%u,\"N\":%llu,\"baseline_word\":%u,\"H3_word\":%u,\"baseline_current_sample_word\":%u,\"H3_current_sample_word\":%u,\"pass\":%s}",
                first?"":",",rate,c.kind,word(c.seed),word(c.target),word(decay),
                static_cast<unsigned long long>(count),word(expected),word(actual),word(expectedNext),word(actualNext),pass?"true":"false");
            first=false;
        }
    }
    // Every measured duration is retained. No invented callback budget is a pass.
    std::printf("],\"callback_benchmarks\":[");first=true;
    using Clock=std::chrono::steady_clock;
    for(double rate:rates) {
        const uint64_t N=static_cast<uint64_t>(rate)-1;
        const float decay=sourceDecay(rate);
        for(float fatness:{0.f,.017f,.137f,.173f,.5f,.863f,.936f,1.f})
        for(float gain:{-36.f,0.f,36.f})for(int repeat=0;repeat<3;++repeat) {
            const float makeup=std::fma(39.f,fatness,1.f);
            const float threshold=static_cast<float>(db(-34*double(fatness)));
            auto begin=Clock::now();
            const float a=exactReplay(0.f,gain,decay,N);
            const float b=exactReplay(1.f,makeup,decay,N);
            const float c=exactReplay(1.f,threshold,decay,N);
            auto end=Clock::now();
            observedWords=observedWords^word(a)^word(b)^word(c);
            const auto duration=std::chrono::duration_cast<std::chrono::nanoseconds>(end-begin).count();
            all=all&&std::isfinite(a)&&std::isfinite(b)&&std::isfinite(c);
            std::printf("%s{\"rate\":%.0f,\"N_each\":%llu,\"unshortened_call_bound\":%llu,\"fatness_word\":%u,\"Gain_word\":%u,\"decay_word\":%u,\"repeat\":%d,\"three_replay_nanoseconds\":%lld,\"state_words\":[%u,%u,%u]}",
                first?"":",",rate,static_cast<unsigned long long>(N),static_cast<unsigned long long>(3*N),
                word(fatness),word(gain),word(decay),repeat,static_cast<long long>(duration),word(a),word(b),word(c));
            first=false;
        }
    }
    std::printf("],\"checks\":%llu,\"all_exact_finite\":%s,\"checksum\":%u,\"audio_or_reference_processed\":false,\"realtime_budget_gate\":null,\"performance_observation_only_research\":true}\n",
        static_cast<unsigned long long>(checks),all?"true":"false",static_cast<uint32_t>(observedWords));
    return all?0:1;
}
