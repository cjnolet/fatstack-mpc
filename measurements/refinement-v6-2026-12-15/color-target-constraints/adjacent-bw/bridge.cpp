
#include "FastApproxMath.h"
#include <array>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
struct Coefficients{double b0,b1,b2,a1,a2;};
static float researchBandwidth;
#include "COLOUR.cpp"
float smooth(float state,float target){float next=std::fma(.99896240234375f,state-target,target);return next==state?target:next;}
extern "C" __attribute__((visibility("default")))void run(float bandwidth,float after,int inspectFrame,double*output,uint32_t*bits,uint32_t*targetBits){
 researchBandwidth=bandwidth;MeasuredColourRamp model;float frequency=40,gain=0;Coefficients held{};
 for(int frame=0;frame<=inspectFrame;++frame){
  const float color=frame<384000?1.f:after;
  const float targetFrequency=color<=0?40.f:40.f+6680.f*fatstackMath::pow(color,3.219f);
  frequency=smooth(frequency,targetFrequency);gain=smooth(gain,8.f*color);
  held=model.sample(96000,frequency,gain,unsigned(frame&31),frame==0);
 }
 const auto target=MeasuredColourRamp::calculate(96000,frequency,gain);
 double values[5]={held.b0,held.b1,held.b2,held.a1,held.a2};
 for(int k=0;k<5;++k){output[k]=values[k];float f=static_cast<float>(values[k]);std::memcpy(bits+k,&f,4);std::memcpy(targetBits+k,&target[k],4);}
}
