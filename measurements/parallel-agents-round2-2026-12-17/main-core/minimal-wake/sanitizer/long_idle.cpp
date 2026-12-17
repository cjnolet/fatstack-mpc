#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "../build/H1/model.cpp"
#include <iostream>
#include <stdexcept>
#include <vector>
int main(){
 try {
  mpc::ScopedDenormalsOff denormals;
  uint64_t cases=0,quietFrames=0,audioFrames=0,checkedWords=0;
  for(double rate:{8000.,44100.,48000.,96000.,192000.,384000.})
   for(int block:{31,128})for(int channels:{1,2})for(float gain:{-18.f,18.f}) {
    Fatstack a,b;for(auto* d:{&a,&b}) {d->set(0,0);d->set(1,0);d->set(2,0);d->set(3,0);d->prepare(rate,block);}
    std::vector<float> l(block),r(block),ol(block),orr(block),il(block),ir(block);
    auto process=[&](int n,bool hot){
     for(int k=0;k<n;++k){l[k]=hot?.01f*std::sin(float(audioFrames+k)*.137f):0.f;r[k]=hot?-.007f*std::cos(float(audioFrames+k)*.239f):0.f;il[k]=l[k];ir[k]=r[k];}
     const float* ins[]={l.data(),r.data()};float* outs[]={ol.data(),orr.data()};const float* aliasIn[]={il.data(),ir.data()};float* aliasOut[]={il.data(),ir.data()};
     mpc::ProcessContext x;x.inputs=ins;x.outputs=outs;x.numInputs=x.numOutputs=channels;x.numFrames=n;x.sampleRate=rate;auto y=x;y.inputs=aliasIn;y.outputs=aliasOut;
     a.process(x);b.process(y);
     for(int k=0;k<n;++k)for(int c=0;c<channels;++c){float u=outs[c][k],v=aliasOut[c][k];if(!std::isfinite(u)||!std::isfinite(v)||std::abs(u)>2.f||std::memcmp(&u,&v,4))throw std::runtime_error("Long-idle finite/ceiling/inplace failure");++checkedWords;}
    };
    const uint64_t silent=static_cast<uint64_t>(rate)+65;
    for(uint64_t n=0;n<silent;){int count=static_cast<int>(std::min<uint64_t>(block,silent-n));process(count,false);n+=count;quietFrames+=count;}
    // Change the targets immediately before wake, after a real >1s dormant
    // prefix; the exact uninstrumented candidate must exercise expired wake.
    for(auto* d:{&a,&b}) {d->set(1,77);d->set(3,gain);}
    for(int n=0;n<4096;){int count=std::min(block,4096-n);process(count,true);n+=count;audioFrames+=count;}
    ++cases;
   }
  std::cout<<"{\"status\":\"PASS\",\"cases\":"<<cases<<",\"quiet_frames\":"<<quietFrames<<",\"hot_frames\":"<<audioFrames<<",\"finite_ceiling_inplace_word_checks\":"<<checkedWords<<",\"sanitizers\":\"address,undefined\"}\n";
 }catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}
