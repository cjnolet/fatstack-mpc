#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "../plugins/Fatstack/src/Fatstack.cpp"
#include <iostream>
#include <stdexcept>
#include <cstring>
#include <fstream>
#include <cstdlib>
#include <new>

static thread_local bool trackAudioAllocation=false;
static uint64_t audioAllocations=0;
void* operator new(std::size_t size) {
    if (trackAudioAllocation) ++audioAllocations;
    if (void* p=std::malloc(size ? size : 1)) return p;
    throw std::bad_alloc();
}
void* operator new[](std::size_t size) {return ::operator new(size);}
void operator delete(void* p) noexcept {std::free(p);}
void operator delete[](void* p) noexcept {std::free(p);}
void operator delete(void* p,std::size_t) noexcept {std::free(p);}
void operator delete[](void* p,std::size_t) noexcept {std::free(p);}

// Complete Float records are compared from frame zero. The sole alignment is
// the wrapper's declared 32-frame FIFO, represented explicitly below.
static void require(bool ok, const char* message) {
    if (!ok) throw std::runtime_error(message);
}
static std::atomic<int> idleRequests{0}, displayRequests{0};
static VstIntPtr host(AEffect*, VstInt32 opcode, VstInt32, VstIntPtr, void*, float) {
    if (opcode == audioMasterVersion) return 2400;
    if (opcode == audioMasterNeedIdle_Deprecated) { ++idleRequests; return 1; }
    if (opcode == audioMasterUpdateDisplay) ++displayRequests;
    return 0;
}
struct Instance {
    AEffect* effect;
    mpc::Plugin* processor;
    explicit Instance(bool skin) {
        processor = skin ? static_cast<mpc::Plugin*>(new FatstackSkin)
                         : static_cast<mpc::Plugin*>(new FatstackCore);
        effect = mpc::detail::createEffect(processor, host);
        effect->dispatcher = skin ? &fatstackSkinDispatcher
                                 : &fatstackCoreLifecycleDispatcher<FatstackCore>;
        dispatch(effOpen);
    }
    ~Instance() { dispatch(effClose); }
    VstIntPtr dispatch(int opcode, VstIntPtr value = 0, float option = 0) {
        return effect->dispatcher(effect, opcode, 0, value, nullptr, option);
    }
    void start(double rate, int block) {
        dispatch(effSetSampleRate, 0, float(rate));
        dispatch(effSetBlockSize, block);
        dispatch(effMainsChanged, 1);
    }
    void render(float* const* input, float* const* output, int frames) {
        trackAudioAllocation=true;
        effect->processReplacing(effect, const_cast<float**>(input), const_cast<float**>(output), frames);
        trackAudioAllocation=false;
    }
};
struct Audio {
    std::array<std::array<float,2048>,2> input{}, left{}, right{};
    uint32_t random = 0x59c321a7u;
    uint64_t frame = 0;
    void fill(int count) {
        for (int n=0;n<count;++n,++frame) {
            random = 1664525u * random + 1013904223u;
            const double noise = (double(random) / 4294967296.0 - .5) * .09;
            const double envelope = (frame % 5000 < 91) ? 0 : .17;
            input[0][size_t(n)] = float(envelope * std::sin(double(frame) * .139) + noise);
            input[1][size_t(n)] = float(envelope * std::cos(double(frame) * .057) - noise * .7);
        }
    }
};
static uint64_t sampleChecks = 0, exactChecks = 0, parameterChecks = 0;
static std::ofstream rawInputs, rawActual, rawExpected, rawCore;
static void recordFloat(std::ofstream& stream, float value) {
    if (stream.is_open()) stream.write(reinterpret_cast<const char*>(&value),sizeof(value));
}
static void compareExact(const Audio& audio, int count) {
    for (int channel=0;channel<2;++channel) for (int n=0;n<count;++n) {
        require(std::isfinite(audio.left[size_t(channel)][size_t(n)]), "Nonfinite lifecycle output");
        require(std::memcmp(&audio.left[size_t(channel)][size_t(n)], &audio.right[size_t(channel)][size_t(n)], sizeof(float)) == 0,
                "Wrapper state changed across a no-op lifecycle event");
        ++exactChecks;
    }
}
static void parameterIdentity() {
    FatstackSkin plugin;
    const char* ids[] = {"output","fatness","color","gain","oversampling","auto_gain","mix",
        "meter_in_l","meter_in_r","meter_out_l","meter_out_r","clip_in_l","clip_in_r","clip_out_l","clip_out_r",
        "ui_oversampling_menu","ui_mix_popup"};
    const float defaults[] = {0,0,0,0,0,0,100,-60,-60,-60,-60,0,0,0,0,0,0};
    require(plugin.numParams()==17 && plugin.numPrograms()==7, "Parameter/program count changed");
    for (int i=0;i<17;++i) {
        require(plugin.param(i).id==ids[i] && plugin.param(i).def==defaults[i], "Parameter ID, order or default changed");
        require(plugin.param(i).automatable==(i<7), "Parameter automation contract changed");
        ++parameterChecks;
    }
    require(plugin.param(0).min==-24 && plugin.param(0).max==12, "Output range changed");
    require(plugin.param(3).min==-36 && plugin.param(3).max==36, "Gain range changed");
}
static void rawParity() {
    for (int initialRate : {44100,48000,96000,192000,384000}) {
        Instance skin(true), core(false);
        require(skin.effect->initialDelay==32 && core.effect->initialDelay==0, "Declared latency changed");
        skin.processor->set(1,62.5f); core.processor->set(1,62.5f);
        skin.processor->set(2,43.75f); core.processor->set(2,43.75f);
        skin.processor->set(3,-3.5f); core.processor->set(3,-3.5f);
        skin.start(initialRate,128); core.start(initialRate,128);
        Audio audio;
        std::array<std::array<float,32>,2> delay{};
        uint64_t cursor=0;
        const int blocks[] = {1,17,64,127,256,511,31};
        for (int episode=0;episode<16;++episode) {
            if (episode==1 || episode==7 || episode==12) {
                skin.dispatch(effMainsChanged,0); core.dispatch(effMainsChanged,0);
                skin.dispatch(effMainsChanged,1); core.dispatch(effMainsChanged,1);
                skin.dispatch(effStartProcess); core.dispatch(effStartProcess);
            }
            if (episode==2 || episode==5 || episode==8 || episode==11) {
                const int rate = episode==2 ? initialRate : episode==5 ? 96000 : episode==8 ? 44100 : 384000;
                skin.dispatch(effSetSampleRate,0,float(rate)); core.dispatch(effSetSampleRate,0,float(rate));
                // Both variants must defer the SDK prepare with no extra reset
                // or second rate notification, with and without mains-on.
                if (episode!=5) {skin.dispatch(effMainsChanged,1); core.dispatch(effMainsChanged,1);}
            }
            if (episode==3 || episode==9) {
                const int block=episode==3?2048:128;
                skin.dispatch(effSetBlockSize,block); core.dispatch(effSetBlockSize,block);
                if (episode==9) {skin.dispatch(effMainsChanged,1);core.dispatch(effMainsChanged,1);}
            }
            if (episode==4 || episode==10) {
                skin.processor->prepare(48000,2048); core.processor->prepare(48000,2048);
            }
            if (episode==6) {
                skin.processor->reset(); core.processor->reset();
                delay={}; cursor=0;
            }
            if (episode==13) {
                skin.processor->set(1,11.75f);core.processor->set(1,11.75f);
                skin.processor->set(2,89.25f);core.processor->set(2,89.25f);
                skin.processor->set(3,5.25f);core.processor->set(3,5.25f);
            }
            for (int pass=0;pass<14;++pass) {
                const int count=(episode>=3 && pass==0)?1537:blocks[pass%7];
                audio.fill(count);
                float* input[]={audio.input[0].data(),audio.input[1].data()};
                float* left[]={audio.left[0].data(),audio.left[1].data()};
                float* right[]={audio.right[0].data(),audio.right[1].data()};
                skin.render(input,left,count);core.render(input,right,count);
                for (int n=0;n<count;++n,++cursor) for (int channel=0;channel<2;++channel) {
                    const auto c=size_t(channel),i=size_t(n),d=size_t(cursor%32);
                    const float expected=delay[c][d];delay[c][d]=audio.right[c][i];
                    recordFloat(rawInputs,audio.input[c][i]);recordFloat(rawActual,audio.left[c][i]);
                    recordFloat(rawExpected,expected);recordFloat(rawCore,audio.right[c][i]);
                    if (std::memcmp(&expected,&audio.left[c][i],sizeof(float)) != 0) {
                        std::cerr<<"raw parity failure rate="<<initialRate<<" episode="<<episode<<" pass="<<pass<<" frame="<<n<<" actual="<<audio.left[c][i]<<" expected="<<expected<<'\n';
                        throw std::runtime_error("1x wrapper differs from core with declared 32-frame latency");
                    }
                    ++sampleChecks;
                }
            }
        }
    }
}
static void wrapperContinuity() {
    for (int mode=0;mode<4;++mode) for (int agc : {0,1}) {
        Instance test(true), control(true);
        for (auto* p : {test.processor,control.processor}) {
            p->set(1,71);p->set(2,63);p->set(3,-5.25f);
            p->set(4,float(mode));p->set(5,float(agc));p->set(6,37);p->set(0,-3.25f);
        }
        test.start(96000,128);control.start(96000,128);
        Audio audio;
        for (int pass=0;pass<128;++pass) {
            if (pass==17 || pass==63 || pass==101) {
                test.dispatch(effMainsChanged,0);test.dispatch(effMainsChanged,1);
                test.dispatch(effMainsChanged,1);test.dispatch(effStartProcess);
            }
            if (pass==29 || pass==91) test.dispatch(effSetBlockSize,pass==29?2048:64);
            if (pass==41) {
                // A popup must not close merely because audio resumed.
                test.processor->set(15,1);control.processor->set(15,1);
                test.dispatch(effMainsChanged,1);
                require(test.processor->getBool(15),"Repeated resume closed an open popup");
                test.processor->set(15,0);control.processor->set(15,0);
            }
            if (pass==73) {
                // Changed-rate constants and all four core notifications are
                // applied once by either public lifecycle entry path.
                test.dispatch(effSetSampleRate,0,192000);
                static_cast<FatstackSkin*>(control.processor)->publicRateNotify(192000);
            }
            audio.fill(257);
            float* input[]={audio.input[0].data(),audio.input[1].data()};
            float* left[]={audio.left[0].data(),audio.left[1].data()};
            float* right[]={audio.right[0].data(),audio.right[1].data()};
            test.render(input,left,257);control.render(input,right,257);
            compareExact(audio,257);
        }
    }
}
static void idleRecoveryOnResume() {
    Instance plugin(true);plugin.start(48000,128);
    Audio audio;audio.fill(128);
    float* input[]={audio.input[0].data(),audio.input[1].data()};
    float* output[]={audio.left[0].data(),audio.left[1].data()};
    plugin.render(input,output,128);
    plugin.dispatch(effIdle_Deprecated);
    const int before=displayRequests.load();
    plugin.dispatch(effMainsChanged,1);plugin.render(input,output,128);
    plugin.dispatch(effIdle_Deprecated);
    require(displayRequests.load()==before+1,"Repeated resume failed to arm meter recovery");
    plugin.render(input,output,128);plugin.dispatch(effIdle_Deprecated);
    require(displayRequests.load()==before+1,"Meter recovery refreshed more than once");
}
int main(int argc, char** argv) {
    try {
        if (argc==2) {
            const std::string prefix=argv[1];
            rawInputs.open(prefix+"-input.f32",std::ios::binary);
            rawActual.open(prefix+"-wrapper.f32",std::ios::binary);
            rawExpected.open(prefix+"-expected-delay32.f32",std::ios::binary);
            rawCore.open(prefix+"-core.f32",std::ios::binary);
            require(rawInputs && rawActual && rawExpected && rawCore,"Cannot open complete-record evidence files");
        }
        parameterIdentity();rawParity();wrapperContinuity();idleRecoveryOnResume();
        require(idleRequests.load()==22,"Idle registration count changed");
        require(audioAllocations==0,"Lifecycle notification allocated on the audio callback");
        std::cout<<"PASS lifecycle: "<<sampleChecks<<" complete-record raw/core Float words with explicit32-frame FIFO; "
                 <<exactChecks<<" exact oversampling/AGC/Mix continuity words; "<<parameterChecks
                 <<" IDs/defaults; zero audio-callback allocations; repeated mains still arms one idle refresh\n";
        return 0;
    } catch (const std::exception& e) {std::cerr<<"FAIL "<<e.what()<<'\n';return 1;}
}
