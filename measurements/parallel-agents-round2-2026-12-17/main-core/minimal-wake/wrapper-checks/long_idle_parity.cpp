#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "project/mpc-skin/plugins/Fatstack/src/Fatstack.cpp"
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
extern "C" {void* canonical_create();void canonical_destroy(void*);void canonical_prepare(void*,double,int);void canonical_set(void*,int,float);void canonical_process(void*,const float* const*,float* const*,int,int);}
void require(bool value,const char* text){if(!value)throw std::runtime_error(text);}
void save(const std::string& path,const std::vector<float>& left,const std::vector<float>& right){std::ofstream f(path,std::ios::binary);require(bool(f),"Cannot save full recording");for(size_t n=0;n<left.size();++n){f.write(reinterpret_cast<const char*>(&left[n]),4);f.write(reinterpret_cast<const char*>(&right[n]),4);}require(bool(f),"Incomplete recording save");}
int main(int argc,char** argv){
 try {
  require(argc==2,"Supply fresh output directory");mpc::ScopedDenormalsOff denormals;std::cout<<std::setprecision(17)<<"{\"rows\":[";int caseIndex=0;
  for(int rate:{44100,48000,96000})for(int block:{31,128})for(int lead:{1,65}){
   const int prefix=rate+65,active=rate/4,total=prefix+active+32,eventFrame=prefix-lead;
   std::string id="r"+std::to_string(rate)+"_b"+std::to_string(block)+"_a"+std::to_string(lead);std::string path=std::string(argv[1])+"/"+id;
   FatstackSkin skin;void* raw=canonical_create();
   for(int k=0;k<4;++k){skin.set(k,0);canonical_set(raw,k,0);}skin.set(4,0);skin.set(5,0);skin.set(6,100);
   canonical_prepare(raw,rate,128);skin.prepare(rate,128);require(skin.info().latencySamples==32,"Wrapper latency changed");require(skin.numParams()==17,"Wrapper parameter count changed");
   std::vector<float> left(total,0.f),right(total,0.f),rl(total),rr(total),wl(total),wr(total);
   for(int n=prefix;n<prefix+active;++n){const double t=double(n-prefix)/rate;left[n]=float(.013*std::sin(2*pi*997*t));right[n]=float(.009*std::cos(2*pi*311*t));}
   int offset=0;bool event=false;
   while(offset<total){if(offset==eventFrame){skin.set(1,77);canonical_set(raw,1,77);event=true;}int end=std::min(total,offset+block);if(!event)end=std::min(end,eventFrame);require(end>offset,"Invalid event split");
    const float* inputs[]={left.data()+offset,right.data()+offset};float* rawOut[]={rl.data()+offset,rr.data()+offset};float* skinOut[]={wl.data()+offset,wr.data()+offset};int count=end-offset;
    canonical_process(raw,inputs,rawOut,2,count);mpc::ProcessContext c;c.inputs=inputs;c.outputs=skinOut;c.numInputs=c.numOutputs=2;c.numFrames=count;c.sampleRate=rate;skin.process(c);offset=end;
   }
   canonical_destroy(raw);require(event,"Fatness step not delivered");double maximum=0,sum=0;uint64_t words=0,changed=0;
   for(int n=0;n<total;++n)for(int ch=0;ch<2;++ch){const auto& rawCh=ch?rr:rl;const auto& wrapCh=ch?wr:wl;float expected=n<32?0.f:rawCh[n-32],actual=wrapCh[n];require(std::isfinite(expected)&&std::isfinite(actual),"Nonfinite parity");double e=double(actual)-expected;maximum=std::max(maximum,std::abs(e));sum+=e*e;++words;if(std::memcmp(&expected,&actual,4))++changed;}
   save(path+"-input.f32",left,right);save(path+"-raw.f32",rl,rr);save(path+"-wrapper.f32",wl,wr);
   require(maximum<=1.e-7,"Long-idle wrapper/raw exceeds inherited internal parity tolerance");
   if(caseIndex++)std::cout<<",";std::cout<<"{\"id\":\""<<id<<"\",\"rate\":"<<rate<<",\"block\":"<<block<<",\"lead_age\":"<<lead<<",\"prefix\":"<<prefix<<",\"event_frame\":"<<eventFrame<<",\"frames\":"<<total<<",\"wrapper_delay\":32,\"max_abs_error\":"<<maximum<<",\"rms_error\":"<<std::sqrt(sum/words)<<",\"different_words\":"<<changed<<",\"compared_words\":"<<words<<",\"status\":\"PASS\"}";
  }
  std::cout<<"],\"status\":\"PASS\",\"cases\":"<<caseIndex<<",\"sanitizers\":\"address,undefined\",\"raw_reference_compensation\":false,\"internal_wrapper_delay_only\":32}\n";
 }catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}
