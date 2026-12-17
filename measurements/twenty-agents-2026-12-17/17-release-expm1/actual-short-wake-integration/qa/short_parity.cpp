#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "project/mpc-skin/plugins/Fatstack/src/Fatstack.cpp"
#include <fstream>
#include <iostream>
#include <vector>
#include <cstring>
extern "C" {void* canonical_create();void canonical_destroy(void*);void canonical_prepare(void*,double,int);void canonical_set(void*,int,float);void canonical_process(void*,const float*const*,float*const*,int,int);}
int main(int argc,char**argv){if(argc!=2)return 9;uint64_t checks=0,unequal=0;double maximum=0;int cases=0;
for(int rate:{44100,48000,96000})for(int block:{31,128})for(int prefix:{256,8192})for(int fat:{50,100}){
 void* raw=canonical_create();FatstackSkin skin;for(int i=0;i<4;++i){canonical_set(raw,i,0);skin.set(i,0);}skin.set(4,0);skin.set(5,0);skin.set(6,100);canonical_prepare(raw,rate,128);skin.prepare(rate,128);if(skin.info().latencySamples!=32)return 8;
 const int total=prefix+4096+32,event=prefix-(fat==50?1:65);int offset=0,cursor=0;bool fired=false;float delay[2][32]={};std::vector<float>input[2],a[2],b[2],allA,allB;for(int ch=0;ch<2;++ch){input[ch].resize(128);a[ch].resize(128);b[ch].resize(128);}double local=0;uint64_t words=0;
 while(offset<total){if(offset==event){canonical_set(raw,1,float(fat));skin.set(1,float(fat));fired=true;}int count=std::min(block,total-offset);if(!fired)count=std::min(count,event-offset);
 for(int n=0;n<count;++n)for(int ch=0;ch<2;++ch){int frame=offset+n;double t=double(frame-prefix)/rate;input[ch][n]=frame<prefix||frame>=total-32?0:float(.08*std::sin(2*pi*(ch?311:997)*t)+.03*std::sin(2*pi*83*t));}
 const float*ins[]={input[0].data(),input[1].data()};float*outsA[]={a[0].data(),a[1].data()};float*outsB[]={b[0].data(),b[1].data()};canonical_process(raw,ins,outsA,2,count);mpc::ProcessContext ctx;ctx.inputs=ins;ctx.outputs=outsB;ctx.numInputs=ctx.numOutputs=2;ctx.numFrames=count;ctx.sampleRate=rate;skin.process(ctx);
 for(int n=0;n<count;++n){for(int ch=0;ch<2;++ch){float expected=delay[ch][cursor%32];delay[ch][cursor%32]=a[ch][n];double e=std::abs(double(b[ch][n])-expected);if(!std::isfinite(b[ch][n])||e>1e-7){std::cerr<<"FAIL "<<rate<<" "<<block<<" "<<prefix<<" "<<fat<<" frame"<<offset+n<<" e"<<e<<"\n";return 1;}local=std::max(local,e);++checks;if(std::memcmp(&expected,&b[ch][n],4)){++unequal;++words;}allA.push_back(expected);allB.push_back(b[ch][n]);}++cursor;}offset+=count;}
 std::string name=std::to_string(rate)+"-"+std::to_string(block)+"-"+std::to_string(prefix)+"-F"+std::to_string(fat);for(int which=0;which<2;++which){const auto&v=which?allB:allA;std::ofstream f(std::string(argv[1])+"/"+name+(which?"-wrapper.f32":"-delayedraw.f32"),std::ios::binary);f.write(reinterpret_cast<const char*>(v.data()),v.size()*4);}std::cout<<"CASE "<<name<<" stereo_frames "<<total<<" max "<<local<<" unequal_words "<<words<<"\n";maximum=std::max(maximum,local);canonical_destroy(raw);++cases;
}std::cout<<"PASS "<<cases<<" cases "<<checks<<" sample checks max "<<maximum<<" unequal_words "<<unequal<<" known32delayonly\n";}
