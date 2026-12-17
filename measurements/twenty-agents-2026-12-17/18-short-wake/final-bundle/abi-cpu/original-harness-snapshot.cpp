#include "mpc_vst2_abi.h"
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <dlfcn.h>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using Clock=std::chrono::steady_clock;
struct HostState {int rate=44100,block=128;uint64_t calls=0;VstTimeInfo time{};} host;
static VstIntPtr callback(AEffect*,VstInt32 opcode,VstInt32,VstIntPtr,void*,float){
 ++host.calls;
 switch(opcode){case audioMasterVersion:return 2400;case audioMasterGetSampleRate:return host.rate;case audioMasterGetBlockSize:return host.block;case audioMasterGetTime:return reinterpret_cast<VstIntPtr>(&host.time);case audioMasterGetCurrentProcessLevel:return 2;default:return 0;}
}
static void require(bool a,const char*m){if(!a)throw std::runtime_error(m);}
static uint64_t hashBlock(uint64_t h,const std::vector<float>&l,const std::vector<float>&r){
 for(int c=0;c<2;++c){const auto&v=c?r:l;for(float f:v){require(std::isfinite(f),"nonfinite output");uint32_t w;std::memcpy(&w,&f,4);h^=w;h*=1099511628211ull;}}return h;
}
struct Call{int rate,block,repeat,model,call;int64_t ns;uint64_t hostCalls;size_t offset;};
struct Run{int rate,block,repeat,model,prefixCalls,latency;uint64_t prefixHash,timedHash;};
int main(int argc,char**argv){try{
 require(argc==4,"usage:H0lib H1lib output.f32");
 using Entry=AEffect*(*)(audioMasterCallback);std::array<void*,2> libs{};std::array<Entry,2> entries{};
 for(int m=0;m<2;++m){libs[m]=dlopen(argv[m+1],RTLD_NOW|RTLD_LOCAL);require(libs[m],"dlopen failure");entries[m]=reinterpret_cast<Entry>(dlsym(libs[m],"VSTPluginMain"));require(entries[m],"missing actual SDK ABI entry");}
 std::vector<Call> calls;calls.reserve(2240);std::vector<Run> runs;runs.reserve(140);std::vector<float> retained;retained.reserve(400000);
 for(int rate:{44100,48000,96000,192000,384000})for(int block:{32,128})for(int rep=0;rep<7;++rep)for(int order=0;order<2;++order){
  int m=(rep&1)?1-order:order;host.rate=rate;host.block=block;host.calls=0;host.time={};host.time.sampleRate=rate;
  AEffect*e=entries[m](callback);require(e&&e->magic==kEffectMagic&&e->processReplacing,"invalid SDK effect");require(e->numInputs==2&&e->numOutputs==2&&e->numParams==4,"ABI layout mismatch");
  e->dispatcher(e,effOpen,0,0,nullptr,0);e->dispatcher(e,effSetSampleRate,0,0,nullptr,float(rate));e->dispatcher(e,effSetBlockSize,0,block,nullptr,0);
  e->setParameter(e,0,.8f);e->setParameter(e,1,0.f);e->setParameter(e,2,0.f);e->setParameter(e,3,.5f);
  e->dispatcher(e,effMainsChanged,0,1,nullptr,0);e->dispatcher(e,effStartProcess,0,0,nullptr,0);
  require(e->getParameter(e,0)==.8f&&e->getParameter(e,1)==0&&e->getParameter(e,2)==0&&e->getParameter(e,3)==.5f,"parameter initial readback");
  std::vector<float> inL(block,0),inR(block,0),outL(block),outR(block);float*in[2]={inL.data(),inR.data()};float*out[2]={outL.data(),outR.data()};
  const int prefixCalls=int(std::ceil(1.25*rate/block));uint64_t ph=1469598103934665603ull,th=1469598103934665603ull;
  for(int n=0;n<prefixCalls;++n){e->processReplacing(e,in,out,block);ph=hashBlock(ph,outL,outR);host.time.samplePos+=block;}
  e->setParameter(e,1,1.f);require(e->getParameter(e,1)==1.f,"Fatness step readback");
  e->processReplacing(e,in,out,block);ph=hashBlock(ph,outL,outR);host.time.samplePos+=block;
  for(int call=0;call<16;++call){
   for(int n=0;n<block;++n){const int frame=call*block+n;inL[n]=float(.08*std::sin(6.283185307179586*431.*(frame+1)/rate));inR[n]=float(.035*std::cos(6.283185307179586*719.*(frame+1)/rate));}
   const uint64_t before=host.calls;const auto start=Clock::now();e->processReplacing(e,in,out,block);const auto stop=Clock::now();
   const int64_t ns=std::chrono::duration_cast<std::chrono::nanoseconds>(stop-start).count();
   const size_t offset=retained.size();retained.insert(retained.end(),outL.begin(),outL.end());retained.insert(retained.end(),outR.begin(),outR.end());th=hashBlock(th,outL,outR);
   calls.push_back({rate,block,rep,m,call,ns,host.calls-before,offset});host.time.samplePos+=block;
  }
  runs.push_back({rate,block,rep,m,prefixCalls,e->initialDelay,ph,th});
  e->dispatcher(e,effStopProcess,0,0,nullptr,0);e->dispatcher(e,effMainsChanged,0,0,nullptr,0);e->dispatcher(e,effClose,0,0,nullptr,0);
 }
 std::ofstream out(argv[3],std::ios::binary);require(bool(out),"cannot write output");out.write(reinterpret_cast<const char*>(retained.data()),retained.size()*sizeof(float));require(bool(out),"output write failed");out.close();
 std::cout<<"{\"actual_sdk_vst_abi\":true,\"all_outputs_finite\":true,\"timed_output_words\":"<<retained.size()<<",\"calls\":[";
 bool first=true;for(const auto&r:calls){if(!first)std::cout<<',';first=false;std::cout<<"{\"rate\":"<<r.rate<<",\"frames\":"<<r.block<<",\"repeat\":"<<r.repeat<<",\"model\":\"H"<<r.model<<"\",\"call\":"<<r.call<<",\"phase\":\""<<(r.call?"active":"first_wake")<<"\",\"nanoseconds\":"<<r.ns<<",\"host_calls\":"<<r.hostCalls<<",\"output_word_offset\":"<<r.offset<<'}';}
 std::cout<<"],\"runs\":[";first=true;for(const auto&r:runs){if(!first)std::cout<<',';first=false;std::cout<<"{\"rate\":"<<r.rate<<",\"frames\":"<<r.block<<",\"repeat\":"<<r.repeat<<",\"model\":\"H"<<r.model<<"\",\"untimed_prefix_callbacks\":"<<r.prefixCalls<<",\"additional_post_target_zero_callbacks\":1,\"declared_latency\":"<<r.latency<<",\"prefix_hash\":\""<<r.prefixHash<<"\",\"timed_hash\":\""<<r.timedHash<<"\"}";}
 std::cout<<"]}\n";return 0;
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
