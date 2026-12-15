
#include "FastApproxMath.h"
#include "fasthyperbolic.h"
#include <cmath>
extern "C" __attribute__((visibility("default"))) double amplitude(float gain,int mode){
 if(mode==0)return std::pow(10.,double(gain)/40.);
 if(mode==1)return fatstackMath::decibels(gain*.5f);
 return std::sqrt(fatstackMath::decibels(gain));
}
extern "C" __attribute__((visibility("default"))) double hyperbolic(float x,int mode){
 if(mode==0)return std::sinh(double(x));
 if(mode==1)return fastsinh(x);
 return fastersinh(x);
}
extern "C" __attribute__((visibility("default"))) float publicFrequency(){return 40.f+6680.f*fatstackMath::pow(1.f,3.219f);}
extern "C" __attribute__((visibility("default"))) float heldControl(float start,float target,float decay){
 for(int i=0;i<200000;++i){float next=std::fma(decay,start-target,target);if(next==start)return start;start=next;}
 return start;
}
