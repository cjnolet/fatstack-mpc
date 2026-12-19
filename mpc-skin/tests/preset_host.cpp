#include "mpc_vst2_abi.h"
#include <array>
#include <cmath>
#include <cstdint>
#include <dlfcn.h>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

// A screen model that caches values, as the MPC does. Program changes must
// publish the complete preset to the host, including a reset to the same Init.
struct Screen {
    std::array<float,7> values{};
    int controls=0, displays=0;
    bool incomplete=false;
};
static Screen* screen=nullptr;
static VstIntPtr callback(AEffect* e,VstInt32 op,VstInt32 index,VstIntPtr,void*,float value) {
    if(op==audioMasterVersion)return 2400;
    if(screen&&op==audioMasterAutomate&&index>=0&&index<7) {
        screen->values[size_t(index)]=value;++screen->controls;
    }
    if(screen&&e&&op==audioMasterUpdateDisplay) {
        ++screen->displays;
        for(int i=0;i<7;++i)screen->incomplete|=std::abs(screen->values[size_t(i)]-e->getParameter(e,i))>1e-6;
    }
    return 0;
}
static void require(bool ok,const char* message) {if(!ok)throw std::runtime_error(message);}
int main(int argc,char**argv) {
 try {
    require(argc==2||(argc==3&&std::string(argv[2])=="--refresh-only"),"Expected built plugin path and optional --refresh-only");
    const bool refreshOnly=argc==3;
    void* library=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);require(library,"Cannot load built plugin");
    using Entry=AEffect*(*)(audioMasterCallback);
    auto entry=reinterpret_cast<Entry>(dlsym(library,"VSTPluginMain"));require(entry,"Missing entry");
    AEffect* e=entry(callback);require(e&&e->numPrograms==7&&e->numParams>=11,"Factory bank identity changed");
    if(!refreshOnly)require(e->getParameter(e,4)==0.f,"New instance must default to 1x oversampling");
    Screen model;screen=&model;
    e->dispatcher(e,effOpen,0,0,nullptr,0);
    e->dispatcher(e,effSetSampleRate,0,0,nullptr,48000);
    e->dispatcher(e,effSetBlockSize,0,128,nullptr,0);
    e->dispatcher(e,effMainsChanged,0,1,nullptr,0);
    for(int i=0;i<7;++i)model.values[size_t(i)]=e->getParameter(e,i);
    std::set<std::string> names;
    std::set<std::array<float,7>> states;
    std::array<float,128> left{},right{},outL{},outR{};
    float* in[]={left.data(),right.data()};float* out[]={outL.data(),outR.data()};
    std::vector<float> init;
    const float outputTrim=(24.f-9.5f)/36.f;
    e->setParameter(e,0,outputTrim);model.values[0]=e->getParameter(e,0);
    for(int program=0;program<e->numPrograms;++program) {
        // A user edit followed by selecting the already-current preset must
        // reset the host's values too, rather than leaving stale controls.
        for(int index:{1,2}){e->setParameter(e,index,.99f);model.values[size_t(index)]=e->getParameter(e,index);}
        const int before=model.controls,displayBefore=model.displays;
        e->dispatcher(e,effSetProgram,0,program,nullptr,0);
        require(model.controls-before==7,"Preset selection did not publish all seven screen controls");
        if(refreshOnly){e->dispatcher(e,effMainsChanged,0,0,nullptr,0);e->dispatcher(e,effClose,0,0,nullptr,0);screen=nullptr;dlclose(library);return 0;}
        require(model.displays==displayBefore+1&&!model.incomplete,"Preset display refresh is missing or precedes the complete state");
        std::array<float,7> actual{};
        for(int i=0;i<7;++i) {
            actual[size_t(i)]=e->getParameter(e,i);
            require(std::abs(actual[size_t(i)]-model.values[size_t(i)])<1e-6,"Screen values do not match the loaded preset");
        }
        require(e->dispatcher(e,effGetProgram,0,0,nullptr,0)==program,"Current program index is wrong");
        require(actual[0]==outputTrim,"Factory preset changed the user's Output trim");
        require(actual[4]==0,"Factory preset must select 1x oversampling");
        require(actual[5]==0,"Factory preset unexpectedly enables Auto Gain");
        char name[64]{};e->dispatcher(e,effGetProgramName,0,0,name,0);
        require(names.insert(name).second&&states.insert(actual).second,"Factory presets have duplicate names/states");
        std::vector<float> audio;audio.reserve(24576);
        for(int offset=0;offset<24576;offset+=128) {
            for(int n=0;n<128;++n) {
                const double t=double(offset+n)/48000;
                left[size_t(n)]=float(.07*std::sin(6.283185307179586*55*t)+.03*std::sin(6.283185307179586*997*t)+.01*std::sin(6.283185307179586*7013*t));
                right[size_t(n)]=left[size_t(n)]*.85f;
            }
            e->processReplacing(e,in,out,128);
            audio.insert(audio.end(),outL.begin(),outL.end());
        }
        double difference=0,reference=0;
        if(program==0)init=audio;
        for(size_t n=4096;n<audio.size();++n) {
            require(std::isfinite(audio[n]),"Preset audio is nonfinite");
            const double delta=audio[n]-init[n];difference+=delta*delta;reference+=double(init[n])*init[n];
        }
        if(program)require(std::sqrt(difference/reference)>.05,"Factory preset is not meaningfully different from Init on the probe");
        std::cout<<"PASS preset "<<program<<" "<<name<<": cached controls refreshed; relative audio difference="<<std::sqrt(difference/reference)<<'\n';
    }
    for(float db:{-24.f,-9.5f,0.f,3.25f,10.f,12.f}) {
        const float norm=(db+24.f)/36.f;
        e->setParameter(e,0,norm);model.values[0]=e->getParameter(e,0);
        for(int program=0;program<e->numPrograms;++program)for(int repeat=0;repeat<2;++repeat) {
            e->dispatcher(e,effSetProgram,0,program,nullptr,0);
            require(e->getParameter(e,0)==norm&&model.values[0]==norm,"Factory or same-program selection changed Output trim");
            require(!model.incomplete,"Factory selection published an incomplete screen state");
        }
    }
    std::cout<<"PASS 84 factory/reselection changes preserve Output at six levels (-24..+12 dB)\n";
    e->setParameter(e,0,(24.f+3.25f)/36.f);model.values[0]=e->getParameter(e,0);
    void* data=nullptr;const auto size=e->dispatcher(e,effGetChunk,0,0,&data,0);
    require(size>0&&data,"Chunk not saved");
    const auto* begin=static_cast<const uint8_t*>(data);std::vector<uint8_t> saved(begin,begin+size);
    const auto expected=model.values;
    for(int i=0;i<7;++i){e->setParameter(e,i,0);model.values[size_t(i)]=e->getParameter(e,i);}
    const int before=model.controls;
    require(e->dispatcher(e,effSetChunk,0,size,saved.data(),0)!=0,"Chunk not restored");
    require(model.controls==before+7,"State load does not refresh screen values");
    for(int i=0;i<7;++i)require(std::abs(model.values[size_t(i)]-expected[size_t(i)])<1e-6,"Loaded chunk differs from cached UI");
    require(e->getParameter(e,0)==expected[0],"Saved chunk failed to restore its own Output trim");
    // A new default must not rewrite an explicit oversampling value in a saved project.
    for(int choice=0;choice<4;++choice) {
        e->setParameter(e,4,float(choice)/3.f);
        model.values[4]=e->getParameter(e,4);
        const float savedMode=e->getParameter(e,4);
        void* modeData=nullptr;
        const auto modeSize=e->dispatcher(e,effGetChunk,0,0,&modeData,0);
        require(modeSize>0&&modeData,"Oversampling state not saved");
        const auto* modeBegin=static_cast<const uint8_t*>(modeData);
        std::vector<uint8_t> modeChunk(modeBegin,modeBegin+modeSize);
        e->setParameter(e,4,choice==0?1.f:0.f);
        model.values[4]=e->getParameter(e,4);
        require(e->dispatcher(e,effSetChunk,0,modeSize,modeChunk.data(),0)!=0,"Oversampling state not restored");
        require(e->getParameter(e,4)==savedMode&&model.values[4]==savedMode,
                "New 1x default overwrote a saved oversampling choice");
    }
    std::cout<<"PASS saved projects preserve all four explicit oversampling modes\n";
    const int invalidBefore=model.controls;
    e->dispatcher(e,effSetProgram,0,99,nullptr,0);
    char invalid[]={1,2,3};e->dispatcher(e,effSetChunk,0,3,invalid,0);
    require(model.controls==invalidBefore,"Rejected state/program emitted false refreshes");
    e->dispatcher(e,effMainsChanged,0,0,nullptr,0);e->dispatcher(e,effClose,0,0,nullptr,0);
    screen=nullptr;dlclose(library);
    std::cout<<"PASS seven factory program states/audio; same-program reset; UI chunk refresh; invalid loads ignored\n";
    return 0;
 }catch(const std::exception& error){std::cerr<<"FAIL "<<error.what()<<'\n';return 1;}
}

