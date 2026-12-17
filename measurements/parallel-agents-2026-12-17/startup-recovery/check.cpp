#include "accelerator.h"
#include <chrono>
#include <cstdio>
#include <vector>
#include <random>
#include <string>
struct Control {std::string kind;float s,t;};
static float decay(double r){float d=float(std::exp(-1/(.01*r)));if(r==44100)d=.99773406982421875f;if(r==48000)d=.997920989990234375f;if(r==96000)d=.99896240234375f;return d;}
volatile uint32_t sink;
using Fn=float(*)(float,float,float,uint64_t);
Fn volatile fs=&replayScalar, fp=&replayPlateaus;
int main(){
 std::vector<Control> cc;for(float t:{-36.f,-18.f,-1.f,-0.f,0.f,1.f,18.f,36.f})cc.push_back({"Gain",0.f,t});
 for(float f:{0.f,.017f,.137f,.173f,.5f,.863f,.936f,1.f}){cc.push_back({"Makeup",1.f,std::fma(39.f,f,1.f)});cc.push_back({"Threshold",1.f,float(std::pow(10.,-34*double(f)/20))});}
 for(float s:{-0.f,0.f})for(float t:{-0.f,0.f})cc.push_back({"SignedZero",s,t});
 bool all=true;int checks=0;std::printf("{\"rows\":[");bool first=true;
 for(double r:{8000.,44100.,48000.,96000.,192000.,384000.,3072000.}){uint64_t E=uint64_t(r);for(auto c:cc)for(uint64_t n:std::vector<uint64_t>{0,1,2,63,64,127,128,E-1,E,E+1}){float a=fs(c.s,c.t,decay(r),n),b=fp(c.s,c.t,decay(r),n);bool ok=floatWord(a)==floatWord(b)&&floatWord(stepControl(a,c.t,decay(r)))==floatWord(stepControl(b,c.t,decay(r)));all &=ok;checks++;std::printf("%s{\"rate\":%.0f,\"kind\":\"%s\",\"seed\":%u,\"target\":%u,\"N\":%llu,\"scalar\":%u,\"plateau\":%u,\"pass\":%s}",first?"":",",r,c.kind.c_str(),floatWord(c.s),floatWord(c.t),(unsigned long long)n,floatWord(a),floatWord(b),ok?"true":"false");first=false;}}
 std::mt19937 gen(117251);std::uniform_real_distribution<float> val(-40,40),dd(.997f,.99998f);std::uniform_int_distribution<unsigned> nn(0,100000);
 int randomFail=0;for(int k=0;k<2000;k++){float s=val(gen),t=val(gen),d=dd(gen);uint64_t n=nn(gen);float a=fs(s,t,d,n),b=fp(s,t,d,n);bool ok=floatWord(a)==floatWord(b)&&floatWord(stepControl(a,t,d))==floatWord(stepControl(b,t,d));all&=ok;if(!ok)randomFail++;}
 std::printf("],\"construction_checks\":%d,\"random_checks\":2000,\"random_failures\":%d,\"all_exact\":%s,\"benchmarks\":[",checks,randomFail,all?"true":"false");first=true;
 if(all)for(double r:{44100.,96000.,192000.,384000.,3072000.})for(float f:{.173f,1.f})for(int repeat=0;repeat<7;repeat++){
  float make=std::fma(39.f,f,1.f),th=float(std::pow(10.,-34*double(f)/20)),d=decay(r);uint64_t n=uint64_t(r)-1;
  for(int method=0;method<2;++method){Fn fn=method?fp:fs;auto begin=std::chrono::steady_clock::now();float a=fn(0,36,d,n),b=fn(1,make,d,n),c=fn(1,th,d,n);auto end=std::chrono::steady_clock::now();sink=floatWord(a)^floatWord(b)^floatWord(c);long long ns=std::chrono::duration_cast<std::chrono::nanoseconds>(end-begin).count();std::printf("%s{\"rate\":%.0f,\"fatness\":%.9g,\"repeat\":%d,\"method\":\"%s\",\"nanoseconds\":%lld,\"words\":[%u,%u,%u]}",first?"":",",r,f,repeat,method?"plateau":"scalar",ns,floatWord(a),floatWord(b),floatWord(c));first=false;}
 }
 std::printf("]}\n");return all?0:1;
}
