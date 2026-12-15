
#include "FastApproxMath.h"
#include <array>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
struct Coefficients{double b0,b1,b2,a1,a2;};
#include "COLOUR-original.cpp"
#include "COLOUR-target-difference.cpp"
float smooth(float state,float target){float next=std::fma(.99896240234375f,state-target,target);return next==state?target:next;}
template<class Model>void evaluate(float after,int stepFrame,int inspectFrame,double*output,uint32_t*bitValues,float*states){
 Model model;float frequency=40,gain=0;Coefficients held{};
 for(int frame=0;frame<=inspectFrame;++frame){
  const float color=frame<stepFrame?1.f:after;
  const float targetFrequency=color<=0?40.f:40.f+6680.f*fatstackMath::pow(color,3.219f);
  frequency=smooth(frequency,targetFrequency);gain=smooth(gain,8.f*color);
  held=model.sample(96000,frequency,gain,unsigned(frame&31),frame==0);
 }
 double values[5]={held.b0,held.b1,held.b2,held.a1,held.a2};
 for(int k=0;k<5;++k){output[k]=values[k];float f=static_cast<float>(values[k]);std::memcpy(bitValues+k,&f,4);}
 states[0]=frequency;states[1]=gain;
}
extern "C" __attribute__((visibility("default")))void run(int mode,float after,int stepFrame,int inspectFrame,double*output,uint32_t*bits,float*states){
 if(mode==0)evaluate<MeasuredColourRamp>(after,stepFrame,inspectFrame,output,bits,states);
 else evaluate<TargetDifferenceColourRamp>(after,stepFrame,inspectFrame,output,bits,states);
}
