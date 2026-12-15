
#include "FastApproxMath.h"
#include <cmath>
#include <cstddef>
// EXACT same eight target/arithmetic formulas as the prior locked comparison.
// The accepted envelope comes from unchanged source, not a newly fitted curve.
extern "C" void predict_thresholds(size_t n,int event,float initial,const double* envelope,float* out){
 constexpr float d=.99896240234375f;
 constexpr double P=1.011566162109375*.9885520935058594;
 float state[8]={1,1,1,1,1,1,1,1};double ds[2]={1,1};
 for(size_t i=0;i<n;++i){
  const float fat=event>=0&&int(i)>=event?1.f:initial;
  for(int target=0;target<2;++target){
   const float t=target?fatstackMath::decibels(-34.f*fat):float(std::pow(10.,-34.*double(fat)/20.));
   for(int arithmetic=0;arithmetic<4;++arithmetic){
    const int k=target*4+arithmetic;double actual;
    if(arithmetic==3){const double next=std::fma(double(d),ds[target]-double(t),double(t));ds[target]=next==ds[target]?double(t):next;actual=ds[target];}
    else{const float next=arithmetic==0?std::fma(d,state[k]-t,t):arithmetic==1?t+d*(state[k]-t):d*state[k]+(1.f-d)*t;
     state[k]=next==state[k]?t:next;actual=state[k];}
    const double ratio=envelope[i]/(actual*(P*P));
    out[8*i+k]=ratio>1?fatstackMath::pow(float(ratio),-.9f):1.f;
   }
  }
 }
}
