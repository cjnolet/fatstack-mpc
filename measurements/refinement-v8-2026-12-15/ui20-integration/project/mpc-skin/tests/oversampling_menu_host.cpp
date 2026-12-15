#include "mpc_vst2_abi.h"
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <memory>
#include <thread>
#include <cmath>
#include <cstring>
#include <dlfcn.h>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

// No effIdle is ever sent. Cached visibility can require an explicit page
// refresh, matching hosts where Automate alone leaves IndexedEnabling stale.
struct Host {
    explicit Host(bool displayOnly) : displayOnly(displayOnly) {}
    const bool displayOnly;
    std::atomic<bool> unsafe{false}, closed{false};
    std::atomic<int> menuNotifications{0}, mixNotifications{0}, displayUpdates{0}, lateCallbacks{0};
    std::atomic<float> cachedOpen{0}, cachedMixOpen{0};
};
static thread_local bool audioContext = false;
static VstIntPtr callback(AEffect* effect, VstInt32 opcode, VstInt32 index, VstIntPtr, void*, float value) {
    if (opcode == audioMasterVersion) return 2400;
    if (opcode == audioMasterNeedIdle_Deprecated) return 0; // deliberately unavailable
    auto* host = effect ? static_cast<Host*>(effect->user) : nullptr;
    if (!host) return 0;
    if (host->closed.load()) ++host->lateCallbacks;
    if ((opcode == audioMasterAutomate && index >= 15) || opcode == audioMasterUpdateDisplay)
        if (audioContext) host->unsafe.store(true);
    if (opcode == audioMasterAutomate && index == 15) {
        ++host->menuNotifications;
        if (!host->displayOnly) host->cachedOpen.store(value);
    }
    if (opcode == audioMasterAutomate && index == 16) {
        ++host->mixNotifications;
        if (!host->displayOnly) host->cachedMixOpen.store(value);
    }
    if (opcode == audioMasterUpdateDisplay) {
        host->cachedOpen.store(effect->getParameter(effect,15));
        host->cachedMixOpen.store(effect->getParameter(effect,16));
        ++host->displayUpdates;
    }
    return 0;
}
static VstIntPtr quiet(AEffect*, VstInt32 opcode, VstInt32, VstIntPtr, void*, float) {
    return opcode == audioMasterVersion ? 2400 : 0;
}
// macOS ASan retains global descriptors for instrumented images. Keep fixture
// images mapped until process exit so a later historical DSO cannot reuse their
// poisoned ranges/descriptors. Every effect still closes and joins its worker;
// native builds retain the original dlclose coverage.
static void unloadLibrary(void* library) {
#if defined(__has_feature)
#if __has_feature(address_sanitizer)
    (void)library;
    return;
#endif
#endif
    dlclose(library);
}
static void require(bool ok, const char* message) { if (!ok) throw std::runtime_error(message); }
static void pause(int milliseconds) { std::this_thread::sleep_for(std::chrono::milliseconds(milliseconds)); }
template<class Predicate> static bool waitFor(Predicate predicate, int milliseconds=1000) {
    const auto deadline=std::chrono::steady_clock::now()+std::chrono::milliseconds(milliseconds);
    do { if(predicate()) return true; pause(5); } while(std::chrono::steady_clock::now()<deadline);
    return predicate();
}
using Entry = AEffect* (*)(audioMasterCallback);
static void configure(AEffect* effect, int rate, int block, int mode) {
    effect->dispatcher(effect, effOpen, 0, 0, nullptr, 0);
    effect->dispatcher(effect, effSetSampleRate, 0, 0, nullptr, float(rate));
    effect->dispatcher(effect, effSetBlockSize, 0, block, nullptr, 0);
    effect->setParameter(effect, 1, .55f); effect->setParameter(effect, 2, .37f);
    effect->setParameter(effect, 3, 28.f/48); effect->setParameter(effect, 4, float(mode)/3);
    effect->setParameter(effect, 5, 0); effect->setParameter(effect, 6, 1);
    effect->dispatcher(effect, effMainsChanged, 0, 1, nullptr, 0);
    std::array<float,512> zero{}, left{}, right{};
    float* ins[] = {zero.data(), zero.data()}; float* outs[] = {left.data(), right.data()};
    effect->processReplacing(effect, ins, outs, block);
}
static std::vector<unsigned char> chunk(AEffect* effect) {
    void* bytes = nullptr;
    const auto size = effect->dispatcher(effect, effGetChunk, 0, 0, &bytes, 0);
    require(size > 0 && bytes, "Chunk save failed");
    auto* start = static_cast<unsigned char*>(bytes);
    return {start, start+size};
}
static void close(AEffect* effect) {
    effect->dispatcher(effect, effMainsChanged, 0, 0, nullptr, 0);
    effect->dispatcher(effect, effClose, 0, 0, nullptr, 0);
}
static void popupChecks(Entry entry, bool displayOnly) {
    Host state(displayOnly);
    std::unique_ptr<AEffect,void(*)(AEffect*)> owned(entry(callback),close);
    AEffect* e=owned.get(); require(e,"No effect"); e->user=&state;
    require(e->numParams>=16,"Missing appended popup state parameter");
    require(e->numParams==17,"Missing Mix popup state parameter");
    configure(e,48000,128,2);
    e->dispatcher(e,effOpen,0,0,nullptr,0); // repeated open must not create another worker
    require(e->getParameter(e,15)==0 && e->getParameter(e,16)==0,"Popup opens by default");
    for(int i=0;i<17;++i) require(e->dispatcher(e,effCanBeAutomated,i,0,nullptr,0)==(i<7),"Automation flags changed");
    int selections=0;
    for(int mode:{0,1,2,3,3,2,1,0}) {
        const int previous=int(std::lround(e->getParameter(e,4)*3));
        e->setParameter(e,15,1); state.cachedOpen.store(1);
        const int notifications=state.menuNotifications.load(), displays=state.displayUpdates.load();
        audioContext=true;
        // A real native radio row sends nothing when already selected. The
        // selected-row transparent Button instead writes the UI-close flag.
        if(mode==previous) e->setParameter(e,15,0);
        else e->setParameter(e,4,float(mode)/3);
        audioContext=false;
        require(e->getParameter(e,15)==0,"Selecting a row did not close backend popup state");
        require(waitFor([&]{return state.cachedOpen.load()==0 && state.displayUpdates.load()>displays
                                      && state.menuNotifications.load()>notifications;}),
                "Popup did not visibly close without host idle callbacks");
        require(std::abs(e->getParameter(e,4)-float(mode)/3)<1e-6,"Wrong Oversampling choice");
        char display[64]{}; e->dispatcher(e,effGetParamDisplay,4,0,display,0);
        require(std::to_string(1<<mode)+"x"==display,"Oversampling caption disagrees with choice");
        ++selections;
    }
    // A pending close must publish the current state, not dismiss a reopen.
    const float selected=e->getParameter(e,4);
    e->setParameter(e,15,1); e->setParameter(e,4,selected); e->setParameter(e,15,1);
    state.cachedOpen.store(1); pause(120);
    require(e->getParameter(e,15)==1 && state.cachedOpen.load()==1,"Old close dismissed a newly opened popup");
    e->setParameter(e,15,0);
    require(waitFor([&]{return state.cachedOpen.load()==0;}),"Outside cancel stayed visible");
    require(e->getParameter(e,4)==selected,"Cancel changed Oversampling");
    int mixSelections=0;
    for(float value:{0.f,.25f,.5f,.75f,1.f,1.f}) {
        e->setParameter(e,16,1); state.cachedMixOpen.store(1);
        const int before=state.displayUpdates.load();
        audioContext=true; e->setParameter(e,6,value); audioContext=false;
        pause(200);
        require(e->getParameter(e,16)==1,"Mix popup closed before its settle interval");
        require(waitFor([&]{return e->getParameter(e,16)==0 && state.cachedMixOpen.load()==0
                                      && state.displayUpdates.load()>before;}),
                "Mix popup did not visibly close without host idle callbacks");
        require(std::abs(e->getParameter(e,6)-value)<1e-6,"Mix dismissal changed value");
        const int stable=state.displayUpdates.load(); pause(70);
        require(state.displayUpdates.load()==stable,"Popup worker continuously rebuilds the page");
        ++mixSelections;
    }
    e->setParameter(e,16,1); state.cachedMixOpen.store(1);
    for(float value:{.1f,.2f,.35f,.5f,.7f,.9f}) {
        audioContext=true; e->setParameter(e,6,value); audioContext=false; pause(110);
        require(e->getParameter(e,16)==1,"Mix slider closed during continuous edits");
    }
    require(waitFor([&]{return e->getParameter(e,16)==0 && state.cachedMixOpen.load()==0;}),"Mix drag stayed open after settling");
    e->setParameter(e,16,1); e->setParameter(e,6,.4f); pause(180);
    e->setParameter(e,16,0); e->setParameter(e,16,1); state.cachedMixOpen.store(1); pause(500);
    require(e->getParameter(e,16)==1 && state.cachedMixOpen.load()==1,"Old Mix deadline closed an unedited reopen");
    e->setParameter(e,15,1);
    require(e->getParameter(e,16)==0 && e->getParameter(e,15)==1,"Oversampling failed to dismiss Mix");
    e->setParameter(e,16,1);
    require(e->getParameter(e,15)==0 && e->getParameter(e,16)==1,"Mix failed to dismiss Oversampling");
    e->setParameter(e,6,.42f); auto saved=chunk(e); e->setParameter(e,6,1);
    require(e->dispatcher(e,effSetChunk,0,VstIntPtr(saved.size()),saved.data(),0)==1,"Chunk restore failed");
    require(e->getParameter(e,15)==0 && e->getParameter(e,16)==0 && std::abs(e->getParameter(e,6)-.42f)<1e-6,
            "Saved Mix lost value or reopened a popup");
    require(state.cachedOpen.load()==0 && state.cachedMixOpen.load()==0,"Restored popup cache stayed open");
    const float trim=.71f; e->setParameter(e,0,trim);
    for(int program=0;program<7;++program) {
        e->setParameter(e,16,1); state.cachedMixOpen.store(1);
        e->dispatcher(e,effSetProgram,0,program,nullptr,0);
        require(e->getParameter(e,15)==0 && e->getParameter(e,16)==0 && state.cachedMixOpen.load()==0,"Factory preset left popup open");
        require(e->getParameter(e,0)==trim,"Factory popup dismissal changed Output");
    }
    e->setParameter(e,16,1); e->setParameter(e,6,.27f);
    require(waitFor([&]{return e->getParameter(e,16)==0;}),"Worker did not resume after state/program load");
    require(!state.unsafe.load(),"Popup UI callback ran on the audio/parameter caller");
    owned.reset(); state.closed.store(true); const int callbacks=state.displayUpdates.load(); pause(80);
    require(state.lateCallbacks.load()==0 && state.displayUpdates.load()==callbacks,"Worker callback outlived effClose");
    // Simultaneous instances use independent state/workers; closing an edited
    // instance joins it while the other one remains fully functional.
    Host other(displayOnly);
    AEffect* first=entry(callback); AEffect* second=entry(callback);
    first->user=&state; second->user=&other; state.closed.store(false);
    configure(first,48000,128,2); configure(second,48000,128,2);
    first->setParameter(first,16,1); first->setParameter(first,6,.2f);
    second->setParameter(second,16,1); second->setParameter(second,6,.8f);
    other.cachedMixOpen.store(1); close(first); state.closed.store(true);
    require(waitFor([&]{return other.cachedMixOpen.load()==0 && second->getParameter(second,16)==0;}),"Closing one instance stopped another popup");
    close(second); require(state.lateCallbacks.load()==0,"Closed instance kept notifying host");
    std::cout<<"PASS no-idle "<<(displayOnly?"display-refresh-only":"Automate-cache")<<": "<<selections
             <<" choices/reselections, "<<mixSelections<<" Mix values, continuous edits, reopen, state/presets, multiple instances, joined teardown\n";
}
int main(int argc, char** argv) {
 try {
    require(argc>=2 && argc<=6,"Expected plugin, optional 0.2.13/15/16 legacy baselines and same-core audio baseline");
    void* library=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL); require(library,"Cannot load plugin");
    auto entry=reinterpret_cast<Entry>(dlsym(library,"VSTPluginMain")); require(entry,"Missing VST entry");
    popupChecks(entry,false); popupChecks(entry,true);
    AEffect* identity=entry(quiet); require(identity,"Missing identity probe");
    char product[64]{},vendor[64]{};
    identity->dispatcher(identity,effGetEffectName,0,0,product,0);
    identity->dispatcher(identity,effGetVendorString,0,0,vendor,0);
    require(std::string(product)=="Fatstack" && std::string(vendor)=="FreqHeads","Plugin name/manufacturer case is incorrect");
    require(identity->uniqueID==VstInt32(0x436e4673) && identity->numParams==17,"Rename changed UID/parameter compatibility");
    close(identity);
    std::cout<<"PASS Fatstack/FreqHeads metadata with unchanged CnFs identity and 17 parameters\n";
    AEffect* e=nullptr;
    size_t audioSamples=0; int audioCases=0;
    if (argc>=3) {
        void* oldLibrary=dlopen(argv[2],RTLD_NOW|RTLD_LOCAL); require(oldLibrary,"Cannot load approved baseline");
        auto oldEntry=reinterpret_cast<Entry>(dlsym(oldLibrary,"VSTPluginMain")); require(oldEntry,"Missing baseline entry");
        AEffect* legacy=oldEntry(quiet); configure(legacy,44100,128,1);
        auto legacyState=chunk(legacy);
        e=entry(quiet); configure(e,44100,128,2); e->setParameter(e,15,1);
        require(e->dispatcher(e,effSetChunk,0,VstIntPtr(legacyState.size()),legacyState.data(),0)==1,"Old 0.2.13 chunk rejected");
        require(std::abs(e->getParameter(e,4)-1.f/3)<1e-6 && e->getParameter(e,15)==0,"Legacy chunk lost choice or left popup open");
        close(e);close(legacy);
        void* audioLibrary=nullptr;
        Entry audioEntry=oldEntry;
        if(argc>=6) {
            audioLibrary=dlopen(argv[5],RTLD_NOW|RTLD_LOCAL); require(audioLibrary,"Cannot load same-core audio baseline");
            audioEntry=reinterpret_cast<Entry>(dlsym(audioLibrary,"VSTPluginMain")); require(audioEntry,"Missing same-core audio entry");
        }
        for(int rate:{44100,48000,96000})for(int block:{32,512})for(int mode=0;mode<4;++mode) {
            AEffect* current=entry(quiet); AEffect* reference=audioEntry(quiet);
            configure(current,rate,block,mode); configure(reference,rate,block,mode);
            std::array<std::array<float,512>,6> buffers{};
            float* ins[]={buffers[0].data(),buffers[1].data()};
            float* a[]={buffers[2].data(),buffers[3].data()}; float* b[]={buffers[4].data(),buffers[5].data()};
            const int total=rate/8+73; int tick=0;
            for(int offset=0;offset<total;offset+=block) {
                const int count=std::min(block,total-offset);
                for(int n=0;n<count;++n) {
                    const double t=double(offset+n)/rate;
                    ins[0][n]=float(.23*std::sin(6.283185307179586*997*t)+.04*std::cos(6.283185307179586*53*t));
                    ins[1][n]=float(.17*std::cos(6.283185307179586*311*t));
                }
                current->setParameter(current,15,float((tick++)%2));
                current->setParameter(current,16,float(tick%2));
                const float wet=float((tick/5)%5)/4;
                current->setParameter(current,6,wet); reference->setParameter(reference,6,wet);
                if(tick%3==0)current->setParameter(current,4,float(mode)/3);
                current->processReplacing(current,ins,a,count); reference->processReplacing(reference,ins,b,count);
                for(int channel=0;channel<2;++channel) {
                    require(std::memcmp(a[channel],b[channel],size_t(count)*sizeof(float))==0,"Popup state changed selected same-core baseline audio");
                    audioSamples+=size_t(count);
                }
            }
            close(current);close(reference);++audioCases;
        }
        if(audioLibrary)unloadLibrary(audioLibrary);
        unloadLibrary(oldLibrary);
        std::cout<<"PASS approved 0.2.13 legacy state; "<<audioCases<<" popup/same-core-audio cases; "<<audioSamples<<" bitwise-identical audio samples\n";
    }
    if(argc>=4) {
        void* priorLibrary=dlopen(argv[3],RTLD_NOW|RTLD_LOCAL); require(priorLibrary,"Cannot load 0.2.15 legacy library");
        auto priorEntry=reinterpret_cast<Entry>(dlsym(priorLibrary,"VSTPluginMain"));require(priorEntry,"Missing 0.2.15 entry");
        AEffect* prior=priorEntry(quiet);configure(prior,48000,128,3);prior->setParameter(prior,6,.37f);prior->setParameter(prior,15,1);
        auto priorState=chunk(prior);e=entry(quiet);configure(e,48000,128,2);e->setParameter(e,16,1);
        require(e->dispatcher(e,effSetChunk,0,VstIntPtr(priorState.size()),priorState.data(),0)==1,"0.2.15 state rejected");
        require(e->getParameter(e,15)==0 && e->getParameter(e,16)==0 && e->getParameter(e,4)==1 && std::abs(e->getParameter(e,6)-.37f)<1e-6,
                "0.2.15 state changed controls or reopened a popup");
        close(e);close(prior);unloadLibrary(priorLibrary);
        std::cout<<"PASS actual 0.2.15 chunk restores Oversampling/Mix and closes both transient popups\n";
    }
    if(argc>=5) {
        void* priorLibrary=dlopen(argv[4],RTLD_NOW|RTLD_LOCAL); require(priorLibrary,"Cannot load 0.2.16 library");
        auto priorEntry=reinterpret_cast<Entry>(dlsym(priorLibrary,"VSTPluginMain")); require(priorEntry,"Missing 0.2.16 entry");
        AEffect* prior=priorEntry(quiet); configure(prior,48000,128,1); prior->setParameter(prior,16,1); prior->setParameter(prior,6,.63f);
        auto saved=chunk(prior); e=entry(quiet); configure(e,48000,128,2);
        require(e->dispatcher(e,effSetChunk,0,VstIntPtr(saved.size()),saved.data(),0)==1,"0.2.16 chunk rejected");
        require(e->getParameter(e,15)==0 && e->getParameter(e,16)==0 && std::abs(e->getParameter(e,6)-.63f)<1e-6,"0.2.16 chunk lost Mix or reopened popup");
        close(e); close(prior); unloadLibrary(priorLibrary);
        std::cout<<"PASS actual 0.2.16 state closes transient popups and preserves Mix\n";
    }
    unloadLibrary(library);return 0;
 } catch(const std::exception& error) {std::cerr<<"FAIL "<<error.what()<<'\n';return 1;}
}
