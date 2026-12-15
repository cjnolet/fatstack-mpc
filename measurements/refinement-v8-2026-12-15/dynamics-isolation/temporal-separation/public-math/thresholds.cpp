
#include "FastApproxMath.h"
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstring>
extern "C" void thresholds(size_t n,int event,float initial,const double* baseline,double* output) {
 constexpr float d=.99896240234375f;
 constexpr double P=1.011566162109375*.9885520935058594;
 float state[8]={1,1,1,1,1,1,1,1};double ds[2]={1,1},envelope=0;
 for(size_t i=0;i<n;++i){
  float fat=int(i)>=event&&event>=0?1.f:initial;
  double level=std::max(std::abs(baseline[2*i]),std::abs(baseline[2*i+1]));
  envelope=std::fma(level>envelope?.00839442:.0006889700889587402,level-envelope,envelope);
  output[17*i]=envelope;
  for(int target=0;target<2;++target){
   float t=target?fatstackMath::decibels(-34.f*fat):float(std::pow(10.,-34.*double(fat)/20.));
   for(int arithmetic=0;arithmetic<4;++arithmetic){
    int k=target*4+arithmetic;double actual;
    if(arithmetic==3){double next=std::fma(double(d),ds[target]-double(t),double(t));ds[target]=next==ds[target]?double(t):next;actual=ds[target];}
    else{
     float next=arithmetic==0?std::fma(d,state[k]-t,t):arithmetic==1?t+d*(state[k]-t):d*state[k]+(1.f-d)*t;
     state[k]=next==state[k]?t:next;actual=state[k];
    }
    double ratio=envelope/(actual*(P*P));
    output[17*i+1+k]=actual;
    output[17*i+9+k]=ratio>1?double(fatstackMath::pow(float(ratio),-.9f)):1.;
   }
  }
 }
}
extern "C" void inverse(double low,double high,double* result){
 const double middle=(low+high)*.5;
 const float center=float(std::pow(middle,-1./.9));uint32_t bits;std::memcpy(&bits,&center,4);
 const uint32_t first=std::max(0x3f800000u,bits-32768u),last=bits+32768u;
 uint32_t lo=0,hi=0,count=0;double nearest=1e300,nearestRatio=0,nearestGain=0;
 for(uint32_t word=first;word<=last;++word){
  float ratio;std::memcpy(&ratio,&word,4);const double gain=fatstackMath::pow(ratio,-.9f);
  if(gain>=low&&gain<=high){if(!count)lo=word;hi=word;++count;}
  const double error=std::max(std::max(low-gain,gain-high),0.);
  if(error<nearest){nearest=error;nearestRatio=ratio;nearestGain=gain;}
 }
 float rlo=0,rhi=0;if(count){std::memcpy(&rlo,&lo,4);std::memcpy(&rhi,&hi,4);}
 result[0]=rlo;result[1]=rhi;result[2]=count;result[3]=nearest;result[4]=nearestRatio;result[5]=nearestGain;
}
