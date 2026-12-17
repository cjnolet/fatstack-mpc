#include "certificate-functions.h"
#include "PairReplay.h"
#include <chrono>
#include <cstdio>
#include <random>
float slow(float s,float t,float d,uint64_t n){
 for(uint64_t i=0;i<n;++i){s=smoothFloat(s,t,d);if(std::memcmp(&s,&t,4)==0)break;}return s;
}
int main(int argc,char** argv){
 std::mt19937 gen(20261217);uint64_t words=0;
 const double rates[]={8000,44100,48000,96000,192000,384000,3072000};
 for(int i=0;i<8000;++i){
  const double rate=rates[i%7];float d=float(std::exp(-100./rate));
  if(rate==44100)d=.99773406982421875f;
  if(rate==48000)d=.997920989990234375f;
  if(rate==96000)d=.99896240234375f;
  float ta=float(1.+39.*double(gen())/gen.max());
  float tb=float(std::pow(10.,-34.*double(gen())/gen.max()/20.));
  float sa=1,sb=1;uint64_t n=gen()%uint64_t(rate);
  if(i%19==0)ta=-0.f;
  if(i%23==0)tb=-0.f;
  if(i%29==0)n=0;
  const auto out=replayPair(sa,ta,sb,tb,d,n);
  const float a=slow(sa,ta,d,n),b=slow(sb,tb,d,n);
  if(std::memcmp(&out.first,&a,4)||std::memcmp(&out.second,&b,4)) {std::printf("FAIL %d\n",i);return 1;}
  words+=2;
 }
 std::printf("PASS paired cases=8000 final_words=%llu\n",(unsigned long long)words);
 if(argc<2 || std::strcmp(argv[1],"--bench")!=0)return 0;
 volatile float sink=0;
 for(double rate:{192000.,384000.,3072000.})for(double seconds:{.02,.08,.12,.18,.75}){
  const float d=float(std::exp(-100./rate));const auto count=uint64_t(rate*seconds);
  const auto start=std::chrono::steady_clock::now();
  for(int k=0;k<30;++k){sink=slow(1,40,d,count);sink=slow(1,.019952623f,d,count);}
  const auto mid=std::chrono::steady_clock::now();
  for(int k=0;k<30;++k){auto p=replayPair(1,40,1,.019952623f,d,count);sink=p.first;sink=p.second;}
  const auto end=std::chrono::steady_clock::now();
  std::printf("r%.0f prefix%.2f scalar_us%.3f paired_us%.3f\n",rate,seconds,std::chrono::duration<double,std::micro>(mid-start).count()/30,std::chrono::duration<double,std::micro>(end-mid).count()/30);
 }
 return sink==123456;
}
