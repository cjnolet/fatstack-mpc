#include "mpc_vst2_abi.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <dlfcn.h>
#include <iostream>
#include <stdexcept>
#include <vector>

// This models a skin whose subscription goes stale while idle. It is a
// regression/recovery model, not a claim to reproduce MPC firmware internals.
struct Host {
    std::array<float,8> cached{};
    bool subscribed=true, timer=false, inAudio=false, unsafe=false;
    int idleRequests=0, refreshes=0, unexpected=0;
};
static Host* host=nullptr;
static VstIntPtr callback(AEffect* effect,VstInt32 opcode,VstInt32 index,VstIntPtr,void*,float value) {
    if(opcode==audioMasterVersion)return 2400;
    if(!host)return 0;
    if(opcode==audioMasterNeedIdle_Deprecated) {
        ++host->idleRequests;host->timer=true;host->unsafe|=host->inAudio;return 1;
    }
    if(opcode==audioMasterUpdateDisplay) {
        ++host->refreshes;host->subscribed=true;host->unsafe|=host->inAudio;
        for(int i=7;i<std::min(effect->numParams,15);++i)host->cached[size_t(i-7)]=effect->getParameter(effect,i);
    }
    if(opcode==audioMasterAutomate) {
        if(index<7||index>=15){++host->unexpected;return 0;}
        if(host->subscribed)host->cached[size_t(index-7)]=value;
    }
    return 0;
}
static VstIntPtr quietCallback(AEffect*,VstInt32 opcode,VstInt32,VstIntPtr,void*,float) {
    return opcode==audioMasterVersion?2400:0;
}
static void require(bool value,const char* message){if(!value)throw std::runtime_error(message);}
using Entry=AEffect*(*)(audioMasterCallback);
static void configure(AEffect* effect,int rate,int block,int mode) {
    effect->dispatcher(effect,effOpen,0,0,nullptr,0);
    effect->dispatcher(effect,effOpen,0,0,nullptr,0); // MPC opens twice.
    effect->dispatcher(effect,effSetSampleRate,0,0,nullptr,float(rate));
    effect->dispatcher(effect,effSetBlockSize,0,block,nullptr,0);
    // Each fresh instance already has its declared 0 dB Output default.
    effect->setParameter(effect,1,.55f);effect->setParameter(effect,2,.48f);
    effect->setParameter(effect,3,.5f);effect->setParameter(effect,4,float(mode)/3);
    effect->setParameter(effect,5,0);effect->setParameter(effect,6,1);
    effect->dispatcher(effect,effMainsChanged,0,1,nullptr,0);
}
int main(int argc,char**argv) {
 try {
    require(argc==2||argc==3,"Expected plugin and optional audio-baseline library");
    void* library=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);require(library,"Cannot load plugin");
    auto entry=reinterpret_cast<Entry>(dlsym(library,"VSTPluginMain"));require(entry,"Missing entry");
    void* baselineLibrary=argc==3?dlopen(argv[2],RTLD_NOW|RTLD_LOCAL):nullptr;
    auto baseline=baselineLibrary?reinterpret_cast<Entry>(dlsym(baselineLibrary,"VSTPluginMain")):nullptr;
    require(argc!=3||baseline,"Cannot load frozen audio baseline");
    int cases=0,recoveries=0;size_t audioChecks=0;
    for(int rate:{44100,48000,96000})for(int block:{32,128,512}) {
        Host state;host=&state;
        AEffect* effect=entry(callback);require(effect,"No effect");
        configure(effect,rate,block,cases%4);
        AEffect* reference=baseline?baseline(quietCallback):nullptr;
        if(reference)configure(reference,rate,block,cases%4);
        std::array<std::vector<float>,6> buffers;
        for(auto& values:buffers)values.resize(size_t(block));
        float* inputs[]={buffers[0].data(),buffers[1].data()};
        float* outputs[]={buffers[2].data(),buffers[3].data()};
        float* referenceOutputs[]={buffers[4].data(),buffers[5].data()};
        int64_t position=0;int pollFrames=0;
        auto idle=[&] {
            if(state.timer)state.timer=effect->dispatcher(effect,effIdle_Deprecated,0,0,nullptr,0)!=0;
        };
        auto render=[&](double seconds,bool silent) {
            const int total=int(std::lround(rate*seconds));
            for(int offset=0;offset<total;offset+=block) {
                const int count=std::min(block,total-offset);
                for(int n=0;n<count;++n) {
                    const float value=silent?0:float(.2*std::sin(6.283185307179586*997*(position+n)/rate));
                    inputs[0][n]=value;inputs[1][n]=value*.5f;
                }
                state.inAudio=true;effect->processReplacing(effect,inputs,outputs,count);state.inAudio=false;
                if(reference)reference->processReplacing(reference,inputs,referenceOutputs,count);
                for(int c=0;c<2;++c)for(int n=0;n<count;++n) {
                    require(std::isfinite(outputs[c][n]),"Nonfinite output");
                    if(reference){require(outputs[c][n]==referenceOutputs[c][n],"Meter changes altered audio");++audioChecks;}
                }
                position+=count;pollFrames+=count;
                if(pollFrames>=rate/20){pollFrames%=rate/20;idle();}
            }
        };
        auto freeze=[&] {state.subscribed=false;state.cached.fill(0);};
        auto recover=[&] {
            const int before=state.refreshes;
            render(.15,false);
            require(state.subscribed&&state.cached[0]>.5f&&state.cached[2]>.4f,
                    "Meters did not recover after idle without reopening the editor");
            require(state.refreshes==before+1,"Idle recovery must refresh the skin exactly once");
            render(.3,false);
            require(state.refreshes==before+1,"Continuous audio repeatedly rebuilds the skin");
            ++recoveries;
        };
        render(.3,false);
        require(state.cached[0]>.5f,"Initial meters failed");
        render(7,true); // Audible release plus >60 UI polls at the meter floor.
        freeze();recover();
        for(int repeat=0;repeat<4;++repeat) {
            // A host may stop process() completely during a long silent gap.
            for(int poll=0;poll<80;++poll)idle();
            freeze();recover();
        }
        effect->dispatcher(effect,effMainsChanged,0,0,nullptr,0);
        if(reference)reference->dispatcher(reference,effMainsChanged,0,0,nullptr,0);
        freeze();
        // No idle callbacks during this suspension; resume must rearm too.
        effect->dispatcher(effect,effMainsChanged,0,1,nullptr,0);
        if(reference)reference->dispatcher(reference,effMainsChanged,0,1,nullptr,0);
        recover();
        effect->setParameter(effect,0,1);
        if(reference)reference->setParameter(reference,0,1);
        render(.3,false);
        require(effect->getParameter(effect,13)==1,"Output overload did not light its clip flag");
        for(int poll=0;poll<21;++poll)idle();
        require(effect->getParameter(effect,13)==0&&state.cached[6]==0,"Stopped processing left a stuck red clip indicator");
        require(state.idleRequests==1&&state.timer,"Host idle timer was not retained through silence");
        require(!state.unsafe&&state.unexpected==0,"Display refresh ran in audio or changed user controls");
        effect->dispatcher(effect,effClose,0,0,nullptr,0);
        if(reference)reference->dispatcher(reference,effClose,0,0,nullptr,0);
        host=nullptr;++cases;
    }
    dlclose(library);if(baselineLibrary)dlclose(baselineLibrary);
    std::cout<<"PASS "<<cases<<" rate/block cases; "<<recoveries
             <<" long-silence/stopped-process/resume recoveries; stopped clip cleanup; one refresh each, none on audio thread; "
             <<audioChecks<<" exact frozen-baseline audio samples\n";
    return 0;
 }catch(const std::exception& error){std::cerr<<"FAIL "<<error.what()<<'\n';return 1;}
}
