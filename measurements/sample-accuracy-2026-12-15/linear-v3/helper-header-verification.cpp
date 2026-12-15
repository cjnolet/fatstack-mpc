
#include "FastApproxMath.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
using Coeff=std::array<double,5>;
float smooth(float state,float target,float decay){float n=std::fma(decay,state-target,target);return n==state?target:n;}
float frequency(float c){return c<=0.f?40.f:40.f+6680.f*fatstackMath::pow(c,3.219f);}
Coeff coefficient(double rate,double fc,double db,double bw,int calc,int amp,int reciprocal,int activation){
 if(activation && db==0.)return {1,0,0,0,0};
 double w=6.283185307179586476925286766559*fc/rate,s=std::sin(w),c=std::cos(w),A=std::pow(10.,db/40.);
 if(amp==1)A=fatstackMath::pow(10.f,float(db)*.025f);
 if(amp==2)A=std::sqrt(fatstackMath::decibels(float(db)));
 if(amp==3)A=fatstackMath::exp2(float(db)*.08304820237218406f);
 double alpha=s*std::sinh(std::log(2.)/2.*bw*w/s);
 double a0=1.+alpha/A;
 Coeff raw={1.+alpha*A,-2.*c,1.-alpha*A,-2.*c,1.-alpha/A};
 if(calc){
  float wf=float(w),sf=std::sin(wf),cf=std::cos(wf),af=float(A);
  float al=sf*std::sinh(float(std::log(2.))*.5f*float(bw)*wf/sf);
  float divisor=1.f+al/af;
  std::array<float,5> r={1.f+al*af,-2.f*cf,1.f-al*af,-2.f*cf,1.f-al/af};
  float scale=1.f/divisor;
  if(reciprocal==2)scale=fatstackMath::pow(divisor,-1.f);
  if(reciprocal==3)scale=1.f/fatstackMath::pow(divisor,1.f);
  for(size_t k=0;k<5;k++)raw[k]=reciprocal==0?r[k]/divisor:r[k]*scale;
  return raw;
 }
 double scale=1./a0;
 if(reciprocal==2)scale=fatstackMath::pow(float(a0),-1.f);
 if(reciprocal==3)scale=1.f/fatstackMath::pow(float(a0),1.f);
 for(double&v:raw)v=reciprocal==0?v/a0:v*scale;
 return raw;
}
extern "C" void simulate(size_t n,const double*input,double*output,double rate,float initial,size_t event,
 int calc,int amp,int reciprocal,double bw,int mode,int activation,double*final){
 float decay=rate==44100?.99773406982421875f:.99896240234375f,fs=40,gs=0;
 Coeff start={1,0,0,0,0},end=start,current=start;std::array<float,5> state={1,0,0,0,0},target=state,delta={0};
 double memory[2][4]={{0}};float previous=initial;
 for(size_t i=0;i<n;i++){
  float value=i<event?initial:.04f;
  fs=smooth(fs,frequency(value),decay);gs=smooth(gs,8.f*value,decay);
  const size_t phase=i&31u;
  if(phase==0){
   start=end;end=coefficient(rate,fs,gs,bw,calc,amp,reciprocal,activation);
   for(size_t k=0;k<5;k++){target[k]=float(end[k]);delta[k]=(target[k]-state[k])*(1.f/32.f);}
  }
  if(i==0 || (activation==2 && previous==0.f && value!=0.f)){
   start=end=coefficient(rate,fs,gs,bw,calc,amp,reciprocal,activation);
   for(size_t k=0;k<5;k++){target[k]=state[k]=float(end[k]);delta[k]=0;}
  }
  for(size_t k=0;k<5;k++)current[k]=mode==0?start[k]+double(phase)/32.*(end[k]-start[k]):double(state[k]);
  if(input && output)for(size_t ch=0;ch<2;ch++){
   auto&s=memory[ch];const double x=input[2*i+ch];double y=current[0]*x+current[1]*s[0]+current[2]*s[1]-current[3]*s[2]-current[4]*s[3];
   s[1]=s[0];s[0]=x;s[3]=s[2];s[2]=y;output[2*i+ch]=y;
  }
  for(size_t k=0;k<5;k++){
   if(mode==1)state[k]+=delta[k];
   if(mode==2)state[k]+=(target[k]-state[k])*(1.f/32.f);
   if(mode==3 || mode==4){float v=std::fma(31.f/32.f,state[k]-target[k],target[k]);state[k]=(mode==4 && v==state[k])?target[k]:v;}
  }
  previous=value;
 }
 for(size_t k=0;k<5;k++)final[k]=current[k];final[5]=fs;final[6]=gs;
}

#include "ColorCoefficientCandidate.h"
extern "C" void simulate_header(size_t n,const double*input,double*output,double rate,
 float initial,size_t event,double*final){
 fatstackResearch::ColorCoefficientCandidate handler;
 float fs=40.f,gs=0.f,decay=rate==44100?.99773406982421875f:.99896240234375f;
 double memory[2][4]={{0}};std::array<float,5> last{};
 for(size_t i=0;i<n;i++){
  float raw=i<event?initial:.04f;
  fs=smooth(fs,handler.frequency(raw),decay);gs=smooth(gs,8.f*raw,decay);
  handler.beginSample(rate,fs,gs,raw,i,i==0);last=handler.coefficients();
  for(size_t ch=0;ch<2;ch++){
   const double x=input[2*i+ch];auto&s=memory[ch];
   double y=double(last[0])*x+double(last[1])*s[0]+double(last[2])*s[1]-double(last[3])*s[2]-double(last[4])*s[3];
   s[1]=s[0];s[0]=x;s[3]=s[2];s[2]=y;output[2*i+ch]=y;
  }
  handler.endSample();
 }
 for(size_t k=0;k<5;k++)final[k]=last[k];final[5]=fs;final[6]=gs;
}
