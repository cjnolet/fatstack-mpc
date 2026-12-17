#include "certificate-functions.h"
#include <random>
#include <cstdio>
#include <cstdlib>
uint32_t word(float x) {uint32_t b;std::memcpy(&b,&x,4);return b;}
int main(int argc,char** argv) {
 const int count=argc>1?std::atoi(argv[1]):12000;
 std::mt19937 random(0x171216);
 const double rates[]={8000,44100,48000,96000,176400,192000,352800,384000,768000,1536000,3072000};
 uint64_t certified=0,steps=0;
 for(int i=0;i<count;++i) {
  const double r=rates[i%11];float d=float(std::exp(-100./r));
  if(r==44100)d=.99773406982421875f;
  if(r==48000)d=.997920989990234375f;
  if(r==96000)d=.99896240234375f;
  const int kind=(i/11)%4;
  float s=kind?1.f:0.f;
  float t=kind==0?float(72.*double(random())/random.max()-36.)
       :kind==1?float(1.+39.*double(random())/random.max())
       :kind==2?float(std::pow(10.,-34.*double(random())/random.max()/20.))
       :std::ldexp(1.f+float(random()%1024)/1024,int(random()%120)-60);
  if(kind==3)s=std::ldexp(1.f+float(random()%1024)/1024,int(random()%120)-60);
  if(kind==3 && (i&1)){s=-s;t=-t;}
  if(i%17==0)t=-0.f;
  if(i%19==0)t=s;
  const uint64_t n=random()%uint64_t(r);
  float state=s;
  const bool certificate=replayDefinitelyAbsorbed(s,t,d,n);
  certified+=certificate;
  for(uint64_t j=0;j<n;++j) {state=smoothFloat(state,t,d);++steps;if(word(state)==word(t))break;}
  if(certificate && word(state)!=word(t)) {
   std::printf("FALSE CERTIFICATE s=%a t=%a d=%a N=%llu old=%a\n",s,t,d,(unsigned long long)n,state);return 1;
  }
 }
 std::printf("PASS cases=%d certified=%llu scalar_steps=%llu\n",count,(unsigned long long)certified,(unsigned long long)steps);
}
